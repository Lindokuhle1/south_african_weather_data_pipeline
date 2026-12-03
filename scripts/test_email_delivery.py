
import sys
from pathlib import Path

from dotenv import load_dotenv

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

load_dotenv(PROJECT_ROOT / ".env")

from src.auth.email_service import send_email


def main():
    recipient = input(
        "Enter your email address to receive the test: "
    ).strip()

    if not recipient:
        print("Recipient email is required.")
        return

    try:
        send_email(
            recipient=recipient,
            subject="Weather Pipeline - SMTP Test",
            body="""
Hello,

This is a test email from the South African Weather Data Pipeline.

Gmail SMTP integration is working correctly.

Regards,
Weather Pipeline
            """.strip(),
        )

        print("Email submitted successfully.")

    except RuntimeError as error:
        print(f"Email delivery failed: {error}")


if __name__ == "__main__":
    main()
