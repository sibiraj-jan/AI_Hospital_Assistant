import os
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

class PDFGenerator:
    @staticmethod
    def generate_medical_report(patient, diagnoses_list, appointments_list):
        """
        Generate a comprehensive medical history report for a patient.
        Returns a bytes buffer.
        """
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
        
        styles = getSampleStyleSheet()
        
        # Custom styles for premium look
        title_style = ParagraphStyle(
            name="TitleStyle",
            parent=styles["Heading1"],
            fontSize=24,
            leading=28,
            textColor=colors.HexColor("#0D9488"), # Teal
            spaceAfter=15
        )
        
        section_style = ParagraphStyle(
            name="SectionStyle",
            parent=styles["Heading2"],
            fontSize=16,
            leading=20,
            textColor=colors.HexColor("#1E3A8A"), # Blue
            spaceBefore=15,
            spaceAfter=8
        )
        
        body_style = ParagraphStyle(
            name="BodyStyle",
            parent=styles["Normal"],
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#374151") # Gray
        )
        
        header_style = ParagraphStyle(
            name="HeaderStyle",
            parent=styles["Normal"],
            fontSize=10,
            leading=12,
            textColor=colors.white,
            fontName="Helvetica-Bold"
        )
        
        story = []
        
        # Header / Brand Section
        story.append(Paragraph("MEDICORE AI - MEDICAL HISTORY REPORT", title_style))
        story.append(Paragraph("Generated on: " + datetime_now_str(), body_style))
        story.append(Spacer(1, 15))
        
        # Patient Details Table
        patient_data = [
            [Paragraph("<b>Patient Name:</b>", body_style), Paragraph(patient.user.name, body_style),
             Paragraph("<b>Email:</b>", body_style), Paragraph(patient.user.email, body_style)],
            [Paragraph("<b>Phone:</b>", body_style), Paragraph(patient.user.phone, body_style),
             Paragraph("<b>Blood Group:</b>", body_style), Paragraph(patient.blood_group or "N/A", body_style)],
            [Paragraph("<b>BMI:</b>", body_style), Paragraph(str(patient.bmi) if patient.bmi else "N/A", body_style),
             Paragraph("<b>Chronic Diseases:</b>", body_style), Paragraph(patient.chronic_diseases or "None", body_style)],
            [Paragraph("<b>Allergies:</b>", body_style), Paragraph(patient.allergies or "None", body_style),
             Paragraph("<b>Status:</b>", body_style), Paragraph("Verified Profile", body_style)]
        ]
        
        t = Table(patient_data, colWidths=[100, 160, 100, 160])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F3F4F6")),
            ('PADDING', (0,0), (-1,-1), 8),
            ('BOTTOMPADDING', (0,0), (-1,-1), 8),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E5E7EB")),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ]))
        story.append(t)
        story.append(Spacer(1, 20))
        
        # Diagnoses History
        story.append(Paragraph("AI Symptom Diagnostic Log", section_style))
        if not diagnoses_list:
            story.append(Paragraph("No diagnostic scans performed yet.", body_style))
        else:
            diag_table_data = [[
                Paragraph("Date", header_style),
                Paragraph("Symptoms", header_style),
                Paragraph("Predicted Disease", header_style),
                Paragraph("Confidence", header_style),
                Paragraph("Severity", header_style)
            ]]
            
            for diag in diagnoses_list:
                conf = f"{diag.confidence_score * 100:.1f}%"
                sev_color = "#EF4444" if diag.severity == "High" else ("#F59E0B" if diag.severity == "Medium" else "#10B981")
                sev_html = f"<font color='{sev_color}'><b>{diag.severity}</b></font>"
                
                diag_table_data.append([
                    Paragraph(diag.created_at.strftime("%Y-%m-%d"), body_style),
                    Paragraph(diag.symptoms, body_style),
                    Paragraph(diag.predicted_disease, body_style),
                    Paragraph(conf, body_style),
                    Paragraph(sev_html, body_style)
                ])
                
            dt = Table(diag_table_data, colWidths=[70, 150, 130, 80, 90])
            dt.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#0D9488")),
                ('PADDING', (0,0), (-1,-1), 6),
                ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
                ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ]))
            story.append(dt)
            
        story.append(Spacer(1, 20))
        
        # Appointments Section
        story.append(Paragraph("Appointment History", section_style))
        if not appointments_list:
            story.append(Paragraph("No appointments recorded.", body_style))
        else:
            appt_table_data = [[
                Paragraph("Date & Time", header_style),
                Paragraph("Specialist", header_style),
                Paragraph("Department", header_style),
                Paragraph("Status", header_style),
                Paragraph("Payment Status", header_style)
            ]]
            
            for appt in appointments_list:
                status_color = "#10B981" if appt.status == "Completed" else ("#3B82F6" if appt.status == "Confirmed" else "#EF4444")
                status_html = f"<font color='{status_color}'><b>{appt.status}</b></font>"
                pay_html = "Paid" if appt.is_paid else "Unpaid"
                
                appt_table_data.append([
                    Paragraph(f"{appt.appointment_date.strftime('%Y-%m-%d')} <br/>{appt.time_slot}", body_style),
                    Paragraph(appt.doctor.user.name, body_style),
                    Paragraph(appt.doctor.specialization, body_style),
                    Paragraph(status_html, body_style),
                    Paragraph(pay_html, body_style)
                ])
                
            at = Table(appt_table_data, colWidths=[100, 140, 120, 80, 80])
            at.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1E3A8A")),
                ('PADDING', (0,0), (-1,-1), 6),
                ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
                ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ]))
            story.append(at)
            
        story.append(Spacer(1, 30))
        story.append(Paragraph("<i>Disclaimer: The diagnostic assessments logged are powered by MediCore AI algorithms. For changes in medication or severe clinical patterns, refer to human medical practitioners immediately.</i>", body_style))
        
        doc.build(story)
        buffer.seek(0)
        return buffer

    @staticmethod
    def generate_appointment_ticket(appointment):
        """
        Generate a ticket PDF for a confirmed appointment including appointment details and QR code.
        """
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=50, leftMargin=50, topMargin=50, bottomMargin=50)
        
        styles = getSampleStyleSheet()
        
        title_style = ParagraphStyle(
            name="TicketTitle",
            parent=styles["Heading1"],
            fontSize=20,
            textColor=colors.HexColor("#1E3A8A"),
            alignment=1, # Center
            spaceAfter=15
        )
        
        body_style = ParagraphStyle(
            name="TicketBody",
            parent=styles["Normal"],
            fontSize=11,
            leading=16,
            textColor=colors.HexColor("#1F2937")
        )
        
        story = []
        story.append(Paragraph("MEDICORE AI - APPOINTMENT PASS", title_style))
        story.append(Spacer(1, 15))
        
        # Detail fields
        details = [
            [Paragraph("<b>Appointment ID:</b>", body_style), Paragraph(str(appointment.id), body_style)],
            [Paragraph("<b>Patient Name:</b>", body_style), Paragraph(appointment.patient.user.name, body_style)],
            [Paragraph("<b>Consulting Doctor:</b>", body_style), Paragraph(appointment.doctor.user.name, body_style)],
            [Paragraph("<b>Department:</b>", body_style), Paragraph(appointment.doctor.specialization, body_style)],
            [Paragraph("<b>Date & Time Slot:</b>", body_style), Paragraph(f"{appointment.appointment_date} | {appointment.time_slot}", body_style)],
            [Paragraph("<b>Status:</b>", body_style), Paragraph(appointment.status, body_style)],
            [Paragraph("<b>Payment:</b>", body_style), Paragraph("Completed (Online)" if appointment.is_paid else "Pending", body_style)]
        ]
        
        t = Table(details, colWidths=[150, 250])
        t.setStyle(TableStyle([
            ('LINEBELOW', (0,0), (-1,-1), 0.5, colors.HexColor("#E5E7EB")),
            ('PADDING', (0,0), (-1,-1), 6),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ]))
        story.append(t)
        story.append(Spacer(1, 25))
        
        # Attach QR Code if exists
        if appointment.qr_code_path and os.path.exists(appointment.qr_code_path):
            try:
                img = Image(appointment.qr_code_path, width=150, height=150)
                img.hAlign = 'CENTER'
                story.append(img)
                story.append(Spacer(1, 10))
                story.append(Paragraph("Show this QR Code at the hospital reception for automated check-in.", ParagraphStyle(name="Sub", parent=body_style, alignment=1, fontSize=9, textColor=colors.HexColor("#6B7280"))))
            except Exception as e:
                print(f"Failed to include QR code in PDF: {str(e)}")
                
        doc.build(story)
        buffer.seek(0)
        return buffer

def datetime_now_str():
    from datetime import datetime
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
