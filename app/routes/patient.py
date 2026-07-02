from flask import Blueprint, request, render_template, redirect, url_for, flash, send_file, session, jsonify
from app.database import db
from app.models.user import User
from app.models.patient import Patient
from app.models.diagnosis import DiagnosisLog
from app.models.appointment import Appointment
from app.utils.auth_helpers import login_required, roles_required, get_current_user_from_request
from app.utils.pdf_generator import PDFGenerator

patient_bp = Blueprint("patient", __name__)

@patient_bp.route("/")
@login_required
@roles_required("Super Admin", "Hospital Admin", "Doctor", "Receptionist")
def index():
    # Search and filters
    search_query = request.args.get("search", "").strip()
    blood_group = request.args.get("blood_group", "")
    disease = request.args.get("disease", "")
    
    query = Patient.query.join(User)
    
    if search_query:
        query = query.filter(
            (User.name.ilike(f"%{search_query}%")) | 
            (User.email.ilike(f"%{search_query}%")) | 
            (User.phone.ilike(f"%{search_query}%"))
        )
        
    if blood_group:
        query = query.filter(Patient.blood_group == blood_group)
        
    if disease:
        query = query.filter(Patient.chronic_diseases.ilike(f"%{disease}%"))
        
    # Simple pagination
    page = request.args.get("page", 1, type=int)
    pagination = query.paginate(page=page, per_page=10, error_out=False)
    patients = pagination.items
    
    return render_template("patient/list.html", patients=patients, pagination=pagination)

@patient_bp.route("/add", methods=["GET", "POST"])
@login_required
@roles_required("Super Admin", "Hospital Admin", "Receptionist")
def add():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        phone = request.form.get("phone")
        password = request.form.get("password", "Medicore@123")  # default password
        blood_group = request.form.get("blood_group")
        allergies = request.form.get("allergies")
        bmi = request.form.get("bmi")
        chronic_diseases = request.form.get("chronic_diseases")
        medical_history = request.form.get("medical_history")
        
        # Check if email exists
        if User.query.filter_by(email=email).first():
            flash("Email already exists", "danger")
            return redirect(url_for("patient.add"))
            
        try:
            # Create core user
            user = User(name=name, email=email, phone=phone, role="Patient", is_verified=True)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            
            # Create patient profile
            patient = Patient(
                user_id=user.id,
                blood_group=blood_group,
                allergies=allergies,
                bmi=float(bmi) if bmi else None,
                chronic_diseases=chronic_diseases,
                medical_history=medical_history
            )
            db.session.add(patient)
            db.session.commit()
            
            flash("Patient added successfully!", "success")
            return redirect(url_for("patient.index"))
        except Exception as e:
            db.session.rollback()
            flash(f"Error adding patient: {str(e)}", "danger")
            
    return render_template("patient/add.html")

@patient_bp.route("/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit(id):
    patient = Patient.query.get_or_404(id)
    user = get_current_user_from_request()
    
    # Restrict permissions: Patients can only edit their own profiles
    if user.role == "Patient" and patient.user_id != user.id:
        flash("Unauthorized action", "danger")
        return redirect(url_for("dashboard.index"))
        
    if request.method == "POST":
        patient.user.name = request.form.get("name")
        patient.user.phone = request.form.get("phone")
        patient.blood_group = request.form.get("blood_group")
        patient.allergies = request.form.get("allergies")
        
        bmi = request.form.get("bmi")
        patient.bmi = float(bmi) if bmi else None
        
        patient.chronic_diseases = request.form.get("chronic_diseases")
        patient.medical_history = request.form.get("medical_history")
        
        try:
            db.session.commit()
            flash("Patient profile updated successfully!", "success")
            if user.role == "Patient":
                return redirect(url_for("patient.profile"))
            return redirect(url_for("patient.index"))
        except Exception as e:
            db.session.rollback()
            flash(f"Error updating patient: {str(e)}", "danger")
            
    return render_template("patient/edit.html", patient=patient)

@patient_bp.route("/delete/<int:id>", methods=["POST"])
@login_required
@roles_required("Super Admin", "Hospital Admin")
def delete(id):
    patient = Patient.query.get_or_404(id)
    user = patient.user
    
    try:
        db.session.delete(patient)
        db.session.delete(user)
        db.session.commit()
        flash("Patient profile deleted successfully.", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Error deleting patient: {str(e)}", "danger")
        
    return redirect(url_for("patient.index"))

@patient_bp.route("/profile")
@login_required
@roles_required("Patient")
def profile():
    user = get_current_user_from_request()
    patient = user.patient_profile
    return render_template("patient/profile.html", patient=patient)

@patient_bp.route("/<int:id>/medical-history")
@login_required
def medical_history(id):
    patient = Patient.query.get_or_404(id)
    user = get_current_user_from_request()
    
    # Restrict medical history access
    if user.role == "Patient" and patient.user_id != user.id:
        flash("Unauthorized access to health records", "danger")
        return redirect(url_for("dashboard.index"))
        
    diagnoses = patient.diagnoses.order_by(DiagnosisLog.created_at.desc()).all()
    appointments = patient.appointments.order_by(Appointment.appointment_date.desc()).all()
    
    return render_template("patient/medical_history.html", patient=patient, diagnoses=diagnoses, appointments=appointments)

@patient_bp.route("/<int:id>/export-pdf")
@login_required
def export_pdf(id):
    patient = Patient.query.get_or_404(id)
    user = get_current_user_from_request()
    
    if user.role == "Patient" and patient.user_id != user.id:
        return jsonify({"message": "Unauthorized"}), 403
        
    diagnoses = patient.diagnoses.order_by(DiagnosisLog.created_at.desc()).all()
    appointments = patient.appointments.order_by(Appointment.appointment_date.desc()).all()
    
    pdf_buffer = PDFGenerator.generate_medical_report(patient, diagnoses, appointments)
    
    filename = f"Medical_Report_{patient.user.name.replace(' ', '_')}.pdf"
    
    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name=filename,
        mimetype="application/pdf"
    )
