"""Send alerts by email (SMTP) and SMS (Twilio) when those are configured."""
import logging
import smtplib
from email.message import EmailMessage

import requests

from app.config import settings

log = logging.getLogger(__name__)


def send_email(to: str, subject: str, body: str) -> bool:
    if not (settings.smtp_host and settings.alert_from_email):
        return False
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = settings.alert_from_email, to, subject
    msg.set_content(body)
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=20) as smtp:
        smtp.starttls()
        if settings.smtp_user:
            smtp.login(settings.smtp_user, settings.smtp_password)
        smtp.send_message(msg)
    return True


def send_sms(to: str, body: str) -> bool:
    sid = settings.twilio_account_sid
    if not (sid and settings.twilio_auth_token and settings.twilio_from_number):
        return False
    resp = requests.post(
        f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json",
        auth=(sid, settings.twilio_auth_token),
        data={"From": settings.twilio_from_number, "To": to, "Body": body},
        timeout=20,
    )
    resp.raise_for_status()
    return True


def deliver(email: str, phone: str | None, subject: str, body: str) -> str:
    """Returns a short record of what actually happened."""
    results = []
    for channel, to, send in (("email", email, lambda: send_email(email, subject, body)),
                              ("sms", phone, lambda: send_sms(phone, body))):
        if not to:
            continue
        try:
            if send():
                results.append(f"{channel} sent")
        except Exception:
            log.exception("%s delivery failed", channel)
            results.append(f"{channel} failed")
    return ", ".join(results) or "recorded only (no email/SMS configured)"
