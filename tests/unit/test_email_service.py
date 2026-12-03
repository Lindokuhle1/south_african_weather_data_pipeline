
from unittest.mock import MagicMock, patch

from src.auth.email_service import send_email


@patch("src.auth.email_service.smtplib.SMTP")
def test_send_email_success(mock_smtp):
    mock_server = MagicMock()
    mock_smtp.return_value.__enter__.return_value = mock_server

    with patch.dict(
        "os.environ",
        {
            "SMTP_HOST": "smtp.gmail.com",
            "SMTP_PORT": "587",
            "SMTP_USERNAME": "test@gmail.com",
            "SMTP_PASSWORD": "test-app-password",
            "EMAIL_FROM": "test@gmail.com",
        },
    ):
        send_email(
            recipient="recipient@example.com",
            subject="Test email",
            body="This is a test email.",
        )

    mock_server.starttls.assert_called_once()
    mock_server.login.assert_called_once()
    mock_server.send_message.assert_called_once()
