from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
from datetime import date, timedelta
import tempfile
import os
from dotenv import load_dotenv
load_dotenv()
from fastapi.responses import FileResponse
from apscheduler.schedulers.background import BackgroundScheduler
from fastapi.responses import FileResponse

from app.database import engine, SessionLocal
from app.db import models
from app.db.models import Document as DBDocument, Finding as DBFinding
from app.services.llm_extractor import extract_deadlines
from app.services.pdf_extractor import extract_text_from_pdf
from app.services.reminder_service import check_deadlines_and_notify
from app.schemas.timeline import TimelineItem  # 👈 schema limpio B4

from fastapi import UploadFile, File, HTTPException
from fastapi.responses import FileResponse
import os, tempfile

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


# ------------------------
# App & DB init
# ------------------------

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------------------
# Scheduler (B3)
# ------------------------

scheduler = BackgroundScheduler()
scheduler.add_job(check_deadlines_and_notify, "interval", minutes=1)
scheduler.start()

# ------------------------
# Schemas
# ------------------------

class DocumentInput(BaseModel):
    text: str

# ------------------------
# Health
# ------------------------

@app.get("/")
def health():
    return {"status": "LDI backend running"}

# ------------------------
# Documents
# ------------------------

@app.get("/documents")
def list_documents():
    db = SessionLocal()
    docs = db.query(DBDocument).all()
    db.close()
    return [{"id": d.id, "source": d.source} for d in docs]

# ------------------------
# Analyze text
# ------------------------

@app.post("/analyze")
def analyze_document(doc: DocumentInput):
    db = SessionLocal()

    document = DBDocument(source="text")
    db.add(document)
    db.commit()
    db.refresh(document)

    results = extract_deadlines(doc.text)

    for item in results:
        if item["deadline_type"] == "relative":
            due_date = date.today() + timedelta(days=int(item["deadline_value"]))
        else:
            due_date = None

        finding = DBFinding(
            document_id=document.id,
            action=item["action"],
            deadline_type=item["deadline_type"],
            deadline_value=str(item["deadline_value"]),
            due_date=due_date,
            llm_risk=item.get("llm_risk"),
            rule_risk=item.get("rule_risk"),
            final_risk=item.get("final_risk"),
            requires_human_validation=item["requires_human_validation"],
            raw_data=item
        )
        db.add(finding)

    db.commit()
    db.close()

    return {
        "document_id": document.id,
        "analysis": results
    }

# ------------------------
# Analyze PDF
# ------------------------

from fastapi import UploadFile, File
from datetime import date, timedelta
import os

@app.post("/analyze-pdf")
def analyze_pdf(file: UploadFile = File(...)):
    db = SessionLocal()

    try:
        if file.content_type != "application/pdf":
            return {"error": "Only PDF files are supported"}

        # 📁 Guardar PDF
        UPLOAD_DIR = "uploads"
        os.makedirs(UPLOAD_DIR, exist_ok=True)

        file_path = os.path.join(UPLOAD_DIR, file.filename)

        with open(file_path, "wb") as f:
            f.write(file.file.read())

        # 📄 Extraer texto
        text = extract_text_from_pdf(file_path)
        results = extract_deadlines(text)

        # 📄 Crear documento
        document = DBDocument(
            source="pdf",
            filename=file.filename
        )
        db.add(document)
        db.commit()
        db.refresh(document)

        # 🔎 Crear findings
        for item in results:
            action = (
                item.get("action")
                or item.get("action_type")
                or item.get("description")
                or "Unnamed action"
            )

            deadline_type = item.get("deadline_type")
            deadline_value = item.get("deadline_value")

            due_date = None

            if deadline_type == "relative":
                try:
                    days = int(deadline_value)
                    due_date = date.today() + timedelta(days=days)
                except (TypeError, ValueError):
                    # 🛡️ Texto tipo "1 month after…" → no calculamos fecha
                    due_date = None

            finding = DBFinding(
                document_id=document.id,
                action_type=action,
                deadline_type=deadline_type,
                deadline_value=str(deadline_value),
                due_date=due_date,
                llm_risk=item.get("llm_risk"),
                rule_risk=item.get("rule_risk"),
                final_risk=item.get("final_risk"),
                requires_human_validation=item.get(
                    "requires_human_validation", True
                ),
                raw_data=item
            )

            db.add(finding)

        db.commit()

        return {
            "document_id": document.id,
            "filename": file.filename,
            "findings_count": len(results)
        }

    except Exception as e:
        # 🔥 Si algo falla, NO rompe CORS
        return {"error": str(e)}

    finally:
        db.close()

