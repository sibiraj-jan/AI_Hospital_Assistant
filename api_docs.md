# API Documentation - MediCore AI

Specifications for all REST API endpoints exposed by the **MediCore AI** platform.

---

## 1. Authentication Services

### Login Credentials Verification
* **Endpoint**: `POST /auth/login`
* **Content-Type**: `application/x-www-form-row-urlencoded` or `application/json`
* **Request Params**:
  * `email` (string, required): Registered user email
  * `password` (string, required): Raw password string
* **Response Codes**:
  * `200 OK` (Web redirection + JWT stored in HttpOnly cookie `auth_token`)
  * `401 Unauthorized`: Invalid email or password

### Registration
* **Endpoint**: `POST /auth/register`
* **Content-Type**: `application/x-www-form-row-urlencoded`
* **Request Params**:
  * `name` (string, required): Full Name
  * `email` (string, required): Email address
  * `phone` (string, required): Phone number
  * `password` (string, required): Password
  * `role` (string, required): `Patient`, `Doctor`, or `Ambulance Driver`
  * Role-specific parameters (e.g. `blood_group` for Patient; `specialization`, `experience` for Doctor; `vehicle_number` for Driver)
* **Response Codes**:
  * `302 Found`: Redirects to OTP verification page `/auth/verify-otp`

---

## 2. Dashboard Analytics

### Pull Metrics Summary
* **Endpoint**: `GET /dashboard/api/stats`
* **Authentication**: JWT Cookie or Authorization Header Required
* **Response Codes**:
  * `200 OK`
* **Response Payload (JSON)**:
  ```json
  {
    "disease_analytics": {
      "labels": ["Common Cold", "Influenza", "COVID-19"],
      "values": [24, 15, 6]
    },
    "appointment_stats": {
      "labels": ["Pending", "Confirmed", "Cancelled", "Completed"],
      "values": [3, 10, 1, 14]
    },
    "monthly_patients": {
      "labels": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
      "values": [12, 19, 3, 5, 2, 3, 10, 15, 25, 30, 45, 50]
    },
    "revenue_growth": {
      "labels": ["Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
      "values": [5000, 10000, 15000, 22000, 31000, 45000]
    },
    "ambulance_requests": {
      "labels": ["Requested", "Dispatched", "Arrived", "Completed"],
      "values": [1, 2, 0, 8]
    },
    "ai_severity": {
      "labels": ["Low", "Medium", "High"],
      "values": [25, 12, 8]
    }
  }
  ```

---

## 3. AI Predictive Diagnostics

### Symptom Classification Inference
* **Endpoint**: `POST /ai/api/predict`
* **Authentication**: JWT Required
* **Content-Type**: `application/json`
* **Request Payload (JSON)**:
  ```json
  {
    "symptoms": ["fever", "cough", "shortness_of_breath"]
  }
  ```
* **Response Codes**:
  * `200 OK`
* **Response Payload (JSON)**:
  ```json
  {
    "disease": "COVID-19",
    "confidence": 0.887,
    "severity": "High",
    "department": "Pulmonology",
    "medicines": "Paracetamol, Vitamin C, Zinc Supplements",
    "advice": "Self-isolate for 5 days, monitor SpO2 levels, and seek emergency care if chest pressure persists.",
    "log_id": 4
  }
  ```

### LLM Chat Assistance
* **Endpoint**: `POST /ai/api/chat`
* **Authentication**: JWT Required
* **Content-Type**: `application/json`
* **Request Payload (JSON)**:
  ```json
  {
    "message": "What should I eat if I have food poisoning?"
  }
  ```
* **Response Codes**:
  * `200 OK`
* **Response Payload (JSON)**:
  ```json
  {
    "reply": "If you have food poisoning, focus on staying hydrated. Drink clear fluids, sports drinks, or ORS. Consume soft bland foods like bananas, rice, applesauce, and toast (BRAT diet) when ready. Avoid dairy, caffeine, alcohol, and fatty foods."
  }
  ```

---

## 4. Ambulance & SOS

### Emergency SOS Location Broadcaster
* **Endpoint**: `POST /ambulance/sos`
* **Authentication**: JWT Required
* **Content-Type**: `multipart/form-data`
* **Request Params**:
  * `latitude` (float, required): Patient GPS Latitude
  * `longitude` (float, required): Patient GPS Longitude
  * `address` (string, optional): Captured location address text
* **Response Codes**:
  * `200 OK`
* **Response Payload (JSON)**:
  ```json
  {
    "status": "success",
    "request_id": 14,
    "eta": 7,
    "assigned_vehicle": "KA-01-EE-9999",
    "driver_name": "Ramesh Kumar"
  }
  ```

### Live Tracking Simulator Coordinates
* **Endpoint**: `GET /ambulance/api/track/<request_id>`
* **Authentication**: JWT Required
* **Response Codes**:
  * `200 OK`
* **Response Payload (JSON)**:
  ```json
  {
    "status": "Transporting",
    "eta": 4,
    "ambulance": {
      "lat": 12.9645,
      "lon": 77.6212,
      "vehicle": "KA-01-EE-9999",
      "driver": "Ramesh Kumar",
      "phone": "+91 9988776655"
    },
    "patient": {
      "lat": 12.9606,
      "lon": 77.6416
    },
    "hospital": {
      "name": "Apollo Hospital",
      "lat": 12.9592,
      "lon": 77.6454
    }
  }
  ```
