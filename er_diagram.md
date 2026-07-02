# Entity Relationship (ER) Diagram - MediCore AI

Below is the Entity Relationship Diagram of the database schema generated for **MediCore AI**. It shows all entities, attributes, primary keys (PK), foreign keys (FK), and cardinality mappings.

```mermaid
erDiagram
    USERS {
        int id PK
        string name
        string email
        string phone
        string password_hash
        string role
        boolean is_verified
        string otp
        datetime otp_expiry
        datetime created_at
    }

    PATIENTS {
        int id PK
        int user_id FK "1-to-1"
        string blood_group
        string allergies
        float bmi
        string chronic_diseases
        text medical_history
    }

    DOCTORS {
        int id PK
        int user_id FK "1-to-1"
        string specialization
        string qualifications
        int experience_years
        float consultation_fee
        text availability_json
        int hospital_id FK "Many-to-1"
    }

    HOSPITALS {
        int id PK
        string name
        string address
        float latitude
        float longitude
        string contact_number
        float rating
    }

    APPOINTMENTS {
        int id PK
        int patient_id FK "Many-to-1"
        int doctor_id FK "Many-to-1"
        date appointment_date
        string time_slot
        string status
        string qr_code_path
        boolean is_paid
        int rating
        text review
        datetime created_at
    }

    AMBULANCES {
        int id PK
        int user_id FK "1-to-1 (Driver)"
        string vehicle_number
        float latitude
        float longitude
        string status
    }

    AMBULANCE_REQUESTS {
        int id PK
        int patient_id FK "Many-to-1"
        int ambulance_id FK "Many-to-1"
        string pickup_address
        float latitude
        float longitude
        int destination_hospital_id FK "Many-to-1"
        string status
        string priority
        int eta_minutes
        datetime created_at
    }

    MEDICINE_REMINDERS {
        int id PK
        int patient_id FK "Many-to-1"
        string medicine_name
        string dosage
        string frequency
        string time_of_day
        date start_date
        date end_date
        datetime last_sent
        boolean status
    }

    DIAGNOSIS_LOGS {
        int id PK
        int patient_id FK "Many-to-1"
        text symptoms
        string predicted_disease
        float confidence_score
        string severity
        string recommended_dept
        text suggested_medicines
        text lifestyle_advice
        datetime created_at
    }

    NOTIFICATIONS {
        int id PK
        int user_id FK "Many-to-1"
        text message
        string type
        boolean is_read
        datetime created_at
    }

    USERS ||--|| PATIENTS : "owns profile"
    USERS ||--|| DOCTORS : "owns profile"
    USERS ||--|| AMBULANCES : "assigned driver"
    USERS ||--o{ NOTIFICATIONS : "receives"
    
    HOSPITALS ||--o{ DOCTORS : "employs"
    HOSPITALS ||--o{ AMBULANCE_REQUESTS : "receives emergency"
    
    PATIENTS ||--o{ APPOINTMENTS : "books"
    PATIENTS ||--o{ AMBULANCE_REQUESTS : "requests SOS"
    PATIENTS ||--o{ MEDICINE_REMINDERS : "schedules alerts"
    PATIENTS ||--o{ DIAGNOSIS_LOGS : "logs AI prediction"
    
    DOCTORS ||--o{ APPOINTMENTS : "attends"
    AMBULANCES ||--o{ AMBULANCE_REQUESTS : "dispatched to"
```
