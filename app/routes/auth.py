import datetime
import random
from flask import Blueprint, request, render_template, redirect, url_for, flash, session, make_response, jsonify
from app.database import db
from app.models.user import User
from app.models.patient import Patient
from app.models.doctor import Doctor
from app.models.ambulance import Ambulance
from app.utils.auth_helpers import generate_token, decode_token
from app.utils.notification_service import NotificationService

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard.index"))
        
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            if not user.is_verified:
                session["verify_email"] = user.email
                flash("Please verify your account using the OTP sent to your email.", "warning")
                return redirect(url_for("auth.verify_otp"))
                
            # Valid login: Generate JWT and establish session
            token = generate_token(user.id, user.role, user.email)
            
            session["user_id"] = user.id
            session["role"] = user.role
            session["name"] = user.name
            
            flash(f"Welcome back, {user.name}!", "success")
            
            response = make_response(redirect(url_for("dashboard.index")))
            # Store JWT in HttpOnly cookie for secure transport
            response.set_cookie("auth_token", token, httponly=True, max_age=86400)
            return response
        else:
            flash("Invalid email or password. Please try again.", "danger")
            
    return render_template("auth/login.html")

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("dashboard.index"))
        
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        phone = request.form.get("phone")
        password = request.form.get("password")
        role = request.form.get("role")  # Patient, Doctor, Ambulance Driver
        
        # Check if email already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash("Email address is already registered. Please login.", "danger")
            return redirect(url_for("auth.register"))
            
        # Create User
        new_user = User(
            name=name,
            email=email,
            phone=phone,
            role=role,
            is_verified=False
        )
        new_user.set_password(password)
        
        # Generate OTP
        otp_code = str(random.randint(100000, 999999))
        new_user.otp = otp_code
        new_user.otp_expiry = datetime.datetime.utcnow() + datetime.timedelta(minutes=10)
        
        db.session.add(new_user)
        db.session.commit()
        
        # Create role-specific profiles
        if role == "Patient":
            blood_group = request.form.get("blood_group", "N/A")
            new_patient = Patient(user_id=new_user.id, blood_group=blood_group)
            db.session.add(new_patient)
        elif role == "Doctor":
            spec = request.form.get("specialization", "General Physician")
            qual = request.form.get("qualifications", "MBBS")
            exp = int(request.form.get("experience", 1))
            fee = float(request.form.get("consultation_fee", 500.0))
            new_doctor = Doctor(
                user_id=new_user.id,
                specialization=spec,
                qualifications=qual,
                experience_years=exp,
                consultation_fee=fee
            )
            # Seed default availability schedule
            new_doctor.set_availability({
                "Monday": ["09:00-13:00", "14:00-18:00"],
                "Tuesday": ["09:00-13:00", "14:00-18:00"],
                "Wednesday": ["09:00-13:00", "14:00-18:00"],
                "Thursday": ["09:00-13:00", "14:00-18:00"],
                "Friday": ["09:00-13:00", "14:00-18:00"]
            })
            db.session.add(new_doctor)
        elif role == "Ambulance Driver":
            veh_num = request.form.get("vehicle_number", "MH-12-XX-0000")
            new_ambulance = Ambulance(
                user_id=new_user.id,
                vehicle_number=veh_num,
                status="Available"
            )
            db.session.add(new_ambulance)
            
        db.session.commit()
        
        # Send OTP
        NotificationService.send_otp(email, otp_code)
        
        session["verify_email"] = email
        flash("Registration successful. An OTP has been sent to your email.", "info")
        return redirect(url_for("auth.verify_otp"))
        
    return render_template("auth/register.html")

@auth_bp.route("/verify-otp", methods=["GET", "POST"])
def verify_otp():
    email = session.get("verify_email")
    if not email:
        return redirect(url_for("auth.register"))
        
    if request.method == "POST":
        otp_entered = request.form.get("otp")
        user = User.query.filter_by(email=email).first()
        
        if user:
            if user.otp == otp_entered and user.otp_expiry > datetime.datetime.utcnow():
                user.is_verified = True
                user.otp = None
                user.otp_expiry = None
                db.session.commit()
                
                session.pop("verify_email", None)
                flash("Your email has been verified! You can now log in.", "success")
                return redirect(url_for("auth.login"))
            else:
                flash("Invalid or expired OTP. Please try again.", "danger")
        else:
            flash("User not found.", "danger")
            
    return render_template("auth/otp.html", email=email)

@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form.get("email")
        user = User.query.filter_by(email=email).first()
        
        if user:
            # Generate dummy reset link or OTP code for password resets
            otp_code = str(random.randint(100000, 999999))
            user.otp = otp_code
            user.otp_expiry = datetime.datetime.utcnow() + datetime.timedelta(minutes=10)
            db.session.commit()
            
            subject = "MediCore AI - Password Reset Request"
            body = f"We received a request to reset your password. Use the following code to verify your identity: {otp_code}."
            NotificationService.send_email(email, subject, body)
            
            session["reset_email"] = email
            flash("Password reset OTP has been sent to your registered email.", "info")
            return redirect(url_for("auth.reset_password"))
        else:
            flash("No account matches that email address.", "danger")
            
    return render_template("auth/forgot_password.html")

@auth_bp.route("/reset-password", methods=["GET", "POST"])
def reset_password():
    email = session.get("reset_email")
    if not email:
        return redirect(url_for("auth.forgot_password"))
        
    if request.method == "POST":
        otp_entered = request.form.get("otp")
        new_password = request.form.get("password")
        
        user = User.query.filter_by(email=email).first()
        if user:
            if user.otp == otp_entered and user.otp_expiry > datetime.datetime.utcnow():
                user.set_password(new_password)
                user.otp = None
                user.otp_expiry = None
                db.session.commit()
                
                session.pop("reset_email", None)
                flash("Your password has been reset successfully. Please log in.", "success")
                return redirect(url_for("auth.login"))
            else:
                flash("Invalid or expired OTP. Try again.", "danger")
        else:
            flash("User not found.", "danger")
            
    return render_template("auth/reset_password.html")

@auth_bp.route("/logout")
def logout():
    session.clear()
    response = make_response(redirect(url_for("auth.login")))
    # Expire auth token cookie
    response.set_cookie("auth_token", "", expires=0)
    flash("You have been logged out successfully.", "info")
    return response
