import json
from flask import Blueprint, request, render_template, redirect, url_for, flash, session, jsonify
from app.database import db
from app.models.user import User
from app.models.doctor import Doctor
from app.models.hospital import Hospital
from app.utils.auth_helpers import login_required, roles_required, get_current_user_from_request

doctor_bp = Blueprint("doctor", __name__)

@doctor_bp.route("/")
@login_required
def index():
    specialization = request.args.get("specialization", "")
    search_query = request.args.get("search", "").strip()
    
    query = Doctor.query.join(User)
    
    if specialization:
        query = query.filter(Doctor.specialization == specialization)
        
    if search_query:
        query = query.filter(
            (User.name.ilike(f"%{search_query}%")) | 
            (Doctor.qualifications.ilike(f"%{search_query}%"))
        )
        
    doctors = query.all()
    
    # Get list of unique specializations for filter dropdown
    specs = db.session.query(Doctor.specialization).distinct().all()
    specializations = [s[0] for s in specs if s[0]]
    
    return render_template("doctor/list.html", doctors=doctors, specializations=specializations)

@doctor_bp.route("/profile", methods=["GET", "POST"])
@login_required
@roles_required("Doctor")
def profile():
    user = get_current_user_from_request()
    doctor = user.doctor_profile
    hospitals = Hospital.query.all()
    
    if request.method == "POST":
        doctor.specialization = request.form.get("specialization")
        doctor.qualifications = request.form.get("qualifications")
        doctor.experience_years = int(request.form.get("experience", 1))
        doctor.consultation_fee = float(request.form.get("consultation_fee", 500.0))
        
        h_id = request.form.get("hospital_id")
        doctor.hospital_id = int(h_id) if h_id else None
        
        # Load schedule from form checkboxes
        schedule = {}
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        for day in days:
            slots = request.form.getlist(f"slots_{day}")
            if slots:
                schedule[day] = slots
                
        doctor.set_availability(schedule)
        
        try:
            db.session.commit()
            flash("Doctor profile updated successfully!", "success")
            return redirect(url_for("doctor.profile"))
        except Exception as e:
            db.session.rollback()
            flash(f"Error saving profile: {str(e)}", "danger")
            
    return render_template("doctor/profile.html", doctor=doctor, hospitals=hospitals)

@doctor_bp.route("/api/<int:id>/slots")
@login_required
def get_available_slots(id):
    """
    API endpoint returning doctor's schedule by day
    """
    doctor = Doctor.query.get_or_404(id)
    return jsonify(doctor.get_availability())
