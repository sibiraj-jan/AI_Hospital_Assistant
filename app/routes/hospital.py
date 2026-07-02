import requests
from flask import Blueprint, request, render_template, redirect, url_for, flash, jsonify
from app.config import Config
from app.models.hospital import Hospital
from app.utils.auth_helpers import login_required

hospital_bp = Blueprint("hospital", __name__)

@hospital_bp.route("/")
@login_required
def index():
    return render_template("hospitals/nearby.html")

@hospital_bp.route("/api/list")
@login_required
def list_hospitals():
    """
    Returns JSON list of hospitals for Leaflet maps markers mapping
    """
    hospitals = Hospital.query.all()
    return jsonify([h.to_dict() for h in hospitals])

@hospital_bp.route("/api/weather-advisory")
@login_required
def weather_advisory():
    """
    OpenWeather API Integration to fetch local alerts and display health warnings.
    """
    lat = request.args.get("lat", 12.9716, type=float)
    lon = request.args.get("lon", 77.5946, type=float)
    
    api_key = Config.OPENWEATHER_API_KEY
    
    if not api_key:
        # Fallback simulation
        return jsonify({
            "weather": "Sunny / Hot",
            "temp": 34.5,
            "advisory": "⚠️ Heat Warning: High temperature detected. Keep hydrated, carry electrolyte fluids, and limit outdoor exposure during peak afternoon hours."
        })
        
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&units=metric"
        res = requests.get(url, timeout=5)
        
        if res.status_code == 200:
            data = res.json()
            temp = data["main"]["temp"]
            weather_desc = data["weather"][0]["description"].title()
            
            # Formulate medical advisory based on weather parameters
            advisory = "Environment is stable. Keep a regular check on hydration."
            if temp > 38:
                advisory = "⚠️ Extreme Heat Warning: Risk of heat stroke! Stay indoors, drink lots of fluids, and check on elderly patients."
            elif temp < 10:
                advisory = "⚠️ Cold Advisory: Increased risk of respiratory infections. Wear layered clothing and stay warm."
            elif "rain" in weather_desc.lower() or "storm" in weather_desc.lower():
                advisory = "⚠️ Storm Advisory: Stay indoors to avoid allergen surges (asthma/pollen alerts) and travel hazards. Emergency SOS ambulances are on standby."
                
            return jsonify({
                "weather": weather_desc,
                "temp": temp,
                "advisory": advisory
            })
        else:
            return jsonify({"error": "Failed to fetch weather data"}), 400
    except Exception as e:
        print(f"Weather API error: {str(e)}")
        return jsonify({"error": "Failed to fetch weather data"}), 500
