import os
import joblib
import numpy as np

# Detailed metadata for predicted diseases
DISEASE_METADATA = {
    "Common Cold": {
        "dept": "General Medicine",
        "severity": "Low",
        "medicines": "Paracetamol, Antihistamines, Cough Syrup",
        "advice": "Stay warm, drink hot fluids, rest well, and monitor body temperature."
    },
    "Influenza (Flu)": {
        "dept": "General Medicine",
        "severity": "Medium",
        "medicines": "Oseltamivir, Ibuprofen, Saline Nasal Drops",
        "advice": "Rest completely, hydrate, avoid public places, and consult a doctor if fever exceeds 102F."
    },
    "COVID-19": {
        "dept": "Pulmonology",
        "severity": "High",
        "medicines": "Paracetamol, Vitamin C, Zinc Supplements, Cough suppressants",
        "advice": "Self-isolate for 5 days, monitor blood oxygen levels (SpO2), and seek emergency care if chest pressure or shortness of breath persists."
    },
    "Gastroenteritis": {
        "dept": "Gastroenterology",
        "severity": "Medium",
        "medicines": "ORS (Oral Rehydration Salts), Zinc supplements, Probiotics",
        "advice": "Drink ORS, consume soft bland foods (rice, bananas), and avoid dairy or spicy meals."
    },
    "Migraine": {
        "dept": "Neurology",
        "severity": "Medium",
        "medicines": "Naproxen, Sumatriptan, Anti-nausea medications",
        "advice": "Rest in a dark, quiet room, apply a cold compress to the head, and avoid screens and food triggers (caffeine, cheese)."
    },
    "Bronchitis": {
        "dept": "Pulmonology",
        "severity": "Medium",
        "medicines": "Bronchodilators, Expectorants, Anti-inflammatory medications",
        "advice": "Avoid dust and smoke, use a warm-mist humidifier, and practice deep breathing."
    },
    "Pneumonia": {
        "dept": "Pulmonology",
        "severity": "High",
        "medicines": "Antibiotics (Amoxicillin/Levofloxacin), Cough suppressants, Fever reducers",
        "advice": "Requires immediate medical consultation. Complete the full antibiotic course, rest, and monitor blood oxygen levels."
    },
    "Allergy": {
        "dept": "Allergy & Immunology",
        "severity": "Low",
        "medicines": "Cetirizine, Loratadine, Fluticasone Nasal Spray",
        "advice": "Identify and avoid allergens (dust, pollen, pet dander). Use an air purifier and wash bedding in warm water."
    },
    "Food Poisoning": {
        "dept": "Gastroenterology",
        "severity": "Medium",
        "medicines": "ORS, Activated Charcoal (if advised), Antispasmodics",
        "advice": "Sip clear fluids, avoid solid foods for a few hours, and reintroduce simple foods slowly."
    },
    "Typhoid": {
        "dept": "Infectious Diseases",
        "severity": "High",
        "medicines": "Antibiotics (Ciprofloxacin/Azithromycin), Acetaminophen",
        "advice": "Drink only boiled or bottled water, maintain strict hand hygiene, and eat thoroughly cooked, warm food."
    },
    "Malaria": {
        "dept": "Infectious Diseases",
        "severity": "High",
        "medicines": "Artemisinin-based combination therapy (ACT), Chloroquine",
        "advice": "Requires a blood smear test immediately. Sleep under insect nets, use repellent, and stay hydrated."
    },
    "Dengue": {
        "dept": "General Medicine",
        "severity": "High",
        "medicines": "Paracetamol (DO NOT take Ibuprofen/Aspirin as they increase bleeding risks)",
        "advice": "Absolute bed rest, monitor platelet count daily, and hydrate aggressively with ORS and coconut water."
    }
}

class MedicalPredictor:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MedicalPredictor, cls).__new__(cls)
            cls._instance.model = None
            cls._instance.features = []
            cls._instance.load_model()
        return cls._instance
        
    def load_model(self):
        output_dir = os.path.dirname(os.path.abspath(__file__))
        model_path = os.path.join(output_dir, "disease_model.joblib")
        
        if os.path.exists(model_path):
            try:
                payload = joblib.load(model_path)
                self.model = payload["model"]
                self.features = payload["features"]
                print("AI Symptom Prediction Model loaded successfully.")
            except Exception as e:
                print(f"Error loading AI Symptom Model: {str(e)}")
        else:
            print("AI Symptom Model file not found. Please run train_models.py to generate it.")
            
    def predict(self, symptoms_list):
        """
        Input: list of checked symptoms.
        Output: Dict containing predicted disease, confidence, severity, department, medicines, advice.
        """
        # If model is not loaded, try loading it
        if self.model is None:
            self.load_model()
            
        # Fallback in case loading still fails or file doesn't exist
        if self.model is None:
            return self.get_hardcoded_prediction(symptoms_list)
            
        # Build binary feature vector
        vector = [1 if feature in symptoms_list else 0 for feature in self.features]
        vector = np.array(vector).reshape(1, -1)
        
        # Predict probabilities
        probabilities = self.model.predict_proba(vector)[0]
        classes = self.model.classes_
        
        max_idx = np.argmax(probabilities)
        predicted_disease = classes[max_idx]
        confidence_score = float(probabilities[max_idx])
        
        meta = DISEASE_METADATA.get(predicted_disease, {
            "dept": "General Medicine",
            "severity": "Low",
            "medicines": "General Supportive Care",
            "advice": "Please consult a healthcare professional."
        })
        
        # Override severity to High if critical symptoms are present
        severity = meta["severity"]
        critical_symptoms = ["shortness_of_breath", "chest_pain"]
        if any(cs in symptoms_list for cs in critical_symptoms):
            severity = "High"
            
        return {
            "disease": predicted_disease,
            "confidence": confidence_score,
            "severity": severity,
            "department": meta["dept"],
            "medicines": meta["medicines"],
            "advice": meta["advice"]
        }
        
    def get_hardcoded_prediction(self, symptoms_list):
        """
        Fallback heuristic predictor when scikit-learn model files are missing
        """
        s_set = set(symptoms_list)
        
        # Check critical first
        if "chest_pain" in s_set or "shortness_of_breath" in s_set:
            disease = "COVID-19" if "cough" in s_set else "Pneumonia"
        elif "nausea" in s_set or "vomiting" in s_set or "diarrhea" in s_set:
            disease = "Gastroenteritis" if "stomach_pain" in s_set else "Food Poisoning"
        elif "joint_pain" in s_set:
            disease = "Dengue"
        elif "headache" in s_set and "dizziness" in s_set:
            disease = "Migraine"
        elif "runny_nose" in s_set and "sore_throat" in s_set:
            disease = "Common Cold"
        elif "fever" in s_set and "body_ache" in s_set:
            disease = "Influenza (Flu)"
        else:
            disease = "Common Cold" # Default fallback
            
        meta = DISEASE_METADATA.get(disease)
        severity = meta["severity"]
        if "chest_pain" in s_set or "shortness_of_breath" in s_set:
            severity = "High"
            
        return {
            "disease": disease,
            "confidence": 0.75, # Static confidence for fallback
            "severity": severity,
            "department": meta["dept"],
            "medicines": meta["medicines"],
            "advice": meta["advice"]
        }
