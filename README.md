# MediCore AI – Intelligent Healthcare & Emergency Management System

**MediCore AI** is a production-ready, enterprise-level healthcare portal designed for hospitals, specialists, ambulance fleets, and patients. It acts as a comprehensive startup product similar to Microsoft Health and Google Health, featuring custom scikit-learn machine learning predictions and Google Gemini LLM chatbot integrations.

---

## 🌟 Key Features

### 🔐 1. Authentication & Security
- **Role-Based Routing**: Custom dashboard access levels for **Super Admin, Hospital Admin, Doctor, Receptionist, Patient,** and **Ambulance Driver**.
- **JWT Cryptography**: Transmits authorization states securely inside HttpOnly cookies, combined with standard user session parameters.
- **OTP Verification**: Verifies email signups using 6-digit verification codes (Gmail/SMTP default, logs fallback).
- **Protection Systems**: Fully protected against SQL Injection, CSRF, and Cross-Site Scripting (XSS) via SQLAlchemy and Flask parameters.

### 🧠 2. AI Diagnostics Checker
- **Symptom Classifier**: A Random Forest Classifier trained on 16 symptom inputs (fever, cough, body aches, chest pain) to predict 12 diseases.
- **Precision Metrics**: Returns prediction confidence percentages and recommended medical clinics.
- **Gemini Chatbot**: Google Generative AI integration answering patient health queries, platform tutorials, and dosage guidelines.

### 📅 3. Smart Appointments Desk
- **Dynamic Slot Matcher**: Patients select a date, and the calendar AJAX fetches only the times the doctor is available.
- **QR Check-in Passes**: Generates a check-in ticket containing a unique QR Code for reception scanning.
- **Billing Checkout**: Simulates online checkout fees with card validation forms.
- **PDF Logs Export**: Patients download diagnostic lists and complete medical summaries as official PDF files.

### 🚨 4. Emergency SOS & Ambulance Tracker
- **GPS Coordinates Capture**: Fetches patient latitude/longitude coordinates via browser geolocation.
- **Closest Driver Dispatch**: Runs the Haversine distance formula to identify and deploy the closest available ambulance.
- **SMS Broadcast Alert**: Sends driver alerts via Twilio containing patient contact and location details.
- **Leaflet Map Tracking**: An active simulation map (Leaflet.js/OpenStreetMap) showing the ambulance vehicle moving in real-time towards the patient and hospital.

---

## 🛠️ Technology Stack

* **Backend Framework**: Python 3.10, Flask, SQLAlchemy, PyJWT
* **Database**: MySQL (local fallback to portable SQLite)
* **AI & Science**: Scikit-learn, Pandas, NumPy, Joblib, Google Gemini GenAI SDK
* **Frontend Web Stack**: HTML5, CSS3 (Custom Glassmorphism), Bootstrap 5, AJAX, Chart.js, Leaflet.js
* **Integrations**: Twilio SMS API, OpenWeather API, Gmail SMTP Server
* **Deployment**: Docker, Gunicorn, Nginx, Render, Railway

---

## 📁 Repository Directory Structure

The project follows a modular Model-View-Controller (MVC) layout:

