import smtplib
from email.message import EmailMessage

from app.config import (
    FRONTEND_URL,
    MAIL_FROM,
    SMTP_HOST,
    SMTP_PASSWORD,
    SMTP_PORT,
    SMTP_USER,
)


def send_email(email, subject, body):
    if not SMTP_USER:
        # Development fallback: no mail server configured, so print the email
        # to the server console where its link can be opened manually.
        print(f"[email] To: {email} | {subject}\n{body}")
        return

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = MAIL_FROM or SMTP_USER
    message["To"] = email
    message.set_content(body)
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as smtp:
        smtp.starttls()
        smtp.login(SMTP_USER, SMTP_PASSWORD)
        smtp.send_message(message)


def send_verification_email(email, token):
    link = f"{FRONTEND_URL}/verify-email?token={token}"
    send_email(
        email,
        "Verify your UniverseScrape account",
        "Click the link below to verify your email address:\n\n"
        f"{link}\n\n"
        "The link expires in 24 hours. "
        "If you did not sign up, you can ignore this email.",
    )


def send_password_reset_email(email, token):
    link = f"{FRONTEND_URL}/reset-password?token={token}"
    send_email(
        email,
        "Reset your UniverseScrape password",
        "Click the link below to choose a new password:\n\n"
        f"{link}\n\n"
        "The link expires in 30 minutes and can be used once. "
        "If you did not ask to reset your password, you can ignore this email.",
    )
