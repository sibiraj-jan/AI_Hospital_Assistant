from datetime import datetime
from app.database import db

class Appointment(db.Model):
    __tablename__ = "appointments"
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey("doctors.id", ondelete="CASCADE"), nullable=False)
    appointment_date = db.Column(db.Date, nullable=False)
    time_slot = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(50), default="Pending") # Pending, Confirmed, Cancelled, Completed
    qr_code_path = db.Column(db.String(255), nullable=True) # Path to QR code image
    is_paid = db.Column(db.Boolean, default=False)
    rating = db.Column(db.Integer, nullable=True)
    review = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            "id": self.id,
            "patient_id": self.patient_id,
            "patient_name": self.patient.user.name if (self.patient and self.patient.user) else "Unknown",
            "doctor_id": self.doctor_id,
            "doctor_name": self.doctor.user.name if (self.doctor and self.doctor.user) else "Unknown",
            "specialization": self.doctor.specialization if self.doctor else "",
            "appointment_date": self.appointment_date.strftime("%Y-%m-%d"),
            "time_slot": self.time_slot,
            "status": self.status,
            "qr_code_path": self.qr_code_path,
            "is_paid": self.is_paid,
            "rating": self.rating,
            "review": self.review,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S")
        }
