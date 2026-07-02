from datetime import datetime
from app.database import db

class Ambulance(db.Model):
    __tablename__ = "ambulances"
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    vehicle_number = db.Column(db.String(50), nullable=False)
    latitude = db.Column(db.Float, default=12.9716) # Default to city center coordinates
    longitude = db.Column(db.Float, default=77.5946)
    status = db.Column(db.String(50), default="Available") # Available, On_Duty, Offline
    
    # Relationships
    requests = db.relationship("AmbulanceRequest", backref="ambulance", lazy="dynamic")
    
    def to_dict(self):
        return {
            "id": self.id,
            "driver_name": self.user.name if self.user else "Unknown",
            "driver_phone": self.user.phone if self.user else "Unknown",
            "vehicle_number": self.vehicle_number,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "status": self.status
        }

class AmbulanceRequest(db.Model):
    __tablename__ = "ambulance_requests"
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id", ondelete="SET NULL"), nullable=True)
    ambulance_id = db.Column(db.Integer, db.ForeignKey("ambulances.id", ondelete="SET NULL"), nullable=True)
    pickup_address = db.Column(db.String(255), nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    destination_hospital_id = db.Column(db.Integer, db.ForeignKey("hospitals.id", ondelete="SET NULL"), nullable=True)
    status = db.Column(db.String(50), default="Requested") # Requested, Dispatched, Arrived, Completed
    priority = db.Column(db.String(50), default="Medium") # Low, Medium, High, Critical
    eta_minutes = db.Column(db.Integer, default=15)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            "id": self.id,
            "patient_name": self.patient.user.name if (self.patient and self.patient.user) else "Emergency Incident",
            "patient_phone": self.patient.user.phone if (self.patient and self.patient.user) else "Unknown",
            "ambulance_id": self.ambulance_id,
            "vehicle_number": self.ambulance.vehicle_number if self.ambulance else "Unassigned",
            "driver_name": self.ambulance.user.name if (self.ambulance and self.ambulance.user) else "Unassigned",
            "pickup_address": self.pickup_address,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "destination_hospital": self.hospital.name if self.hospital else "Unassigned",
            "status": self.status,
            "priority": self.priority,
            "eta_minutes": self.eta_minutes,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S")
        }
