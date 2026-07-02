import datetime
from functools import wraps
from flask import request, jsonify, session, redirect, url_for, flash
import jwt
from app.config import Config
from app.models.user import User

def generate_token(user_id, role, email):
    """
    Generate JWT Token for authenticating API requests
    """
    try:
        payload = {
            "exp": datetime.datetime.utcnow() + datetime.timedelta(days=1),
            "iat": datetime.datetime.utcnow(),
            "sub": user_id,
            "role": role,
            "email": email
        }
        return jwt.encode(payload, Config.JWT_SECRET_KEY, algorithm="HS256")
    except Exception as e:
        return str(e)

def decode_token(token):
    """
    Decode JWT Token
    """
    try:
        payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        return "Signature expired. Please log in again."
    except jwt.InvalidTokenError:
        return "Invalid token. Please log in again."

def get_current_user_from_request():
    """
    Get user details from either Authorization header or session
    """
    # 1. Check session first (for standard Web templates navigation)
    if "user_id" in session:
        return User.query.get(session["user_id"])
        
    # 2. Check JWT in cookie
    token = request.cookies.get("auth_token")
    if token:
        payload = decode_token(token)
        if isinstance(payload, dict) and "sub" in payload:
            return User.query.get(payload["sub"])
            
    # 3. Check JWT in Authorization header (for AJAX / REST API)
    auth_header = request.headers.get("Authorization")
    if auth_header:
        try:
            token = auth_header.split(" ")[1]
            payload = decode_token(token)
            if isinstance(payload, dict) and "sub" in payload:
                return User.query.get(payload["sub"])
        except IndexError:
            pass
            
    return None

def login_required(f):
    """
    Decorator for views requiring authentication.
    Redirects web requests to login page, returns 401 for API requests.
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        user = get_current_user_from_request()
        if not user:
            # Check if requesting an API endpoint
            if request.path.startswith("/api/"):
                return jsonify({"message": "Token is missing or invalid"}), 401
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated

def roles_required(*roles):
    """
    Decorator for checking user roles
    """
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            user = get_current_user_from_request()
            if not user or user.role not in roles:
                if request.path.startswith("/api/"):
                    return jsonify({"message": "Permission denied for this role"}), 403
                flash("You do not have permission to view this page.", "danger")
                return redirect(url_for("dashboard.index"))
            return f(*args, **kwargs)
        return decorated
    return decorator
