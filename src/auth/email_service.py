
import os
import smtplib

from email.message import EmailMessage


def send_email(
    recipient: str,
    subject: str,
    body: str,
) -> None:
    """Send an email using Gmail SMTP with TLS."""

    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))

    smtp_username = os.getenv("SMTP_USERNAME")
    smtp_password = os.getenv("SMTP_PASSWORD")
    email_from = os.getenv("EMAIL_FROM")

    if not all([
        smtp_username,
        smtp_password,
        email_from,
    ]):
        raise RuntimeError(
            "Email configuration is incomplete."
        )

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = email_from
    message["To"] = recipient
    message.set_content(body)

    stage = "connecting"

    try:
        with smtplib.SMTP(
            smtp_host,
            smtp_port,
            timeout=20,
        ) as server:

            stage = "SMTP handshake"
            server.ehlo()

            stage = "TLS negotiation"
            server.starttls()

            stage = "post-TLS handshake"
            server.ehlo()

            stage = "SMTP authentication"
            server.login(
                smtp_username,
                smtp_password,
            )

            stage = "sending email"
            server.send_message(message)

    except (smtplib.SMTPException, OSError) as exc:
        raise RuntimeError(
            f"SMTP failed during {stage}: "
            f"{type(exc).__name__}: {exc}"
        ) from exc
