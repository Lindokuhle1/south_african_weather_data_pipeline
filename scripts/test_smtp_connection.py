import smtplib
import os

from dotenv import load_dotenv

load_dotenv()

host = os.getenv("SMTP_HOST", "smtp.gmail.com")
port = int(os.getenv("SMTP_PORT", "587"))

try:
    with smtplib.SMTP(host, port, timeout=20) as server:
        print("SMTP connection established")

        server.ehlo()
        print("Initial EHLO:", server.does_esmtp)

        server.starttls()
        print("TLS negotiation successful")

        server.ehlo()

        print("Authentication methods:")
        print(server.esmtp_features.get("auth", "Not advertised"))

except Exception as exc:
    print(f"Connection test failed: {type(exc).__name__}: {exc}")