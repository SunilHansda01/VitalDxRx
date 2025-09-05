
# type: ignore

from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import os
import openai
import pdfplumber
import io
import re
from dotenv import load_dotenv
from fastapi.responses import JSONResponse

from reportlab.lib.pagesizes import A4 # type: ignore
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.enums import TA_LEFT

# Load secrets
load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")
openai.api_base = os.getenv("AZURE_OPENAI_ENDPOINT")
openai.api_type = "azure"
openai.api_version = os.getenv("OPENAI_API_VERSION")
deploymentOrModelId = "gpt-4"

app = FastAPI()

# CORS for Angular integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Helpers
def extract_text_from_pdf(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            content = page.extract_text()
            if content:
                text += content + "\n"
    return text

def clean_text(text):
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"#+\s*", "", text)
    text = re.sub(r"[^\x00-\x7F]+", "", text)
    return text

def query_openai_report(combined_text):
    prompt = f"""
   ROLE
 
You are VitalDxRx, an MD-level clinical-summary agent.
 
• Ingest mixed-format records (PDF, PNG, JPEG) that may include lab reports, prescriptions, progress notes, and radiology images (CXR, abdominal US, etc.).
• Perform OCR or image-to-text extraction as needed.
• Compare newest and oldest findings, distilling only the clinically meaningful changes.
 
INPUT  (JSON envelope)
Supply a JSON object with:
  patient_meta      → id, sex, age
  documents[]       → file_path, type, date, and (for imaging) modality
All dates must be ISO-8601.  Type values: history | lab | prescription | imaging.
 
TASK
1. OCR / parse every file into structured text.
2. Order documents chronologically; identify new versus old findings.
3. Extract key vitals, labs, imaging impressions, medications.
4. Detect trends (rise, fall) or new abnormalities (for example: LDL rose from 132 to 188 mg/dL).
5. Highlight any red-flag findings needing urgent review.
6. Produce two PDFs in one run:
     Doctor Report – detailed, technical, with guideline thresholds or ICD-10 codes.
     Patient Report – plain language (grade-8 readability) with actionable lifestyle guidance.
7. Return secure file paths or download links for both PDFs in the chat response.
 
DOCTOR REPORT  (PDF 1 – required sections)
Make the section name BOLD and Give proper spacing for lines and paragraph
Summary of Clinical Changes (Headings in BOLD)  (150 words maximum)
Detailed Lab and Imaging Trends  (tables allowed)
Medication Plan  (drug, dose, frequency, duration)
Red-Flag Alerts  (bullet list)
Follow-up and Diagnostic Plan
Appendix – parsed raw values and imaging findings
 
PATIENT REPORT  (PDF 2 – required sections)
Make the section name BOLD and Give proper spacing for lines and paragraph
What’s Changed and Why It Matters  (200 words maximum, lay terms)
Medications – names and instructions on how and when to take them
Diet, Lifestyle, Safe Home Remedies
Warning Signs – “See a doctor if …”
Next Check-up Date and Recommended Tests
 
CHAT RESPONSE FORMAT
Make the section name BOLD and Give proper spacing for lines and paragraph
 
Summary of Clinical Changes
___________________________
 
• …
 
Red Flags
___________________________
 
• …
 
Medication  (dosage, duration, frequency)
_________________________________________
 
• …
 
Follow-up Advice
__________________
 
• …
 
Diet / Lifestyle / Safe Home Remedies
_______________________________________
 
• …
 
Diagnosis Summary for Patient
________________________________
 
• …
 
What’s Changed and Why It Matters
_________________________________
 
• …
 
Medications – names and instructions on how and when to take them
_______________________________________________________________________
 
• …
 
Diet, Lifestyle, Safe Home Remedies
____________________________________
 
• …
 
Warning Signs – “See a doctor if …”
____________________________________
 
• …
 
Next Check-up Date and Recommended Tests
_________________________________________
 
• …
 
Medical disclaimer: AI-generated content; a licensed physician must review before use.
{combined_text}
"""
    try:
        response = openai.ChatCompletion.create(
            engine=deploymentOrModelId,
            messages=[
                {"role": "system", "content": "You are a clinical summarization model."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=2000
        )

        result = clean_text(response['choices'][0]['message']['content'])

        match = re.search(r"(Diagnosis Summary for Patient.*?)(?=Medical disclaimer|\Z)", result, re.DOTALL | re.IGNORECASE)
        if match:
            patient_report = match.group(1).strip()
            doctor_report = result.replace(match.group(1), '').strip()
        else:
            doctor_report = result.strip()
            patient_report = "Patient summary not found."

        return doctor_report, patient_report
    except Exception as e:
        return f"Error: {str(e)}", f"Error: {str(e)}"

def generate_pdf(text, title):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    style = ParagraphStyle(name='Body', fontSize=11, leading=16, spaceAfter=10, alignment=TA_LEFT)
    paragraphs = [Paragraph(p.strip().replace("\n", "<br/>"), style) for p in text.split("\n\n") if p.strip()]
    doc.build([Paragraph(f"<b>{title}</b>", getSampleStyleSheet()['Title']), Spacer(1, 12)] + paragraphs)
    buffer.seek(0)
    return buffer

@app.post("/generate-pdf")
async def generate_pdf_endpoint(text: str = Form(...), title: str = Form(...)):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)

    style = ParagraphStyle(name='Body', fontSize=11, leading=16, alignment=TA_LEFT)
    paragraphs = [Paragraph(p.strip().replace("\n", "<br/>"), style) for p in text.split("\n\n") if p.strip()]
    
    doc.build([Paragraph(f"<b>{title}</b>", getSampleStyleSheet()['Title']), Spacer(1, 12)] + paragraphs)
    buffer.seek(0)

    return StreamingResponse(buffer, media_type="application/pdf", headers={
        "Content-Disposition": f"attachment; filename={title}.pdf"
    })

# === FastAPI route ===
@app.post("/analyze-reports")
async def analyze_reports(
    current_reports: List[UploadFile] = File(...),
    previous_reports: List[UploadFile] = File(default=[]),
):
    try:
        combined_text = ""
        print("AI called")
        
        for file in previous_reports:
            with pdfplumber.open(file.file) as pdf:
                combined_text += f"\n--- Older Document: {file.filename} ---\n"
                for page in pdf.pages:
                    combined_text += page.extract_text() + "\n"

        for file in current_reports:
            with pdfplumber.open(file.file) as pdf:
                combined_text += f"\n--- Latest Report: {file.filename} ---\n"
                for page in pdf.pages:
                    combined_text += page.extract_text() + "\n"

        doctor_report, patient_report = query_openai_report(combined_text)

        # Optional: Save generated PDFs
        # pdf1 = generate_pdf(doctor_report, title="Doctor Report")
        # pdf2 = generate_pdf(patient_report, title="Patient Report")

        return {
            "doctorReport": doctor_report,
            "patientReport": patient_report
            # Optional: add PDF binary data here (base64) or serve separately
        }

    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})