@app.get("/documents/{document_id}/file")
def get_document_file(document_id: int):
    db = SessionLocal()

    document = db.get(DBDocument, document_id)
    if not document or not document.filename:
        db.close()
        return {"error": "Document not found"}

    file_path = os.path.join("uploads", document.filename)

    db.close()

    if not os.path.exists(file_path):
        return {"error": "File does not exist on server"}

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        filename=document.filename
    )



@app.get("/documents/{document_id}/file")
def get_document_file(document_id: int):
    db = SessionLocal()
    doc = db.get(DBDocument, document_id)
    db.close()

    if not doc or not doc.file_path or not os.path.exists(doc.file_path):
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(
        doc.file_path,
        media_type="application/pdf",
        filename=doc.filename
    )

# ------------------------
# Findings
# ------------------------

@app.get("/findings")
def list_findings():
    db = SessionLocal()
    findings = db.query(DBFinding).all()
    db.close()

    return [
        {
            "id": f.id,
            "action": f.action_type,
            "deadline_type": f.deadline_type,
            "deadline_value": f.deadline_value,
            "llm_risk": f.llm_risk,
            "rule_risk": f.rule_risk,
            "final_risk": f.final_risk,
            "validated": f.validated,
            "requires_human_validation": f.requires_human_validation
        }
        for f in findings
    ]

@app.post("/findings/{finding_id}/validate")
def validate_finding(finding_id: int):
    db = SessionLocal()
    finding = db.get(DBFinding, finding_id)

    if not finding:
        db.close()
        return {"error": "Finding not found"}

    finding.validated = True
    db.commit()
    db.close()

    return {"status": "validated"}

# ------------------------
# Timeline (B4 FINAL)
# ------------------------



@app.get("/timeline", response_model=list[TimelineItem])
def timeline():
    db = SessionLocal()

    findings = (
        db.query(DBFinding)
        .filter(DBFinding.due_date != None)
        .order_by(DBFinding.due_date.asc())
        .all()
    )

    result = [
        TimelineItem(
            id=f.id,
            document_id=f.document_id,
            action=f.action_type,
            due_date=f.due_date,
            risk=f.final_risk or f.llm_risk or "low",
            validated=f.validated,
            notified=f.notified,
        )
        for f in findings
    ]

    db.close()
    return result
@app.get("/documents/{document_id}")
def get_document_detail(document_id: int):
    db = SessionLocal()

    document = db.query(DBDocument).get(document_id)
    if not document:
        db.close()
        return {"error": "Document not found"}

    findings = (
        db.query(DBFinding)
        .filter(DBFinding.document_id == document_id)
        .order_by(DBFinding.due_date.asc())
        .all()
    )

    result = {
        "id": document.id,
        "document_id": document.id,
        "source": document.source,
        "filename": document.filename,
        "created_at": document.created_at,
        "findings": [
            {
                "id": f.id,
                "document_id": f.document_id,
                "action": f.action_type,
                "due_date": f.due_date.isoformat() if f.due_date else None,
                "final_risk": f.final_risk,
                "validated": f.validated,
                "notified": getattr(f, "notified", False),
                "padf_page": f.pdf_page or 1
            }
            for f in findings
        ]
    }

    db.close()
    return result
@app.get("/documents/{document_id}/file")
def get_document_file(document_id: int):
    db = SessionLocal()

    document = db.get(DBDocument, document_id)
    if not document or not document.filename:
        db.close()
        return {"error": "File not found"}

    file_path = f"uploads/{document.filename}"  # AJUSTA si usas otra ruta
    db.close()

    return FileResponse(
        file_path,
        media_type="application/pdf",
        filename=document.filename
    )