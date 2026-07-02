import math
from flask import Blueprint, request, render_template, redirect, url_for, flash, session, jsonify
from app.database import db
from app.models.user import User
from app.models.patient import Patient
from app.models.hospital import Hospital
from app.models.ambulance import Ambulance, AmbulanceRequest
from app.utils.auth_helpers import login_required, roles_required, get_current_user_from_request
from app.utils.notification_service import NotificationService

ambulance_bp = Blueprint("ambulance", __name__)

def calculate_distance(lat1, lon1, lat2, lon2):
    """
    Standard Haversine formula to compute distance in km
    """
    R = 6371.0 # Earth radius
    
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    
    a = math.sin(dlat / 2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    return R * c

@ambulance_bp.route("/sos", methods=["GET", "POST"])
@login_required
def sos():
    user = get_current_user_from_request()
    
    if request.method == "POST":
        # Parse SOS trigger parameters
        lat = float(request.form.get("latitude", 12.9716))
        lon = float(request.form.get("longitude", 77.5946))
        address = request.form.get("address", "SOS Emergency Location Triggered")
        
        patient_id = None
        if user.role == "Patient" and user.patient_profile:
            patient_id = user.patient_profile.id
            
        # 1. Find nearest Available ambulance
        available_ambulances = Ambulance.query.filter_by(status="Available").all()
        assigned_ambulance = None
        min_dist = float("inf")
        
        for amb in available_ambulances:
            dist = calculate_distance(lat, lon, amb.latitude, amb.longitude)
            if dist < min_dist:
                min_dist = dist
                assigned_ambulance = amb
                
        # 2. Find nearest Hospital
        hospitals = Hospital.query.all()
        nearest_hospital = None
        min_h_dist = float("inf")
        for h in hospitals:
            h_dist = calculate_distance(lat, lon, h.latitude, h.longitude)
            if h_dist < min_h_dist:
                min_h_dist = h_dist
                nearest_hospital = h
                
        # 3. Create request
        amb_req = AmbulanceRequest(
            patient_id=patient_id,
            pickup_address=address,
            latitude=lat,
            longitude=lon,
            priority="Critical",
            status="Requested",
            eta_minutes=10
        )
        
        if assigned_ambulance:
            amb_req.ambulance_id = assigned_ambulance.id
            amb_req.status = "Dispatched"
            assigned_ambulance.status = "On_Duty"
            # Estimate ETA based on 30km/h average speed (dist / 0.5 km per min)
            amb_req.eta_minutes = max(3, int(min_dist / 0.5))
            
        if nearest_hospital:
            amb_req.destination_hospital_id = nearest_hospital.id
            
        db.session.add(amb_req)
        db.session.commit()
        
        # Dispatch notifications
        if assigned_ambulance:
            driver_phone = assigned_ambulance.user.phone
            driver_msg = (
                f"🚨 EMERGENCY SOS DISPATCH!\n"
                f"Pickup Address: {address}\n"
                f"Map Coordinates: {lat}, {lon}\n"
                f"Dest Hospital: {nearest_hospital.name if nearest_hospital else 'Unassigned'}\n"
                f"Proceed immediately!"
            )
            NotificationService.send_sms(driver_phone, driver_msg)
            
        # Send SMS to patient
        NotificationService.send_sms(
            user.phone, 
            f"MediCore AI SOS Alert Received. Ambulance {assigned_ambulance.vehicle_number if assigned_ambulance else 'Unassigned'} has been dispatched. ETA: {amb_req.eta_minutes} mins."
        )
        
        # Send Email to Hospital
        if nearest_hospital:
            h_email = f"emergency@{nearest_hospital.name.lower().replace(' ', '')}.com"
            h_msg = f"Alert: Incoming critical patient from SOS trigger. Location: {address}. ETA: {amb_req.eta_minutes} minutes."
            NotificationService.send_email(h_email, "CRITICAL: Incoming Ambulance SOS Dispatch", h_msg)
            
        return jsonify({
            "status": "success",
            "request_id": amb_req.id,
            "eta": amb_req.eta_minutes,
            "assigned_vehicle": assigned_ambulance.vehicle_number if assigned_ambulance else "Searching...",
            "driver_name": assigned_ambulance.user.name if assigned_ambulance else "Searching..."
        })
        
    return render_template("ambulance/sos.html")

@ambulance_bp.route("/track/<int:id>")
@login_required
def track(id):
    request_obj = AmbulanceRequest.query.get_or_404(id)
    return render_template("ambulance/track.html", req=request_obj)

@ambulance_bp.route("/api/track/<int:id>")
@login_required
def track_api(id):
    """
    Dynamic GPS Tracking Simulation API.
    Increments coordinates towards target to show motion on map.
    """
    req = AmbulanceRequest.query.get_or_404(id)
    amb = req.ambulance
    hosp = req.hospital
    
    if not amb:
        return jsonify({"status": "Waiting for assignment"})
        
    # Simulation Logic:
    # If state is Dispatched, move ambulance closer to patient (pickup location)
    # If state is Arrived, wait a bit, then change state to Dispatched to Hospital
    # If state is Transporting, move ambulance from patient towards hospital
    # If state is Completed, ambulance status back to Available
    
    current_lat = amb.latitude
    current_lon = amb.longitude
    
    target_lat = req.latitude
    target_lon = req.longitude
    
    step_fraction = 0.15 # Move 15% closer each API call (for simulation demo)
    
    status_changed = False
    
    if req.status == "Dispatched":
        # Move towards Patient
        dist = calculate_distance(current_lat, current_lon, target_lat, target_lon)
        if dist < 0.05: # Close enough
            req.status = "Arrived"
            req.eta_minutes = 0
            current_lat = target_lat
            current_lon = target_lon
            status_changed = True
        else:
            current_lat += (target_lat - current_lat) * step_fraction
            current_lon += (target_lon - current_lon) * step_fraction
            req.eta_minutes = max(1, int(dist / 0.5))
            
    elif req.status == "Arrived":
        # Simulating loading patient, state transitions to Transporting
        req.status = "Transporting"
        status_changed = True
        
    elif req.status == "Transporting":
        if hosp:
            target_lat = hosp.latitude
            target_lon = hosp.longitude
            dist = calculate_distance(current_lat, current_lon, target_lat, target_lon)
            if dist < 0.05: # Reached hospital
                req.status = "Completed"
                amb.status = "Available"
                current_lat = target_lat
                current_lon = target_lon
                status_changed = True
            else:
                current_lat += (target_lat - current_lat) * step_fraction
                current_lon += (target_lon - current_lon) * step_fraction
                req.eta_minutes = max(1, int(dist / 0.5))
        else:
            # If no destination hospital, complete immediately
            req.status = "Completed"
            amb.status = "Available"
            status_changed = True
            
    # Update ambulance GPS in database
    amb.latitude = current_lat
    amb.longitude = current_lon
    
    if status_changed:
        db.session.commit()
        
    db.session.commit()
    
    return jsonify({
        "status": req.status,
        "eta": req.eta_minutes,
        "ambulance": {
            "lat": amb.latitude,
            "lon": amb.longitude,
            "vehicle": amb.vehicle_number,
            "driver": amb.user.name,
            "phone": amb.user.phone
        },
        "patient": {
            "lat": req.latitude,
            "lon": req.longitude
        },
        "hospital": {
            "name": hosp.name if hosp else "Unassigned",
            "lat": hosp.latitude if hosp else None,
            "lon": hosp.longitude if hosp else None
        }
    })

@ambulance_bp.route("/driver/jobs")
@login_required
@roles_required("Ambulance Driver")
def driver_jobs():
    user = get_current_user_from_request()
    driver = user.ambulance_profile
    active_requests = AmbulanceRequest.query.filter_by(ambulance_id=driver.id).filter(AmbulanceRequest.status != "Completed").all()
    past_trips = AmbulanceRequest.query.filter_by(ambulance_id=driver.id, status="Completed").all()
    
    return render_template("ambulance/driver_jobs.html", active=active_requests, past=past_trips, driver=driver)

@ambulance_bp.route("/driver/status", methods=["POST"])
@login_required
@roles_required("Ambulance Driver")
def driver_status():
    user = get_current_user_from_request()
    driver = user.ambulance_profile
    
    new_status = request.form.get("status")
    if new_status in ["Available", "Offline"]:
        driver.status = new_status
        db.session.commit()
        flash(f"Vehicle status updated to {new_status}.", "success")
        
    return redirect(url_for("ambulance.driver_jobs"))
