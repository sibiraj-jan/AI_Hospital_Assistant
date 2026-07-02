from app.database import db

class Hospital(db.Model):
    __tablename__ = "hospitals"
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    contact_number = db.Column(db.String(20), nullable=False)
    rating = db.Column(db.Float, default=4.5)
    
    # Relationships
    doctors = db.relationship("Doctor", backref="hospital", lazy="dynamic")
    ambulance_requests = db.relationship("AmbulanceRequest", backref="hospital", lazy="dynamic")
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "address": self.address,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "contact_number": self.contact_number,
            "rating": self.rating
        }
