from datetime import datetime
from app.database import db

class DiagnosisLog(db.Model):
    __tablename__ = "diagnosis_logs"
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    symptoms = db.Column(db.Text, nullable=False)  # Comma-separated symptoms
    predicted_disease = db.Column(db.String(100), nullable=False)
    confidence_score = db.Column(db.Float, nullable=False)
    severity = db.Column(db.String(20), nullable=False)  # Low, Medium, High
    recommended_dept = db.Column(db.String(100), nullable=False)
    suggested_medicines = db.Column(db.Text, nullable=True) # Comma-separated medicines
    lifestyle_advice = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            "id": self.id,
            "patient_id": self.patient_id,
            "patient_name": self.patient.user.name if (self.patient and self.patient.user) else "Unknown",
            "symptoms": self.symptoms,
            "predicted_disease": self.predicted_disease,
            "confidence_score": self.confidence_score,
            "severity": self.severity,
            "recommended_dept": self.recommended_dept,
            "suggested_medicines": self.suggested_medicines,
            "lifestyle_advice": self.lifestyle_advice,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S")
        }
