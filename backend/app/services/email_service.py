import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
print("SMTP_HOST =", os.getenv("SMTP_HOST"))
print("SMTP_USER =", os.getenv("SMTP_USER"))
print("DEBUG SMTP_HOST =", os.getenv("SMTP_HOST"))
print("DEBUG SMTP_PORT =", os.getenv("SMTP_PORT"))
print("DEBUG SMTP_USER =", os.getenv("SMTP_USER"))
print("DEBUG SMTP_PASSWORD =", os.getenv("SMTP_PASSWORD"))
print("DEBUG SMTP_FROM =", os.getenv("SMTP_FROM"))

def send_email(subject: str, body: str):
    host = os.getenv("SMTP_HOST")
    port = int(os.getenv("SMTP_PORT", "587"))
    user = os.getenv("SMTP_USER")
    password = os.getenv("SMTP_PASSWORD")
    sender = os.getenv("SMTP_FROM")
    

    if not all([host, user, password, sender]):
        print("⚠️ Email not sent: SMTP config missing")
        return

    msg = MIMEMultipart()
    msg["From"] = sender
    msg["To"] = user
    msg["Subject"] = subject

    msg.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP(host, port) as server:
            server.starttls()
            server.login(user, password)
            server.send_message(msg)
            print("📧 Email sent:", subject)
    except Exception as e:
        print("❌ Email error:", e)