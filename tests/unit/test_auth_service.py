from unittest.mock import patch

from src.auth.service import authenticate_user


@patch("src.auth.service.verify_password")
@patch("src.auth.service.get_user_by_email")
def test_authenticate_user_success(mock_get_user, mock_verify):
    mock_get_user.return_value = {
        "user_id": 1,
        "email": "admin@example.com",
        "password_hash": "hashed_password",
        "role": "admin",
        "is_active": True
    }

    mock_verify.return_value = True

    result = authenticate_user(
        "admin@example.com",
        "CorrectPassword123!"
    )

    assert result is not None
    assert result["user_id"] == 1
    assert result["email"] == "admin@example.com"
    assert result["role"] == "admin"
    assert "password_hash" not in result


@patch("src.auth.service.get_user_by_email")
def test_authenticate_user_not_found(mock_get_user):
    mock_get_user.return_value = None

    result = authenticate_user(
        "unknown@example.com",
        "Password123!"
    )

    assert result is None


@patch("src.auth.service.get_user_by_email")
def test_authenticate_user_inactive_account(mock_get_user):
    mock_get_user.return_value = {
        "user_id": 1,
        "email": "admin@example.com",
        "password_hash": "hashed_password",
        "role": "admin",
        "is_active": False
    }

    result = authenticate_user(
        "admin@example.com",
        "Password123!"
    )

    assert result is None


@patch("src.auth.service.verify_password")
@patch("src.auth.service.get_user_by_email")
def test_authenticate_user_wrong_password(mock_get_user, mock_verify):
    mock_get_user.return_value = {
        "user_id": 1,
        "email": "admin@example.com",
        "password_hash": "hashed_password",
        "role": "admin",
        "is_active": True
    }

    mock_verify.return_value = False

    result = authenticate_user(
        "admin@example.com",
        "WrongPassword123!"
    )

    assert result is None


def test_authenticate_user_empty_credentials():
    assert authenticate_user("", "") is None