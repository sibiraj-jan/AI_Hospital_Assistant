import os
os.environ["PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION"] = "python"
from app import create_app
from app.database import db
from app.models.user import User
from app.models.hospital import Hospital
from app.models.doctor import Doctor
from app.models.patient import Patient
from app.models.ambulance import Ambulance
from app.ai_models.predictor import MedicalPredictor

def seed_database():
    print("Initializing Database tables...")
    db.create_all()
    
    # 1. Check if users are already seeded
    if User.query.filter_by(email="admin@medicore.com").first():
        print("Database already contains seeded records. Skipping seeder.")
        return
        
    print("Seeding Facility Network (Hospitals)...")
    # Bangalore Lat/Lon references
    hospitals = [
        Hospital(name="Apollo Hospital", address="Indiranagar, Bangalore", latitude=12.9606, longitude=77.6416, contact_number="080-46688888", rating=4.8),
        Hospital(name="Fortis Hospital", address="Bannerghatta Road, Bangalore", latitude=12.9082, longitude=77.6015, contact_number="080-66214444", rating=4.6),
        Hospital(name="Manipal Hospital", address="HAL Airport Road, Bangalore", latitude=12.9592, longitude=77.6454, contact_number="080-25024444", rating=4.7),
        Hospital(name="Narayana Health", address="Electronic City, Bangalore", latitude=12.7948, longitude=77.6978, contact_number="080-71222222", rating=4.5),
        Hospital(name="Aster CMI Hospital", address="Hebbal, Bangalore", latitude=13.0487, longitude=77.5937, contact_number="080-43344444", rating=4.7)
    ]
    for h in hospitals:
        db.session.add(h)
    db.session.commit()
    print(f"Seeded {len(hospitals)} hospital branches.")
    
    # 2. Seed Super Admin
    print("Seeding Administrative Accounts...")
    admin = User(name="System Administrator", email="admin@medicore.com", phone="+91 9000000000", role="Super Admin", is_verified=True)
    admin.set_password("admin123")
    db.session.add(admin)
    
    # 3. Seed Doctors
    print("Seeding Specialists Profiles...")
    doc1_user = User(name="Arvind Swamy", email="arvind@medicore.com", phone="+91 9999988888", role="Doctor", is_verified=True)
    doc1_user.set_password("doctor123")
    db.session.add(doc1_user)
    db.session.commit()
    
    h_apollo = Hospital.query.filter_by(name="Apollo Hospital").first()
    doc1 = Doctor(
        user_id=doc1_user.id,
        specialization="Cardiology",
        qualifications="MBBS, MD (Cardiology), FACC",
        experience_years=15,
        consultation_fee=800.0,
        hospital_id=h_apollo.id
    )
    doc1.set_availability({
        "Monday": ["09:00-13:00", "14:00-18:00"],
        "Wednesday": ["09:00-13:00", "14:00-18:00"],
        "Friday": ["09:00-13:00", "14:00-18:00"]
    })
    db.session.add(doc1)
    
    doc2_user = User(name="Priya Sharma", email="priya@medicore.com", phone="+91 9888877777", role="Doctor", is_verified=True)
    doc2_user.set_password("doctor123")
    db.session.add(doc2_user)
    db.session.commit()
    
    h_manipal = Hospital.query.filter_by(name="Manipal Hospital").first()
    doc2 = Doctor(
        user_id=doc2_user.id,
        specialization="Pulmonology",
        qualifications="MBBS, MD, DM (Pulmonary Medicine)",
        experience_years=10,
        consultation_fee=700.0,
        hospital_id=h_manipal.id
    )
    doc2.set_availability({
        "Tuesday": ["14:00-18:00", "19:00-21:00"],
        "Thursday": ["09:00-13:00", "14:00-18:00"],
        "Saturday": ["09:00-13:00"]
    })
    db.session.add(doc2)
    
    doc3_user = User(name="Sneha Patil", email="sneha@medicore.com", phone="+91 9777766666", role="Doctor", is_verified=True)
    doc3_user.set_password("doctor123")
    db.session.add(doc3_user)
    db.session.commit()
    
    h_fortis = Hospital.query.filter_by(name="Fortis Hospital").first()
    doc3 = Doctor(
        user_id=doc3_user.id,
        specialization="Gastroenterology",
        qualifications="MBBS, MD, DNB (Gastroenterology)",
        experience_years=8,
        consultation_fee=600.0,
        hospital_id=h_fortis.id
    )
    doc3.set_availability({
        "Monday": ["09:00-13:00"],
        "Wednesday": ["14:00-18:00"],
        "Friday": ["19:00-21:00"]
    })
    db.session.add(doc3)
    db.session.commit()
    print("Seeded 3 specialist doctor accounts.")
    
    # 4. Seed Patients
    print("Seeding Patient Profiles...")
    p1_user = User(name="John Doe", email="john@medicore.com", phone="+91 9555544444", role="Patient", is_verified=True)
    p1_user.set_password("patient123")
    db.session.add(p1_user)
    db.session.commit()
    
    p1 = Patient(
        user_id=p1_user.id,
        blood_group="O+",
        allergies="Penicillin",
        bmi=23.4,
        chronic_diseases="None",
        medical_history="Appendectomy in 2021. Managed blood pressure."
    )
    db.session.add(p1)
    
    p2_user = User(name="Jane Smith", email="jane@medicore.com", phone="+91 9444433333", role="Patient", is_verified=True)
    p2_user.set_password("patient123")
    db.session.add(p2_user)
    db.session.commit()
    
    p2 = Patient(
        user_id=p2_user.id,
        blood_group="A-",
        allergies="None",
        bmi=21.2,
        chronic_diseases="Asthma",
        medical_history="Diagnosed with mild asthma. Inhaler active."
    )
    db.session.add(p2)
    db.session.commit()
    print("Seeded 2 patient profile logs.")
    
    # 5. Seed Ambulance Drivers
    print("Seeding Ambulance Responders...")
    d1_user = User(name="Ramesh Kumar", email="ramesh@medicore.com", phone="+91 9333322222", role="Ambulance Driver", is_verified=True)
    d1_user.set_password("driver123")
    db.session.add(d1_user)
    db.session.commit()
    
    driver1 = Ambulance(user_id=d1_user.id, vehicle_number="KA-01-EE-9999", latitude=12.9600, longitude=77.6400, status="Available")
    db.session.add(driver1)
    
    d2_user = User(name="Suresh Dev", email="suresh@medicore.com", phone="+91 9222211111", role="Ambulance Driver", is_verified=True)
    d2_user.set_password("driver123")
    db.session.add(d2_user)
    db.session.commit()
    
    driver2 = Ambulance(user_id=d2_user.id, vehicle_number="KA-01-FF-8888", latitude=12.9000, longitude=77.6000, status="Available")
    db.session.add(driver2)
    db.session.commit()
    print("Seeded 2 ambulance driver vehicle accounts.")
    
    print("\nDatabase Seeder completed successfully!")

