# Use Case Diagram - MediCore AI

Use Case Diagram detailing the permissions and operational boundaries of the Patient, Doctor, Ambulance Driver, and Super Admin roles.

```mermaid
leftToRightDirection
graph TD
    %% Actors
    Patient((Patient))
    Doctor((Doctor))
    Driver((Ambulance Driver))
    Admin((Super Admin))
    
    %% Use Cases Boundary
    subgraph MediCore AI Platform Boundary
        UC1(Register & Verify OTP)
        UC2(Authenticate Login)
        UC3(Select Symptoms & Run AI Checker)
        UC4(Ask Medical Chatbot Gemini)
        UC5(Book Specialist & Checkout Pay)
        UC6(Download QR Check-in Pass)
        UC7(Trigger Critical SOS Dispatch)
        UC8(Add/Pause Pill Reminders)
        UC9(Configure Days & Slots Schedule)
        UC10(Attend Appointments & Complete Consult)
        UC11(Update Ambulance Availability)
        UC12(Track Dispatch Emergency Map)
        UC13(CRUD Doctors Patients Hospitals)
        UC14(Monitor Revenue & Facilities Analytics)
    end
    
    %% Relationships
    Patient --> UC1
    Patient --> UC2
    Patient --> UC3
    Patient --> UC4
    Patient --> UC5
    Patient --> UC6
    Patient --> UC7
    Patient --> UC8
    
    Doctor --> UC2
    Doctor --> UC9
    Doctor --> UC10
    
    Driver --> UC2
    Driver --> UC11
    Driver --> UC12
    
    Admin --> UC2
    Admin --> UC13
    Admin --> UC14
    Admin --> UC7
```
