import os
import google.generativeai as genai
from app.config import Config

class GeminiClient:
    _configured = False
    
    @classmethod
    def configure(cls):
        if cls._configured:
            return True
            
        api_key = Config.GEMINI_API_KEY
        if api_key:
            try:
                genai.configure(api_key=api_key)
                cls._configured = True
                return True
            except Exception as e:
                print(f"Failed to configure Gemini Generative AI: {str(e)}")
                return False
        return False

    @classmethod
    def ask_bot(cls, user_message, chat_history=None):
        """
        Ask Google Gemini API or fall back to an intelligent medical heuristic engine
        if the API Key is not configured.
        """
        if cls.configure():
            try:
                # System prompt instructions
                system_instruction = (
                    "You are MediCore AI Assistant, a specialized medical AI advisor.\n"
                    "Rules:\n"
                    "1. Answer health and lifestyle questions professionally.\n"
                    "2. Recommend consulting a real doctor for severe symptoms.\n"
                    "3. Provide platform details (e.g. 'You can book appointments in the Appointments panel').\n"
                    "4. Do not prescribe custom prescription-only drugs; advise checking with our specialists.\n"
                    "5. Keep responses concise and clear."
                )
                
                # Combine system prompt with user input
                model = genai.GenerativeModel("gemini-1.5-flash", system_instruction=system_instruction)
                response = model.generate_content(user_message)
                return response.text
            except Exception as e:
                print(f"Gemini API invocation failed: {str(e)}")
                return cls.get_fallback_response(user_message)
        else:
            return cls.get_fallback_response(user_message)

    @classmethod
    def get_fallback_response(cls, message):
        """
        Heuristic Medical Q&A Fallback Response Generator
        """
        msg = message.lower()
        
        # Heuristics checking
        if any(word in msg for word in ["hello", "hi", "hey", "greetings"]):
            return (
                "Hello! I am the MediCore AI Assistant. How can I help you today? "
                "You can ask me about health symptoms, platform features (like booking appointments, emergency SOS, or medicine reminders), or general wellness advice."
            )
            
        if any(word in msg for word in ["fever", "temperature", "cold", "flu", "cough", "headache"]):
            return (
                "Based on the symptoms mentioned, it could be a common viral infection (like Cold or Flu) or fever. "
                "I recommend resting, drinking plenty of fluids, and monitoring your temperature. "
                "For a more complete diagnostic model, please use our **AI Symptom Checker** in the dashboard. "
                "If you experience breathing difficulty, high fever, or chest pain, seek immediate attention."
            )
            
        if any(word in msg for word in ["appointment", "book", "doctor", "consult"]):
            return (
                "You can book a consultation easily on MediCore AI! "
                "1. Go to the **Book Appointment** tab in the sidebar.\n"
                "2. Choose your preferred doctor, select an available date and time slot.\n"
                "3. Pay the consultation fee online (simulated) and receive confirmation with a QR Code for scanning at the reception."
            )
            
        if any(word in msg for word in ["ambulance", "emergency", "accident", "sos", "driver"]):
            return (
                "⚠️ **Emergency Assistance:** If you need immediate transport, click the glowing red **Emergency SOS** button in the sidebar or top navbar. "
                "This will auto-detect your coordinates, dispatch the nearest ambulance driver, notify the emergency hospital, and send SMS alerts to contacts."
            )
            
        if any(word in msg for word in ["reminder", "medicine", "pill", "prescription"]):
            return (
                "To manage your medications: \n"
                "1. Go to **Medicine Reminder** from the sidebar.\n"
                "2. Click 'Add Reminder', enter the medicine name, dosage details, daily times (e.g. 08:00, 20:00), and schedule duration.\n"
                "3. The system will send automatic Email and SMS reminders based on your settings."
            )
            
        if any(word in msg for word in ["diet", "exercise", "weight", "lifestyle", "bmi"]):
            return (
                "Maintaining a healthy lifestyle involves a balanced diet (high fiber, lean proteins, vegetables) and at least 150 minutes of moderate exercise per week. "
                "You can log your height and weight in your Patient Profile to calculate your **BMI** automatically and keep track of health goals!"
            )
            
        if any(word in msg for word in ["thank", "thanks"]):
            return "You're very welcome! Let me know if you need any other medical or platform assistance. Take care!"
            
        return (
            "I'm here to assist with health inquiries and platform operations. "
            "For symptom checks, use the **Symptom Checker** tool. For urgent issues, please call an ambulance. "
            "(Note: This response is generated by the local MediCore HEURISTICS engine because no Gemini API key is configured)."
        )
