"""
Email Service for VendorIQ Platform
Supports:
1. Real Gmail SMTP (via smtp.gmail.com:587) when GMAIL_SMTP_USER & GMAIL_SMTP_PASSWORD are provided.
2. In-memory / background dispatched emails log for tracking and frontend preview.
3. Event-driven notifications (PO approval, vendor status, invoice alerts) and Password Reset links.
"""
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime
from typing import List, Dict, Any, Optional
import logging

from app.core.config import get_settings

logger = logging.getLogger("email_service")
settings = get_settings()

# Store recent dispatched emails for audit, tracking, and UI preview
DISPATCHED_EMAILS: List[Dict[str, Any]] = []

def record_dispatched_email(
    to_email: str,
    subject: str,
    body_text: str,
    body_html: str,
    email_type: str,
    meta: Optional[Dict[str, Any]] = None,
    sent_via_smtp: bool = False
) -> Dict[str, Any]:
    entry = {
        "id": f"mail-{len(DISPATCHED_EMAILS) + 1}",
        "to_email": to_email,
        "from_email": f"{settings.GMAIL_FROM_NAME} <{settings.GMAIL_FROM_EMAIL}>",
        "subject": subject,
        "body_text": body_text,
        "body_html": body_html,
        "email_type": email_type,
        "timestamp": datetime.utcnow().isoformat(),
        "sent_via_smtp": sent_via_smtp,
        "meta": meta or {}
    }
    DISPATCHED_EMAILS.insert(0, entry)
    # Retain the last 100 emails in memory
    if len(DISPATCHED_EMAILS) > 100:
        DISPATCHED_EMAILS.pop()
    return entry


def send_email_via_smtp(to_email: str, subject: str, body_text: str, body_html: str) -> bool:
    """Sends email via Gmail SMTP if configured."""
    if not settings.GMAIL_SMTP_USER or not settings.GMAIL_SMTP_PASSWORD:
        return False
    
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = f"{settings.GMAIL_FROM_NAME} <{settings.GMAIL_FROM_EMAIL}>"
        msg["To"] = to_email

        part1 = MIMEText(body_text, "plain")
        part2 = MIMEText(body_html, "html")
        msg.attach(part1)
        msg.attach(part2)

        with smtplib.SMTP(settings.GMAIL_SMTP_HOST, settings.GMAIL_SMTP_PORT, timeout=10) as server:
            server.starttls()
            server.login(settings.GMAIL_SMTP_USER, settings.GMAIL_SMTP_PASSWORD)
            server.sendmail(settings.GMAIL_SMTP_USER, to_email, msg.as_string())
        logger.info(f"Successfully sent email to {to_email} via Gmail SMTP")
        return True
    except Exception as e:
        logger.error(f"Failed to send email via SMTP to {to_email}: {e}")
        return False


def send_password_reset_email(to_email: str, reset_token: str, user_name: str = "User") -> Dict[str, Any]:
    reset_url = f"http://127.0.0.1:5173/?reset_token={reset_token}&email={to_email}"
    subject = "VendorIQ: Reset Your Password"
    body_text = f"""Hello {user_name},

You requested to reset your password for your VendorIQ account.
Click the link below or copy it to your browser to set a new password:

{reset_url}

Your reset token: {reset_token}
This link will expire in 1 hour. If you did not make this request, please ignore this email.

Best regards,
The VendorIQ Team
"""
    body_html = f"""
    <div style="font-family: 'Inter', Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 24px; background: #ffffff; border: 1px solid #E4E7EC; border-radius: 12px;">
        <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 20px;">
            <div style="background: #1565C0; color: #fff; width: 32px; height: 32px; border-radius: 8px; display: inline-flex; align-items: center; justify-content: center; font-weight: bold; font-size: 16px;">V</div>
            <span style="font-size: 20px; font-weight: 800; color: #111827; margin-left: 8px;">VendorIQ</span>
        </div>
        <h2 style="color: #111827; font-size: 18px; margin-bottom: 8px;">Reset Your Password</h2>
        <p style="color: #4B5563; font-size: 14px; line-height: 1.5;">Hello <strong>{user_name}</strong>,</p>
        <p style="color: #4B5563; font-size: 14px; line-height: 1.5;">We received a request to reset your password for your registered VendorIQ account. Click the button below to choose a new password:</p>
        <div style="margin: 24px 0; text-align: center;">
            <a href="{reset_url}" style="background-color: #1565C0; color: #ffffff; padding: 12px 24px; border-radius: 6px; font-weight: 600; text-decoration: none; display: inline-block;">Reset Password</a>
        </div>
        <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 6px; padding: 12px; margin-top: 20px;">
            <div style="font-size: 12px; color: #64748B; font-weight: 600; margin-bottom: 4px;">Reset Token:</div>
            <code style="font-size: 13px; color: #0F172A; word-break: break-all;">{reset_token}</code>
        </div>
        <p style="color: #94A3B8; font-size: 12px; margin-top: 24px; border-top: 1px solid #E2E8F0; padding-top: 16px;">This token expires in 1 hour. If you did not request a password reset, you can safely disregard this email.</p>
    </div>
    """
    sent = send_email_via_smtp(to_email, subject, body_text, body_html)
    return record_dispatched_email(
        to_email=to_email,
        subject=subject,
        body_text=body_text,
        body_html=body_html,
        email_type="PASSWORD_RESET",
        meta={"reset_token": reset_token, "reset_url": reset_url},
        sent_via_smtp=sent
    )


def send_event_notification_email(
    to_email: str,
    event_title: str,
    event_description: str,
    related_module: str,
    related_id: str
) -> Dict[str, Any]:
    subject = f"VendorIQ Alert: {event_title}"
    body_text = f"""VendorIQ Alert: {event_title}
Module: {related_module}
Reference ID: {related_id}

{event_description}

Please log in to your VendorIQ dashboard for details.
"""
    body_html = f"""
    <div style="font-family: 'Inter', Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 24px; background: #ffffff; border: 1px solid #E4E7EC; border-radius: 12px;">
        <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 16px;">
            <span style="font-size: 18px; font-weight: 800; color: #1565C0;">VendorIQ System Alert</span>
        </div>
        <h3 style="color: #111827; margin-top: 0;">{event_title}</h3>
        <p style="color: #4B5563; font-size: 14px; line-height: 1.6;">{event_description}</p>
        <div style="background: #F1F5F9; border-radius: 6px; padding: 10px 14px; margin: 16px 0; font-size: 12px; color: #334155;">
            <strong>Module:</strong> {related_module} &nbsp;|&nbsp; <strong>Reference ID:</strong> {related_id}
        </div>
        <p style="color: #94A3B8; font-size: 11px; margin-top: 20px;">This is an automated notification from VendorIQ Enterprise Procurement Platform.</p>
    </div>
    """
    sent = send_email_via_smtp(to_email, subject, body_text, body_html)
    return record_dispatched_email(
        to_email=to_email,
        subject=subject,
        body_text=body_text,
        body_html=body_html,
        email_type="EVENT_NOTIFICATION",
        meta={"related_module": related_module, "related_id": related_id},
        sent_via_smtp=sent
    )


def get_dispatched_emails() -> List[Dict[str, Any]]:
    return DISPATCHED_EMAILS
