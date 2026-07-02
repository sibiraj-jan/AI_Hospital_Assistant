from flask import Blueprint, request, render_template, redirect, url_for, flash, jsonify, session
from app.database import db
from app.models.user import User
from app.models.patient import Patient
from app.models.diagnosis import DiagnosisLog
from app.ai_models.predictor import MedicalPredictor
from app.utils.gemini_client import GeminiClient
from app.utils.auth_helpers import login_required, get_current_user_from_request

ai_bp = Blueprint("ai", __name__)
predictor = MedicalPredictor()

@ai_bp.route("/symptom-checker")
@login_required
def symptom_checker():
    # Render symptom checker HTML
    return render_template("ai/symptom_checker.html")

@ai_bp.route("/api/predict", methods=["POST"])
@login_required
def predict_symptoms():
    user = get_current_user_from_request()
    data = request.get_json() or {}
    symptoms = data.get("symptoms", [])
    
    if not symptoms:
        return jsonify({"error": "No symptoms provided"}), 400
        
    # Get ML prediction
    result = predictor.predict(symptoms)
    
    # Save log to database if logged-in user is a patient
    if user and user.role == "Patient" and user.patient_profile:
        patient_id = user.patient_profile.id
        
        # Format symptoms to comma-separated string
        symptoms_str = ", ".join(symptoms).replace("_", " ").title()
        
        log = DiagnosisLog(
            patient_id=patient_id,
            symptoms=symptoms_str,
            predicted_disease=result["disease"],
            confidence_score=result["confidence"],
            severity=result["severity"],
            recommended_dept=result["department"],
            suggested_medicines=result["medicines"],
            lifestyle_advice=result["advice"]
        )
        db.session.add(log)
        db.session.commit()
        
        # Save dynamic result ID to return for PDF export reference
        result["log_id"] = log.id
        
    return jsonify(result)

@ai_bp.route("/chatbot")
@login_required
def chatbot():
    return render_template("ai/chatbot.html")

@ai_bp.route("/api/chat", methods=["POST"])
@login_required
def chat():
    data = request.get_json() or {}
    message = data.get("message", "")
    
    if not message:
        return jsonify({"error": "Message is empty"}), 400
        
    reply = GeminiClient.ask_bot(message)
    return jsonify({"reply": reply})

@ai_bp.route("/api/diagnosis/<int:log_id>/export-pdf")
@login_required
def export_diagnosis_pdf(log_id):
    """
    Generate PDF for a single diagnosis log card
    """
    log = DiagnosisLog.query.get_or_404(log_id)
    user = get_current_user_from_request()
    
    # Restrict access
    if user.role == "Patient" and log.patient_id != user.patient_profile.id:
        return jsonify({"error": "Unauthorized"}), 403
        
    # We can reuse PDF generator to construct a single diagnostic report card
    # To keep it lightweight and fast, we can pass single items to the PDF layout builder
    from io import BytesIO
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib import colors
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=50, leftMargin=50, topMargin=50, bottomMargin=50)
    
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        name="RepTitle", parent=styles["Heading1"], fontSize=20, textColor=colors.HexColor("#0D9488"), spaceAfter=15
    )
    body_style = ParagraphStyle(
        name="RepBody", parent=styles["Normal"], fontSize=10, leading=15, textColor=colors.HexColor("#1F2937")
    )
    
    story = []
    story.append(Paragraph("MEDICORE AI - DIAGNOSTIC REPORT", title_style))
    story.append(Paragraph(f"<b>Patient Name:</b> {log.patient.user.name}", body_style))
    story.append(Paragraph(f"<b>Date:</b> {log.created_at.strftime('%Y-%m-%d %H:%M:%S')}", body_style))
    story.append(Spacer(1, 15))
    
    sev_color = "#EF4444" if log.severity == "High" else ("#F59E0B" if log.severity == "Medium" else "#10B981")
    
    details = [
        [Paragraph("<b>Submitted Symptoms:</b>", body_style), Paragraph(log.symptoms, body_style)],
        [Paragraph("<b>Predicted Disease:</b>", body_style), Paragraph(log.predicted_disease, body_style)],
        [Paragraph("<b>Confidence Score:</b>", body_style), Paragraph(f"{log.confidence_score * 100:.1f}%", body_style)],
        [Paragraph("<b>Risk Level:</b>", body_style), Paragraph(f"<font color='{sev_color}'><b>{log.severity}</b></font>", body_style)],
        [Paragraph("<b>Recommended Clinic:</b>", body_style), Paragraph(log.recommended_dept, body_style)],
        [Paragraph("<b>Suggested Medicines:</b>", body_style), Paragraph(log.suggested_medicines or "Supportive Care", body_style)],
        [Paragraph("<b>Lifestyle Advice:</b>", body_style), Paragraph(log.lifestyle_advice or "N/A", body_style)]
    ]
    
    t = Table(details, colWidths=[150, 300])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F9FAFB")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E5E7EB")),
        ('PADDING', (0,0), (-1,-1), 8),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    
    story.append(t)
    story.append(Spacer(1, 30))
    story.append(Paragraph("<i>Note: This is an AI-generated clinical advisory report. For prescription changes or medical emergencies, consult a physician.</i>", body_style))
    
    doc.build(story)
    buffer.seek(0)
    
    filename = f"AI_Diagnosis_{log.id}.pdf"
    return send_file(
        buffer,
        as_attachment=True,
        download_name=filename,
        mimetype="application/pdf"
    )
