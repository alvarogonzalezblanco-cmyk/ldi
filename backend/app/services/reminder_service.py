from datetime import date
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.db.models import Finding
from app.services.email_service import send_email
from datetime import date


def check_deadlines_and_notify():
    print("⏰ Checking deadlines...")
    db: Session = SessionLocal()
    today = date.today()

    findings = (
        db.query(Finding)
        .filter(Finding.validated == False)
        .filter(Finding.due_date != None)
        .filter(Finding.notified == False)
        .all()
    )

    for f in findings:
        days_left = (f.due_date - today).days
        print(f"➡️ Finding {f.id} | due_date={f.due_date} | days_left={days_left}")    
        if days_left in (0, 1, 7):
            
            send_email(
                subject="LDI – Legal deadline reminder",
                body=f"""
Action: {f.action_type}
Due date: {f.due_date}
Risk: {f.final_risk.upper()}
Days left: {days_left}

LDI – Legal Deadline Intelligence
""",
            )

            f.notified = True
            db.commit()

    db.close()
