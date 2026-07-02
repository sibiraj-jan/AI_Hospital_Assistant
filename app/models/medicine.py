from datetime import datetime
from app.database import db

class MedicineReminder(db.Model):
    __tablename__ = "medicine_reminders"
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    medicine_name = db.Column(db.String(100), nullable=False)
    dosage = db.Column(db.String(100), nullable=False)  # e.g., "1 Tablet", "2 drops", "5ml"
    frequency = db.Column(db.String(50), default="Daily") # Daily, Weekly, Custom
    time_of_day = db.Column(db.String(100), nullable=False) # e.g. "08:00,20:00" (comma separated)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    last_sent = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.Boolean, default=True) # True = Active, False = Paused
    
    def to_dict(self):
        return {
            "id": self.id,
            "patient_id": self.patient_id,
            "patient_name": self.patient.user.name if (self.patient and self.patient.user) else "Unknown",
            "medicine_name": self.medicine_name,
            "dosage": self.dosage,
            "frequency": self.frequency,
            "time_of_day": self.time_of_day,
            "start_date": self.start_date.strftime("%Y-%m-%d"),
            "end_date": self.end_date.strftime("%Y-%m-%d"),
            "last_sent": self.last_sent.strftime("%Y-%m-%d %H:%M:%S") if self.last_sent else "Never",
            "status": self.status
        }
