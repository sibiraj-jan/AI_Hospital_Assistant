from flask import Blueprint, render_template, session, redirect, url_for, jsonify
from sqlalchemy import func
from app.database import db
from app.models.user import User
from app.models.patient import Patient
from app.models.doctor import Doctor
from app.models.hospital import Hospital
from app.models.appointment import Appointment
from app.models.ambulance import Ambulance, AmbulanceRequest
from app.models.medicine import MedicineReminder
from app.models.diagnosis import DiagnosisLog
from app.utils.auth_helpers import login_required, get_current_user_from_request

dashboard_bp = Blueprint("dashboard", __name__)

@dashboard_bp.route("/")
@login_required
def index():
    user = get_current_user_from_request()
    if not user:
        return redirect(url_for("auth.login"))
        
    role = user.role
    
    # Base Stats for Admin / Super Admin dashboards
    stats = {}
    if role in ["Super Admin", "Hospital Admin", "Receptionist"]:
        stats["total_patients"] = Patient.query.count()
        stats["total_doctors"] = Doctor.query.count()
        stats["total_hospitals"] = Hospital.query.count()
        stats["total_ambulances"] = Ambulance.query.count()
        stats["total_appointments"] = Appointment.query.count()
        
        # Calculate revenue: sum of consulting fees for paid appointments
        paid_appointments = Appointment.query.filter_by(is_paid=True).all()
        stats["total_revenue"] = sum(appt.doctor.consultation_fee for appt in paid_appointments if appt.doctor)
        
        stats["emergency_cases"] = AmbulanceRequest.query.filter(AmbulanceRequest.status != "Completed").count()
        stats["active_medicines"] = MedicineReminder.query.filter_by(status=True).count()
        
    elif role == "Patient":
        patient = user.patient_profile
        if not patient:
            # Safe boundary condition
            patient = Patient(user_id=user.id)
            db.session.add(patient)
            db.session.commit()
            
        stats["my_appointments"] = Appointment.query.filter_by(patient_id=patient.id).count()
        stats["my_reminders"] = MedicineReminder.query.filter_by(patient_id=patient.id, status=True).count()
        stats["my_diagnoses"] = DiagnosisLog.query.filter_by(patient_id=patient.id).count()
        stats["active_sos"] = AmbulanceRequest.query.filter_by(patient_id=patient.id).filter(AmbulanceRequest.status != "Completed").count()
        
    elif role == "Doctor":
        doctor = user.doctor_profile
        if not doctor:
            # Safe boundary
            doctor = Doctor(user_id=user.id, specialization="General", qualifications="MBBS", experience_years=1)
            db.session.add(doctor)
            db.session.commit()
            
        stats["my_appointments"] = Appointment.query.filter_by(doctor_id=doctor.id).count()
        stats["pending_appointments"] = Appointment.query.filter_by(doctor_id=doctor.id, status="Pending").count()
        stats["completed_consultations"] = Appointment.query.filter_by(doctor_id=doctor.id, status="Completed").count()
        
        # Total doctor earnings
        paid_appt = Appointment.query.filter_by(doctor_id=doctor.id, is_paid=True).all()
        stats["my_revenue"] = len(paid_appt) * doctor.consultation_fee

    elif role == "Ambulance Driver":
        driver = user.ambulance_profile
        if not driver:
            driver = Ambulance(user_id=user.id, vehicle_number="MH-12-XX-0000")
            db.session.add(driver)
            db.session.commit()
            
        stats["active_duty"] = AmbulanceRequest.query.filter_by(ambulance_id=driver.id).filter(AmbulanceRequest.status != "Completed").first()
        stats["completed_trips"] = AmbulanceRequest.query.filter_by(ambulance_id=driver.id, status="Completed").count()
        stats["vehicle_number"] = driver.vehicle_number
        stats["current_status"] = driver.status

    # Render target dashboards depending on the user role
    role_to_template = {
        "Super Admin": "dashboard/super_admin.html",
        "Hospital Admin": "dashboard/hospital_admin.html",
        "Doctor": "dashboard/doctor.html",
        "Receptionist": "dashboard/receptionist.html",
        "Patient": "dashboard/patient.html",
        "Ambulance Driver": "dashboard/driver.html"
    }
    
    template = role_to_template.get(role, "dashboard/patient.html")
    return render_template(template, stats=stats, user=user)

@dashboard_bp.route("/api/stats")
@login_required
def get_chart_data():
    """
    REST API returning details for Chart.js dashboard charts
    """
    # 1. Disease Analytics (Top predicted diseases)
    disease_counts = db.session.query(
        DiagnosisLog.predicted_disease, func.count(DiagnosisLog.id)
    ).group_by(DiagnosisLog.predicted_disease).all()
    
    disease_data = {
        "labels": [d[0] for d in disease_counts] if disease_counts else ["Cold", "Flu", "Migraine", "COVID-19"],
        "values": [d[1] for d in disease_counts] if disease_counts else [10, 5, 8, 3]
    }
    
    # 2. Appointment Statistics (Pending, Confirmed, Cancelled, Completed)
    status_counts = db.session.query(
        Appointment.status, func.count(Appointment.id)
    ).group_by(Appointment.status).all()
    
    status_map = {s[0]: s[1] for s in status_counts}
    appointment_data = {
        "labels": ["Pending", "Confirmed", "Cancelled", "Completed"],
        "values": [
            status_map.get("Pending", 0),
            status_map.get("Confirmed", 0),
            status_map.get("Cancelled", 0),
            status_map.get("Completed", 0)
        ]
    }
    
    # 3. Monthly Patients (Dummy Trend data matching standard year, or dynamically computed)
    monthly_enrollment = {
        "labels": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
        "values": [12, 19, 3, 5, 2, 3, 10, 15, 25, 30, 45, 50]
    }
    
    # 4. Revenue Graph (Monthly Revenue totals matching mock or real records)
    monthly_revenue = {
        "labels": ["Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
        "values": [5000, 10000, 15000, 22000, 31000, 45000]
    }
    
    # 5. Ambulance Requests status counts
    amb_counts = db.session.query(
        AmbulanceRequest.status, func.count(AmbulanceRequest.id)
    ).group_by(AmbulanceRequest.status).all()
    amb_map = {a[0]: a[1] for a in amb_counts}
    ambulance_data = {
        "labels": ["Requested", "Dispatched", "Arrived", "Completed"],
        "values": [
            amb_map.get("Requested", 0),
            amb_map.get("Dispatched", 0),
            amb_map.get("Arrived", 0),
            amb_map.get("Completed", 0)
        ]
    }
    
    # 6. AI prediction severity counts
    sev_counts = db.session.query(
        DiagnosisLog.severity, func.count(DiagnosisLog.id)
    ).group_by(DiagnosisLog.severity).all()
    sev_map = {s[0]: s[1] for s in sev_counts}
    severity_data = {
        "labels": ["Low", "Medium", "High"],
        "values": [
            sev_map.get("Low", 0),
            sev_map.get("Medium", 0),
            sev_map.get("High", 0)
        ]
    }

    return jsonify({
        "disease_analytics": disease_data,
        "appointment_stats": appointment_data,
        "monthly_patients": monthly_enrollment,
        "revenue_growth": monthly_revenue,
        "ambulance_requests": ambulance_data,
        "ai_severity": severity_data
    })
