import os
os.environ["PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION"] = "python"
from flask import Flask, redirect, url_for, session
from app.config import Config
from app.database import db

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)

    # Import and register models to ensure SQLAlchemy detects them
    from app.models.user import User
    from app.models.patient import Patient
    from app.models.doctor import Doctor
    from app.models.hospital import Hospital
    from app.models.appointment import Appointment
    from app.models.ambulance import Ambulance, AmbulanceRequest
    from app.models.medicine import MedicineReminder
    from app.models.diagnosis import DiagnosisLog
    from app.models.notification import Notification

    # Import and register Blueprints
    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.patient import patient_bp
    from app.routes.doctor import doctor_bp
    from app.routes.appointment import appointment_bp
    from app.routes.ambulance import ambulance_bp
    from app.routes.medicine import medicine_bp
    from app.routes.ai import ai_bp
    from app.routes.hospital import hospital_bp

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(dashboard_bp, url_prefix="/dashboard")
    app.register_blueprint(patient_bp, url_prefix="/patients")
    app.register_blueprint(doctor_bp, url_prefix="/doctors")
    app.register_blueprint(appointment_bp, url_prefix="/appointments")
    app.register_blueprint(ambulance_bp, url_prefix="/ambulance")
    app.register_blueprint(medicine_bp, url_prefix="/medicine")
    app.register_blueprint(ai_bp, url_prefix="/ai")
    app.register_blueprint(hospital_bp, url_prefix="/hospitals")

    # Global context processor to make user and helpers available in all templates
    @app.context_processor
    def inject_globals():
        user = None
        if "user_id" in session:
            user = User.query.get(session["user_id"])
        
        from datetime import datetime
        def datetime_today_str():
            return datetime.now().strftime("%Y-%m-%d")
            
        return dict(current_user=user, datetime_today_str=datetime_today_str)


    # Root route - redirect to auth login or dashboard depending on status
    @app.route("/")
    def index():
        if "user_id" in session:
            return redirect(url_for("dashboard.index"))
        return redirect(url_for("auth.login"))

    # Register error handlers
    @app.errorhandler(404)
    def page_not_found(e):
        from flask import render_init, render_template
        return render_template("extra/404.html"), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        from flask import render_template
        return render_template("extra/500.html"), 500

    # Create tables automatically (for SQLite/MySQL initializations)
    with app.app_context():
        db.create_all()
        
    return app
