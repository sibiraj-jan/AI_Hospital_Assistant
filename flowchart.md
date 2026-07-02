# System Flowchart - MediCore AI

Below is the workflow map of **MediCore AI**. It illustrates the paths of user authentication, AI diagnostics, appointment schedules, and emergency dispatch.

```mermaid
flowchart TD
    Start([User Visits Portal]) --> AuthGate{Is Authenticated?}
    
    AuthGate -- No --> Login[Sign In / Register]
    Login --> VerifyOTP{Email verified?}
    VerifyOTP -- No --> OTPPage[Verify OTP Code]
    OTPPage --> VerifyOTP
    VerifyOTP -- Yes --> MainDash[Dashboard Router]
    
    AuthGate -- Yes --> MainDash
    
    MainDash --> RoleSelect{User Role?}
    
    %% Patient Path
    RoleSelect -- Patient --> PatDash[Patient Dashboard]
    PatDash --> CheckSymptoms[AI Symptom Checker]
    CheckSymptoms --> SelectSymptoms[Tick Checkbox Symptoms]
    SelectSymptoms --> AIService[Run ML random forest prediction]
    AIService --> ShowDiagnosis[Render Disease, Severity & PDF Report]
    
    PatDash --> BookConsult[Book Specialist Consultation]
    BookConsult --> FetchSchedule[AJAX Fetch Doctor Available Slots]
    FetchSchedule --> SubmitBooking[Create Unpaid Booking]
    SubmitBooking --> Checkout[Billing Portal]
    Checkout --> CardPay[Simulate Online Payment]
    CardPay --> GenerateQR[Generate QR Code Pass & Email Notification]
    
    PatDash --> TriggerSOS[Click SOS Emergency Button]
    TriggerSOS --> GPSFetch[Fetch GPS Coordinates via Browser]
    GPSFetch --> DispatchEngine[Query Closest Available Ambulance Driver]
    DispatchEngine --> AlertDriver[SMS/WhatsApp Driver & Hospital Alerts]
    AlertDriver --> TrackMap[Open Leaflet Tracking Simulator]
    TrackMap --> CompleteTrip[Driver completes run & sets Available]
    
    %% Doctor Path
    RoleSelect -- Doctor --> DocDash[Doctor Dashboard]
    DocDash --> ViewBookings[Check Patient Schedule Calendar]
    ViewBookings --> ScanCheckin[Check-in Desk QR scan]
    ScanCheckin --> ConsultPatient[Complete Consultation & Log Medical Records]
    
    %% Admin Path
    RoleSelect -- Super Admin --> AdminDash[Central Administration Panel]
    AdminDash --> FacilityConfig[Manage Patients, Doctors, Hospitals, and Drivers]
    AdminDash --> AnalyticsPanel[Check Chart.js Medical & Revenue Trends]
```
