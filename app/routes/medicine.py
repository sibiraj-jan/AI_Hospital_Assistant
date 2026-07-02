from datetime import datetime
from flask import Blueprint, request, render_template, redirect, url_for, flash, session, jsonify
from app.database import db
from app.models.user import User
from app.models.patient import Patient
from app.models.medicine import MedicineReminder
from app.models.notification import Notification
from app.utils.auth_helpers import login_required, roles_required, get_current_user_from_request
from app.utils.notification_service import NotificationService

medicine_bp = Blueprint("medicine", __name__)

@medicine_bp.route("/")
@login_required
def index():
    user = get_current_user_from_request()
    
    if user.role == "Patient":
        reminders = MedicineReminder.query.filter_by(patient_id=user.patient_profile.id).all()
    else:
        # Admins, Doctors, Receptionists can see all reminders
        reminders = MedicineReminder.query.all()
        
    return render_template("medicine/list.html", reminders=reminders)

@medicine_bp.route("/add", methods=["GET", "POST"])
@login_required
@roles_required("Patient", "Super Admin", "Hospital Admin")
def add():
    user = get_current_user_from_request()
    
    patient_id = None
    if user.role == "Patient":
        patient_id = user.patient_profile.id
        
    if request.method == "POST":
        med_name = request.form.get("medicine_name")
        dosage = request.form.get("dosage")
        freq = request.form.get("frequency", "Daily")
        times_list = request.form.getlist("times") # list of times selected, e.g. ["08:00", "20:00"]
        time_of_day = ",".join(times_list)
        
        start_date_str = request.form.get("start_date")
        end_date_str = request.form.get("end_date")
        
        if not patient_id:
            patient_id = int(request.form.get("patient_id"))
            
        start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
        end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()
        
        new_reminder = MedicineReminder(
            patient_id=patient_id,
            medicine_name=med_name,
            dosage=dosage,
            frequency=freq,
            time_of_day=time_of_day,
            start_date=start_date,
            end_date=end_date,
            status=True
        )
        
        db.session.add(new_reminder)
        db.session.commit()
        
        # Log setting reminder
        notif = Notification(
            user_id=user.id if user.role != "Patient" else user.id,
            message=f"Created medicine reminder for {med_name} ({dosage}) scheduled at {time_of_day}.",
            type="System"
        )
        db.session.add(notif)
        db.session.commit()
        
        flash("Medicine reminder added successfully!", "success")
        return redirect(url_for("medicine.index"))
        
    patients = Patient.query.all() if user.role != "Patient" else []
    return render_template("medicine/add.html", patients=patients)

@medicine_bp.route("/toggle/<int:id>", methods=["POST"])
@login_required
def toggle(id):
    reminder = MedicineReminder.query.get_or_404(id)
    user = get_current_user_from_request()
    
    if user.role == "Patient" and reminder.patient_id != user.patient_profile.id:
        return jsonify({"message": "Unauthorized"}), 403
        
    reminder.status = not reminder.status
    db.session.commit()
    
    state = "activated" if reminder.status else "paused"
    flash(f"Medicine reminder for {reminder.medicine_name} is now {state}.", "info")
    return redirect(url_for("medicine.index"))

@medicine_bp.route("/delete/<int:id>", methods=["POST"])
@login_required
def delete(id):
    reminder = MedicineReminder.query.get_or_404(id)
    user = get_current_user_from_request()
    
    if user.role == "Patient" and reminder.patient_id != user.patient_profile.id:
        return jsonify({"message": "Unauthorized"}), 403
        
    db.session.delete(reminder)
    db.session.commit()
    
    flash("Medicine reminder deleted successfully.", "success")
    return redirect(url_for("medicine.index"))

@medicine_bp.route("/api/trigger-alerts")
def trigger_alerts():
    """
    Automated check endpoint (could be called via Cron) to send reminders
    that match current time.
    For demonstration, we loop through all active reminders and trigger mock Email/SMS/WhatsApp.
    """
    now = datetime.now()
    current_time_str = now.strftime("%H:%M")
    
    active_reminders = MedicineReminder.query.filter_by(status=True).all()
    triggered_count = 0
    
    for rem in active_reminders:
        # Check if today falls in range
        if rem.start_date <= now.date() <= rem.end_date:
            times = rem.time_of_day.split(",")
            # For demonstration, if we trigger, we send it.
            # To avoid spamming, we can check if last_sent is today, or just trigger it.
            # In a real cron, we verify if current_time matches one of the times or within 5 minutes.
            
            p_user = rem.patient.user
            msg = f"⏰ MEDICORE REMINDER: Hi {p_user.name}, it is time to take your medicine: {rem.medicine_name} ({rem.dosage}). Frequency: {rem.frequency}."
            
            # Send SMS, Email & WhatsApp
            NotificationService.send_email(p_user.email, f"Medicine Reminder: {rem.medicine_name}", msg)
            NotificationService.send_sms(p_user.phone, msg)
            NotificationService.send_whatsapp(p_user.phone, msg)
            
            # Save notifications log in database
            notif = Notification(user_id=p_user.id, message=msg, type="WhatsApp")
            db.session.add(notif)
            
            rem.last_sent = now
            triggered_count += 1
            
    db.session.commit()
    return jsonify({"status": "success", "triggered_reminders": triggered_count})
