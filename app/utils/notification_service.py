import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from twilio.rest import Client
from app.config import Config

class NotificationService:
    @staticmethod
    def log_notification(channel, recipient, content):
        """
        Log notifications to console/log file as fallback
        """
        log_dir = os.path.join(os.getcwd(), "logs")
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
            
        log_file = os.path.join(log_dir, "notifications.log")
        log_msg = f"[{channel.upper()}] To: {recipient} | Content: {content}\n"
        
        with open(log_file, "a") as f:
            f.write(log_msg)
            
        print(f"NOTIFICATION FALLBACK: {log_msg.strip()}")

    @classmethod
    def send_email(cls, to_email, subject, body_text, body_html=None):
        """
        Send an email notification via SMTP (Gmail default)
        """
        if not Config.MAIL_USERNAME or not Config.MAIL_PASSWORD:
            cls.log_notification("email", to_email, f"Subject: {subject} | {body_text}")
            return True
            
        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = Config.MAIL_DEFAULT_SENDER
            msg["To"] = to_email
            
            part1 = MIMEText(body_text, "plain")
            msg.attach(part1)
            
            if body_html:
                part2 = MIMEText(body_html, "html")
                msg.attach(part2)
                
            server = smtplib.SMTP(Config.MAIL_SERVER, Config.MAIL_PORT)
            if Config.MAIL_USE_TLS:
                server.starttls()
            server.login(Config.MAIL_USERNAME, Config.MAIL_PASSWORD)
            server.sendmail(Config.MAIL_DEFAULT_SENDER, to_email, msg.as_string())
            server.quit()
            return True
        except Exception as e:
            print(f"Error sending email: {str(e)}")
            cls.log_notification("email_fail_log", to_email, f"Subject: {subject} | {body_text} (Err: {str(e)})")
            return False

    @classmethod
    def send_sms(cls, to_phone, message):
        """
        Send an SMS notification via Twilio API
        """
        if not Config.TWILIO_ACCOUNT_SID or not Config.TWILIO_AUTH_TOKEN or not Config.TWILIO_PHONE_NUMBER:
            cls.log_notification("sms", to_phone, message)
            return True
            
        try:
            client = Client(Config.TWILIO_ACCOUNT_SID, Config.TWILIO_AUTH_TOKEN)
            client.messages.create(
                body=message,
                from_=Config.TWILIO_PHONE_NUMBER,
                to=to_phone
            )
            return True
        except Exception as e:
            print(f"Error sending SMS: {str(e)}")
            cls.log_notification("sms_fail_log", to_phone, f"{message} (Err: {str(e)})")
            return False

    @classmethod
    def send_whatsapp(cls, to_phone, message):
        """
        Send a WhatsApp notification via Twilio (ready architecture)
        """
        # WhatsApp numbers through Twilio must be formatted as 'whatsapp:+1234567890'
        formatted_recipient = to_phone if to_phone.startswith("whatsapp:") else f"whatsapp:{to_phone}"
        
        if not Config.TWILIO_ACCOUNT_SID or not Config.TWILIO_AUTH_TOKEN or not Config.TWILIO_PHONE_NUMBER:
            cls.log_notification("whatsapp", formatted_recipient, message)
            return True
            
        try:
            client = Client(Config.TWILIO_ACCOUNT_SID, Config.TWILIO_AUTH_TOKEN)
            client.messages.create(
                body=message,
                from_=f"whatsapp:{Config.TWILIO_PHONE_NUMBER}",
                to=formatted_recipient
            )
            return True
        except Exception as e:
            print(f"Error sending WhatsApp: {str(e)}")
            cls.log_notification("whatsapp_fail_log", formatted_recipient, f"{message} (Err: {str(e)})")
            return False
            
    @classmethod
    def send_otp(cls, recipient_email, otp):
        """
        Helper for OTP email notification
        """
        subject = "MediCore AI - Login Verification OTP"
        body = f"Your One-Time Password (OTP) for MediCore AI registration/login is: {otp}.\nThis code is valid for 10 minutes."
        return cls.send_email(recipient_email, subject, body)
