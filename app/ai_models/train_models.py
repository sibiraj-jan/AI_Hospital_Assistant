import os
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib

# Define the symptoms list (Features)
SYMPTOMS = [
    "fever", "cough", "fatigue", "headache", "body_ache", 
    "sore_throat", "runny_nose", "shortness_of_breath", "chest_pain", 
    "nausea", "vomiting", "diarrhea", "stomach_pain", 
    "skin_rash", "joint_pain", "dizziness"
]

# Define diseases and their primary symptoms profile (1 = high likelihood, 0.5 = moderate, 0 = rare)
DISEASE_PROFILES = {
    "Common Cold": {
        "cough": 0.9, "runny_nose": 0.9, "sore_throat": 0.8, "fatigue": 0.4, "headache": 0.3, "fever": 0.2
    },
    "Influenza (Flu)": {
        "fever": 0.9, "cough": 0.8, "fatigue": 0.9, "body_ache": 0.9, "headache": 0.8, "sore_throat": 0.6, "runny_nose": 0.5
    },
    "COVID-19": {
        "fever": 0.9, "cough": 0.9, "shortness_of_breath": 0.8, "fatigue": 0.8, "body_ache": 0.7, "chest_pain": 0.4
    },
    "Gastroenteritis": {
        "nausea": 0.9, "vomiting": 0.9, "diarrhea": 0.9, "stomach_pain": 0.8, "fatigue": 0.5, "fever": 0.3
    },
    "Migraine": {
        "headache": 0.9, "nausea": 0.5, "dizziness": 0.6, "fatigue": 0.4
    },
    "Bronchitis": {
        "cough": 0.9, "shortness_of_breath": 0.6, "fatigue": 0.5, "sore_throat": 0.4, "fever": 0.3
    },
    "Pneumonia": {
        "fever": 0.9, "cough": 0.9, "shortness_of_breath": 0.9, "chest_pain": 0.8, "fatigue": 0.8
    },
    "Allergy": {
        "runny_nose": 0.9, "sore_throat": 0.3, "skin_rash": 0.5, "cough": 0.3
    },
    "Food Poisoning": {
        "nausea": 0.9, "vomiting": 0.9, "diarrhea": 0.8, "stomach_pain": 0.8, "fever": 0.4, "fatigue": 0.5
    },
    "Typhoid": {
        "fever": 0.9, "stomach_pain": 0.7, "fatigue": 0.8, "headache": 0.6, "body_ache": 0.5
    },
    "Malaria": {
        "fever": 0.9, "body_ache": 0.8, "headache": 0.7, "vomiting": 0.5, "fatigue": 0.7
    },
    "Dengue": {
        "fever": 0.9, "joint_pain": 0.9, "body_ache": 0.9, "headache": 0.8, "skin_rash": 0.6, "fatigue": 0.8
    }
}

def generate_synthetic_data(num_samples_per_disease=100):
    data = []
    for disease, profile in DISEASE_PROFILES.items():
        for _ in range(num_samples_per_disease):
            row = {}
            for symptom in SYMPTOMS:
                # Get base probability of symptom for this disease
                base_prob = profile.get(symptom, 0.05) # Default 5% chance if not associated
                # Add random noise (binomial draw with base_prob)
                row[symptom] = np.random.binomial(1, base_prob)
            row["disease"] = disease
            data.append(row)
            
    return pd.DataFrame(data)

def train_and_save():
    print("Generating synthetic medical dataset...")
    df = generate_synthetic_data(120)  # 120 samples * 12 diseases = 1440 samples
    
    X = df[SYMPTOMS]
    y = df["disease"]
    
    print("Training Random Forest Classifier model...")
    # Initialize Random Forest model
    model = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=12)
    model.fit(X, y)
    
    print(f"Model trained successfully. Accuracy on training set: {model.score(X, y):.4f}")
    
    # Save the model and columns metadata
    output_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(output_dir, "disease_model.joblib")
    
    payload = {
        "model": model,
        "features": SYMPTOMS
    }
    
    joblib.dump(payload, model_path)
    print(f"Model saved to {model_path}")

if __name__ == "__main__":
    train_and_save()
