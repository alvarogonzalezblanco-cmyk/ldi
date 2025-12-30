from datetime import date, timedelta
from app.database import SessionLocal
from app.db.models import Document, Finding

db = SessionLocal()

# 1. Documento de ejemplo
doc = Document(
    filename="appeal_decision.pdf",
    source="pdf"
)

db.add(doc)
db.commit()
db.refresh(doc)

# 2. Findings de ejemplo
findings = [
    Finding(
        document_id=doc.id,
        action_type="File an appeal",
        deadline_type="relative",
        deadline_value="5 days",
        due_date=date.today(),
        llm_risk="high",
        rule_risk="high",
        final_risk="high",
        requires_human_validation=True,
        validated=False,
        notified=False,
        raw_data={"example": "today"}
    ),
    Finding(
        document_id=doc.id,
        action_type="Submit additional evidence",
        deadline_type="relative",
        deadline_value="7 days",
        due_date=date.today() + timedelta(days=1),
        llm_risk="medium",
        rule_risk="medium",
        final_risk="medium",
        requires_human_validation=True,
        validated=False,
        notified=False,
        raw_data={"example": "tomorrow"}
    ),
    Finding(
        document_id=doc.id,
        action_type="Pay court fees",
        deadline_type="absolute",
        deadline_value="2025-12-25",
        due_date=date.today() + timedelta(days=7),
        llm_risk="low",
        rule_risk="low",
        final_risk="low",
        requires_human_validation=False,
        validated=False,
        notified=False,
        raw_data={"example": "next week"}
    ),
]

db.add_all(findings)
db.commit()
db.close()

print("✅ Database seeded with example data")
