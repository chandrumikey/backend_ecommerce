import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
import os

load_dotenv()

SMTP_SERVER = os.getenv("SMTP_SERVER","smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT","587"))
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")


def send_email(to_email: str, subject: str, body: str):
    """Send email using SMTP"""
    try:
        msg = MIMEMultipart()
        msg["From"] = EMAIL_USER
        msg["To"] = to_email
        msg["Subject"] = subject

        msg.attach(MIMEText(body, "html"))

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(EMAIL_USER, EMAIL_PASS)
            server.send_message(msg)
            print("✅ Email sent successfully to", to_email)

    except Exception as e:
        print("❌ Error sending email:", e)

def send_registration_email(to_email: str, username: str):
    """Send a welcome email when user registers."""
    if not EMAIL_USER or not EMAIL_PASS:
        print("⚠️ Email credentials not loaded. Check .env file.")
        return False

    subject = "🎉 Welcome to Our Platform!"
    body = f"""
    Hi {username},

    Welcome aboard! Your registration was successful.  
    We’re thrilled to have you join us.

    You can now log in and start exploring your dashboard.

    Best regards,  
    The Team 🚀
    """

    try:
        msg = MIMEMultipart()
        msg["From"] = EMAIL_USER
        msg["To"] = to_email
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(EMAIL_USER, EMAIL_PASS)
            server.send_message(msg)

        print(f"✅ Welcome email sent to {to_email}")
        return True
    except Exception as e:
        print("❌ Email send failed:", e)
        return False