def run_diagnostic_tests():
    print("\n-------------------------------------------")
    print("RUNNING AUTOMATED UNIT DIAGNOSTICS...")
    print("-------------------------------------------")
    
    # Check tables contents
    u_count = User.query.count()
    h_count = Hospital.query.count()
    d_count = Doctor.query.count()
    p_count = Patient.query.count()
    a_count = Ambulance.query.count()
    
    print(f"Users Registered: {u_count} (Expected: 8)")
    print(f"Hospitals Registered: {h_count} (Expected: 5)")
    print(f"Doctors Registered: {d_count} (Expected: 3)")
    print(f"Patients Registered: {p_count} (Expected: 2)")
    print(f"Ambulances Available: {a_count} (Expected: 2)")
    
    assert u_count == 8, f"User counts discrepancy: {u_count}"
    assert h_count == 5, f"Hospital counts discrepancy: {h_count}"
    
    # Test User Credentials
    test_user = User.query.filter_by(email="admin@medicore.com").first()
    assert test_user.check_password("admin123") == True, "Admin credentials verification failed!"
    assert test_user.check_password("wrongpass") == False, "Admin invalid password security check failed!"
    print("Pass: User credentials hashing and checking verified.")
    
    # Test ML Predictor loading / Fallback engine
    pred = MedicalPredictor()
    # Mock check: high severity triggers
    res = pred.predict(["fever", "cough", "shortness_of_breath"])
    print(f"AI Predictor Test: Input=['fever', 'cough', 'shortness_of_breath'] -> Disease={res['disease']}, Severity={res['severity']}")
    assert res["severity"] == "High", "AI severity boundary override failed!"
    print("Pass: AI Predictor algorithms verified successfully.")
    
    print("\nALL TEST SUITES PASSED SUCCESSFULLY! Ready to deploy.")

if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        seed_database()
        run_diagnostic_tests()
