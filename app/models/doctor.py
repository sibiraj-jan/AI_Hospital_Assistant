import json
from app.database import db

class Doctor(db.Model):
    __tablename__ = "doctors"
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    specialization = db.Column(db.String(100), nullable=False)
    qualifications = db.Column(db.String(200), nullable=False)
    experience_years = db.Column(db.Integer, nullable=False)
    consultation_fee = db.Column(db.Float, default=500.0)
    availability_json = db.Column(db.Text, nullable=True) # Ex: {"Monday": ["09:00-12:00", "14:00-17:00"], "Tuesday": ["09:00-12:00"]}
    hospital_id = db.Column(db.Integer, db.ForeignKey("hospitals.id", ondelete="SET NULL"), nullable=True)
    
    # Relationships
    appointments = db.relationship("Appointment", backref="doctor", lazy="dynamic", cascade="all, delete-orphan")
    
    def get_availability(self):
        if not self.availability_json:
            return {}
        try:
            return json.loads(self.availability_json)
        except Exception:
            return {}
            
    def set_availability(self, sched_dict):
        self.availability_json = json.dumps(sched_dict)
        
    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "name": self.user.name if self.user else "",
            "email": self.user.email if self.user else "",
            "phone": self.user.phone if self.user else "",
            "specialization": self.specialization,
            "qualifications": self.qualifications,
            "experience_years": self.experience_years,
            "consultation_fee": self.consultation_fee,
            "availability": self.get_availability(),
            "hospital_name": self.hospital.name if self.hospital else "Independent Clinic"
        }
