# Sequence Diagrams - MediCore AI

Sequence diagrams detailing chronological interactions between actors, the web client, the Flask backend, DB models, and API interfaces.

## 1. Appointment Booking & QR Check-in Flow

This diagram traces the process of a patient booking a slot, completing checkout billing, and verification at the hospital desk.

```mermaid
sequenceDiagram
    autonumber
    actor Patient
    participant Client as Web Browser
    participant App as Flask Backend
    participant DB as SQL Database
    actor Desk as Clinic Receptionist

    Patient->>Client: Open booking portal
    Client->>App: GET /appointments/book
    App-->>Client: Renders book form
    Client->>App: Select Doctor ID & Date
    App->>DB: Query Doctor's schedule availability slots
    DB-->>App: Return schedule days & slots
    App-->>Client: AJAX populates available slots dropdown
    Patient->>Client: Select Slot & Submit booking
    Client->>App: POST /appointments/book
    App->>DB: Save Appointment (status='Pending', is_paid=False)
    App->>App: Generate unique QR code pass image
    DB-->>App: Save QR pass path
    App-->>Client: Redirect to /checkout/id
    Patient->>Client: Input card details & Pay
    Client->>App: POST /checkout/id (Simulate)
    App->>DB: Update Appointment (status='Confirmed', is_paid=True)
    App->>App: Dispatch confirmation email/SMS
    App-->>Client: Redirect to appointments ledger
    
    %% Reception desk check-in
    Patient->>Desk: Show QR Code Pass on phone
    Desk->>Client: Scan QR Code (or click desk check-in link)
    Client->>App: GET /appointments/verify/id
    App->>DB: Query Appointment details
    DB-->>App: Return details
    App-->>Client: Show pass verification dashboard
    Desk->>Client: Click 'Confirm Check-in'
    Client->>App: POST /appointments/verify/id (action='checkin')
    App->>DB: Update Appointment status to 'Checked-In'
    App-->>Client: Success notification
```

---

## 2. Emergency SOS & Ambulance Tracking Flow

This diagram outlines the automatic coordination of coordinates capturing, ambulance assigning, SMS warnings dispatching, and Leaflet tracking motions.

```mermaid
sequenceDiagram
    autonumber
    actor Patient
    participant Client as Web Browser
    participant App as Flask Backend
    participant DB as SQL Database
    participant Twilio as Twilio SMS API
    actor Driver as Ambulance Driver

    Patient->>Client: Click 'Request Emergency SOS'
    Client->>Client: Capture GPS coordinates via navigator.geolocation
    Client->>App: POST /ambulance/sos (latitude, longitude, address)
    App->>DB: Query available ambulances (status='Available')
    DB-->>App: List available drivers
    App->>App: Run Haversine formula to find closest driver & nearest hospital
    App->>DB: Create AmbulanceRequest (priority='Critical', status='Dispatched')
    App->>DB: Update Ambulance status to 'On_Duty'
    App->>Twilio: POST send SMS to driver with patient coordinates link
    Twilio-->>Driver: Receive SOS SMS alert on phone
    App-->>Client: Redirect to /ambulance/track/id
    Client->>App: Poll track API GET /ambulance/api/track/id (Every 3s)
    App->>DB: Query driver & patient GPS coordinates
    DB-->>App: Return coordinates
    App->>App: Increment driver coords 15% closer to patient (Simulate motion)
    App->>DB: Update driver coordinates in database
    App-->>Client: Return updated coordinates JSON
    Client->>Client: Move Leaflet map markers smoothly & recalculate ETA
```
