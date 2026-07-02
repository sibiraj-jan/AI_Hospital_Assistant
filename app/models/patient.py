from app.database import db

class Patient(db.Model):
    __tablename__ = "patients"
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    blood_group = db.Column(db.String(10), nullable=True)
    allergies = db.Column(db.String(255), nullable=True)
    bmi = db.Column(db.Float, nullable=True)
    chronic_diseases = db.Column(db.String(255), nullable=True)
    medical_history = db.Column(db.Text, nullable=True)
    
    # Relationships
    appointments = db.relationship("Appointment", backref="patient", lazy="dynamic", cascade="all, delete-orphan")
    reminders = db.relationship("MedicineReminder", backref="patient", lazy="dynamic", cascade="all, delete-orphan")
    diagnoses = db.relationship("DiagnosisLog", backref="patient", lazy="dynamic", cascade="all, delete-orphan")
    ambulance_requests = db.relationship("AmbulanceRequest", backref="patient", lazy="dynamic", cascade="all, delete-orphan")
    
    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "name": self.user.name if self.user else "",
            "email": self.user.email if self.user else "",
            "phone": self.user.phone if self.user else "",
            "blood_group": self.blood_group,
            "allergies": self.allergies,
            "bmi": self.bmi,
            "chronic_diseases": self.chronic_diseases,
            "medical_history": self.medical_history
        }
