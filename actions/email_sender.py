import smtplib
from email.message import EmailMessage

from core.config import SENDER_EMAIL, SENDER_APP_PASSWORD, SMTP_HOST, SMTP_PORT


def handle_send_email(payload: dict) -> None:
    to_addr = str(payload.get("to") or "").strip()
    subject = str(payload.get("subject") or "(no subject)").strip()
    body = str(payload.get("body") or "")

    if not to_addr:
        print("[Email] Missing recipient email address.")
        return

    if not SENDER_EMAIL or not SENDER_APP_PASSWORD or SENDER_EMAIL.startswith(("Enter", "your_")):
        print("[Email] Configure AGENT_SENDER_EMAIL and AGENT_SENDER_APP_PASSWORD in .env first.")
        return

    message = EmailMessage()
    message["From"] = SENDER_EMAIL
    message["To"] = to_addr
    message["Subject"] = subject
    message.set_content(body)

    try:
        with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, timeout=30) as server:
            server.login(SENDER_EMAIL, SENDER_APP_PASSWORD)
            server.send_message(message)
        print(f"[Email] Sent to {to_addr}.")
    except Exception as e:
        print(f"[Email] Send failed: {e}")