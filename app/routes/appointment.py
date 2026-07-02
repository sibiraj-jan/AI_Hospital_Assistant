import os
import qrcode
from datetime import datetime
from flask import Blueprint, request, render_template, redirect, url_for, flash, session, jsonify, send_file, current_app
from app.database import db
from app.models.user import User
from app.models.patient import Patient
from app.models.doctor import Doctor
from app.models.appointment import Appointment
from app.utils.auth_helpers import login_required, roles_required, get_current_user_from_request
from app.utils.notification_service import NotificationService
from app.utils.pdf_generator import PDFGenerator

appointment_bp = Blueprint("appointment", __name__)

@appointment_bp.route("/book", methods=["GET", "POST"])
@login_required
@roles_required("Patient", "Super Admin", "Hospital Admin", "Receptionist")
def book():
    user = get_current_user_from_request()
    
    # If not Admin/Receptionist booking for patient, default to session patient
    patient_id = None
    if user.role == "Patient":
        patient_id = user.patient_profile.id
        
    doctors = Doctor.query.all()
    
    if request.method == "POST":
        doc_id = int(request.form.get("doctor_id"))
        appt_date_str = request.form.get("appointment_date")
        slot = request.form.get("time_slot")
        
        if not patient_id:
            patient_id = int(request.form.get("patient_id"))
            
        appt_date = datetime.strptime(appt_date_str, "%Y-%m-%d").date()
        
        # Verify slot availability
        existing = Appointment.query.filter_by(
            doctor_id=doc_id,
            appointment_date=appt_date,
            time_slot=slot
        ).filter(Appointment.status != "Cancelled").first()
        
        if existing:
            flash("This time slot has already been booked. Please choose another.", "warning")
            return redirect(url_for("appointment.book"))
            
        # Create appointment (unpaid, status="Pending")
        new_appointment = Appointment(
            patient_id=patient_id,
            doctor_id=doc_id,
            appointment_date=appt_date,
            time_slot=slot,
            status="Pending",
            is_paid=False
        )
        
        db.session.add(new_appointment)
        db.session.commit()
        
        # Generate QR Code for check-in
        qr_dir = os.path.join(current_app.root_path, "static", "qr_codes")
        if not os.path.exists(qr_dir):
            os.makedirs(qr_dir)
            
        qr_data = f"MEDICORE_APPT_{new_appointment.id}"
        qr = qrcode.QRCode(version=1, box_size=8, border=4)
        qr.add_data(qr_data)
        qr.make(fit=True)
        
        qr_img = qr.make_image(fill_color="black", back_color="white")
        qr_filename = f"appt_{new_appointment.id}.png"
        qr_filepath = os.path.join(qr_dir, qr_filename)
        qr_img.save(qr_filepath)
        
        # Save path in DB
        new_appointment.qr_code_path = f"/static/qr_codes/{qr_filename}"
        db.session.commit()
        
        flash("Appointment request placed. Please proceed to simulate online payment.", "info")
        return redirect(url_for("appointment.checkout", id=new_appointment.id))
        
    patients = Patient.query.all() if user.role != "Patient" else []
    return render_template("appointment/book.html", doctors=doctors, patients=patients)

@appointment_bp.route("/checkout/<int:id>", methods=["GET", "POST"])
@login_required
def checkout(id):
    appointment = Appointment.query.get_or_404(id)
    user = get_current_user_from_request()
    
    if user.role == "Patient" and appointment.patient_id != user.patient_profile.id:
        flash("Unauthorized action", "danger")
        return redirect(url_for("dashboard.index"))
        
    if request.method == "POST":
        # Simulate successful payment
        appointment.is_paid = True
        appointment.status = "Confirmed"
        db.session.commit()
        
        # Send Email/SMS Confirmations
        patient_email = appointment.patient.user.email
        patient_phone = appointment.patient.user.phone
        doctor_name = appointment.doctor.user.name
        date_str = appointment.appointment_date.strftime("%Y-%m-%d")
        
        subject = "MediCore AI - Appointment Confirmed"
        body = (
            f"Dear {appointment.patient.user.name},\n\n"
            f"Your appointment with Dr. {doctor_name} has been confirmed successfully.\n"
            f"Date: {date_str}\n"
            f"Time Slot: {appointment.time_slot}\n\n"
            f"Please check in at the reception using the QR Code ticket attached in the appointments history dashboard."
        )
        
        NotificationService.send_email(patient_email, subject, body)
        NotificationService.send_sms(patient_phone, f"Appointment Confirmed with Dr. {doctor_name} on {date_str} at {appointment.time_slot}.")
        NotificationService.send_whatsapp(patient_phone, f"Appointment Confirmed with Dr. {doctor_name} on {date_str} at {appointment.time_slot}. Check email for check-in pass.")
        
        flash("Payment completed successfully! Appointment confirmed.", "success")
        return redirect(url_for("appointment.history"))
        
    return render_template("appointment/checkout.html", appointment=appointment)

