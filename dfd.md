# Data Flow Diagrams (DFD) - MediCore AI

Data Flow Diagrams mapping the inputs, outputs, processes, and data stores of the system.

## Level 0: Context Diagram

The Context Diagram defines the boundary of the **MediCore AI** system and its interactions with external entities.

```mermaid
graph TD
    Patient((Patient)) -- "Registers, Checks Symptoms, Books Appt, SOS Triggers" --> MediCore[("MediCore AI System")]
    Doctor((Doctor)) -- "Sets Schedule, Consults Patient" --> MediCore
    Driver((Ambulance Driver)) -- "Toggles Status, Navigates SOS Locations" --> MediCore
    Admin((Super Admin)) -- "Configures Network Facilities, Monitors Revenue" --> MediCore
    
    MediCore -- "Diagnosis Report, Appointment QR Pass, SMS/Email Alert" --> Patient
    MediCore -- "Assigned Appointments Calendar, Earnings List" --> Doctor
    MediCore -- "SOS Route Coordinates, Emergency Nav" --> Driver
    MediCore -- "Facility Analytics, Global Logs" --> Admin
    
    %% External API Services
    OpenWeather["OpenWeather API"] -- "Local Climate Telemetry" --> MediCore
    Gemini["Google Gemini API"] -- "Natural Language Assist Responses" --> MediCore
    Twilio["Twilio SMS API"] -- "Paramedic SOS Texts" --> MediCore
```

---

## Level 1: Process Diagram

The Level 1 Diagram breaks down the core internal functions of the MediCore AI system and details their links to data stores.

```mermaid
graph TD
    %% Entities
    Patient((Patient))
    Doctor((Doctor))
    Admin((Super Admin))

    %% Processes
    P1["1.0 User Auth & Register"]
    P2["2.0 AI Diagnostics Model"]
    P3["3.0 Booking & QR Generation"]
    P4["4.0 SOS Geolocation Dispatch"]
    P5["5.0 Medicine Reminders Logs"]

    %% Data Stores
    D1[("db: Users & Profiles")]
    D2[("db: Appointments Ledger")]
    D3[("db: AI Diagnosis Logs")]
    D4[("db: Ambulance SOS Requests")]
    D5[("db: Pill Reminders")]

    %% Flows
    Patient -->|Credentials| P1
    P1 <-->|Read/Write User| D1
    
    Patient -->|Checked Symptoms| P2
    P2 -->|Run ML Inference| P2
    P2 -->|Save Diagnosis| D3
    P2 -->|PDF Report Card| Patient
    
    Patient -->|Doctor Date Slot| P3
    P3 <-->|Verify Slot Availability| D2
    P3 -->|Simulate Card Payment| P3
    P3 -->|Save QR Pass| D2
    D2 -->|Consultation List| Doctor
    
    Patient -->|Click SOS Location| P4
    P4 <-->|Compute Closest Vehicle| D4
    P4 -->|SMS Dispatch Route| Driver((Ambulance Driver))
    
    Patient -->|Pill Schedule| P5
    P5 -->|Save Reminders| D5
    P5 -->|Broadcast alerts| Patient
```