```
MediCore_AI/
├── app/                        # Main Application Package
│   ├── __init__.py             # Flask Factory & Database Bindings
│   ├── config.py               # Settings & API Credentials Loader
│   ├── database.py             # SQLAlchemy Shared Instance
│   │
│   ├── models/                 # SQLAlchemy Data Schema Models
│   │   ├── user.py             # Credentials, Roles, OTP Verification
│   │   ├── patient.py          # BMI, Allergies, History Profiles
│   │   ├── doctor.py           # Qualifications, Slot json, Hospital Bind
│   │   ├── hospital.py         # Address, GPS coords, Ratings
│   │   ├── appointment.py      # Bookings, QR image links, Ratings
│   │   ├── ambulance.py        # Driver status & Emergency dispatches
│   │   ├── medicine.py         # Reminders and time lists
│   │   ├── diagnosis.py        # Symptom diagnostics logs
│   │   └── notification.py     # System alerts log
│   │
│   ├── routes/                 # Flask View Blueprints (Controllers)
│   │   ├── auth.py             # Signup, Signin, OTP, Password resets
│   │   ├── dashboard.py        # Chart.js statistics & role routers
│   │   ├── patient.py          # CRUD lists and PDF exporters
│   │   ├── doctor.py           # Availability slot services
│   │   ├── appointment.py      # Booking desk and QR checking
│   │   ├── ambulance.py        # SOS dispatches and simulated tracking
│   │   ├── medicine.py         # Reminder logs and toggles
│   │   ├── ai.py               # ML diagnosis triggers & Gemini Chat
│   │   └── hospital.py         # Weather warnings and geocoding list
│   │
│   ├── static/                 # Static Assets
│   │   ├── css/style.css       # Custom Glassmorphic styles
│   │   └── js/                 # Javascript files (Main, Chatbot, Maps)
│   │
│   ├── templates/              # Jinja2 Layout HTML Templates
│   │   ├── base.html           # Grid layout with global Chatbot bubble
│   │   ├── auth/               # Access credentials pages
│   │   ├── dashboard/          # Specialized role consoles
│   │   └── patient/ doctor/ appointment/ ambulance/ medicine/ ai/ hospitals/
│   │
│   ├── utils/                  # Core Utilities & Services
│   │   ├── auth_helpers.py     # JWT encode/decode, Role decorators
│   │   ├── gemini_client.py    # Gemini API wrapper with heuristics fallback
│   │   ├── notification_service.py # Twilio SMS, SMTP Email, WhatsApp dispatches
│   │   └── pdf_generator.py    # Medical report PDFs generation (ReportLab)
│   │
│   └── ai_models/              # Classifier Training and Inference
│       ├── train_models.py     # Random forest synthetic training script
│       ├── predictor.py        # Disease/Severity prediction helper
│       └── disease_model.joblib # Serialized model binary
│
├── run.py                      # Application entrypoint script
├── requirements.txt            # Python environments package versioning
├── er_diagram.md               # Entity Relationship Diagram (Mermaid)
├── flowchart.md                # System Flowchart workflow (Mermaid)
├── dfd.md                      # Data Flow Diagram (Mermaid)
├── use_case_diagram.md         # Use Case mappings diagram (Mermaid)
├── sequence_diagram.md         # Chronological Sequence logs (Mermaid)
├── api_docs.md                 # REST API Specifications documentation
├── deployment_guide.md         # Docker, Railway & Render deployment configs
└── test_app.py                 # Seeds default records and runs endpoint checks
```

---

## 🚀 Setup & Execution Guide

Refer to [deployment_guide.md](file:///d:/Medico_AI/deployment_guide.md) for full instructions on launching the local server, compiling the Docker environment, or deploying the codebase to Railway/Render.

### Quick Local Execution:
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Train and save AI diagnostic model
python app/ai_models/train_models.py

# 3. Create database tables, seed mock records, and run test checks
python test_app.py

# 4. Start local Flask web service
python run.py
```
*Browse to `http://localhost:5000` to interact with the platform. Use `admin@medicore.com` / `admin123` to log in as Super Admin.*

---

## 📋 UML Specifications

Check the following documents to view full architectural details:
* **ER Diagram**: [er_diagram.md](file:///d:/Medico_AI/er_diagram.md)
* **Flowchart**: [flowchart.md](file:///d:/Medico_AI/flowchart.md)
* **Data Flow Diagrams (DFD)**: [dfd.md](file:///d:/Medico_AI/dfd.md)
* **Use Case Diagram**: [use_case_diagram.md](file:///d:/Medico_AI/use_case_diagram.md)
* **Sequence Diagram**: [sequence_diagram.md](file:///d:/Medico_AI/sequence_diagram.md)
* **API Documentation**: [api_docs.md](file:///d:/Medico_AI/api_docs.md)