@appointment_bp.route("/history")
@login_required
def history():
    user = get_current_user_from_request()
    role = user.role
    
    if role == "Patient":
        appointments = Appointment.query.filter_by(patient_id=user.patient_profile.id).order_by(Appointment.appointment_date.desc()).all()
    elif role == "Doctor":
        appointments = Appointment.query.filter_by(doctor_id=user.doctor_profile.id).order_by(Appointment.appointment_date.desc()).all()
    else:
        appointments = Appointment.query.order_by(Appointment.appointment_date.desc()).all()
        
    return render_template("appointment/history.html", appointments=appointments)

@appointment_bp.route("/cancel/<int:id>", methods=["POST"])
@login_required
def cancel(id):
    appointment = Appointment.query.get_or_404(id)
    user = get_current_user_from_request()
    
    if user.role == "Patient" and appointment.patient_id != user.patient_profile.id:
        flash("Unauthorized action", "danger")
        return redirect(url_for("dashboard.index"))
        
    appointment.status = "Cancelled"
    db.session.commit()
    
    # Notify Patient
    NotificationService.send_email(
        appointment.patient.user.email,
        "MediCore AI - Appointment Cancelled",
        f"Your appointment with Dr. {appointment.doctor.user.name} on {appointment.appointment_date} has been cancelled."
    )
    
    flash("Appointment has been cancelled successfully.", "success")
    return redirect(url_for("appointment.history"))

@appointment_bp.route("/reschedule/<int:id>", methods=["GET", "POST"])
@login_required
def reschedule(id):
    appointment = Appointment.query.get_or_404(id)
    user = get_current_user_from_request()
    
    if user.role == "Patient" and appointment.patient_id != user.patient_profile.id:
        flash("Unauthorized action", "danger")
        return redirect(url_for("dashboard.index"))
        
    if request.method == "POST":
        appt_date_str = request.form.get("appointment_date")
        slot = request.form.get("time_slot")
        
        appointment.appointment_date = datetime.strptime(appt_date_str, "%Y-%m-%d").date()
        appointment.time_slot = slot
        appointment.status = "Pending"  # Needs to be re-confirmed/reviewed if reschedule by patient
        db.session.commit()
        
        flash("Appointment rescheduled successfully. Please check confirmation.", "success")
        return redirect(url_for("appointment.history"))
        
    return render_template("appointment/reschedule.html", appointment=appointment)

@appointment_bp.route("/ticket/<int:id>")
@login_required
def download_ticket(id):
    appointment = Appointment.query.get_or_404(id)
    user = get_current_user_from_request()
    
    if user.role == "Patient" and appointment.patient_id != user.patient_profile.id:
        return jsonify({"message": "Unauthorized"}), 403
        
    pdf_buffer = PDFGenerator.generate_appointment_ticket(appointment)
    filename = f"Appointment_Pass_{appointment.id}.pdf"
    
    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name=filename,
        mimetype="application/pdf"
    )

@appointment_bp.route("/verify/<int:id>", methods=["GET", "POST"])
@login_required
@roles_required("Super Admin", "Hospital Admin", "Receptionist", "Doctor")
def verify(id):
    """
    Check-in verification view for reception desk staff
    """
    appointment = Appointment.query.get_or_404(id)
    
    if request.method == "POST":
        action = request.form.get("action")
        if action == "checkin":
            appointment.status = "Confirmed"
            db.session.commit()
            flash("Patient successfully checked in at clinic desk.", "success")
        elif action == "complete":
            appointment.status = "Completed"
            db.session.commit()
            flash("Appointment consultation marked as Completed.", "success")
            
        return redirect(url_for("appointment.history"))
        
    return render_template("appointment/verify.html", appointment=appointment)

@appointment_bp.route("/review/<int:id>", methods=["POST"])
@login_required
@roles_required("Patient")
def review(id):
    appointment = Appointment.query.get_or_404(id)
    user = get_current_user_from_request()
    
    if appointment.patient_id != user.patient_profile.id:
        flash("Unauthorized", "danger")
        return redirect(url_for("appointment.history"))
        
    rating = int(request.form.get("rating", 5))
    review_text = request.form.get("review", "")
    
    appointment.rating = rating
    appointment.review = review_text
    db.session.commit()
    
    flash("Thank you for your rating & feedback!", "success")
    return redirect(url_for("appointment.history"))
