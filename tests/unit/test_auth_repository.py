from unittest.mock import MagicMock, patch

from src.auth.repository import create_user, get_user_by_email


@patch("src.auth.repository.get_database_engine")
def test_create_user(mock_get_engine):
    mock_engine = MagicMock()
    mock_connection = MagicMock()
    mock_get_engine.return_value = mock_engine

    mock_result = MagicMock()
    mock_result.mappings.return_value.one.return_value = {
        "user_id": 1,
        "email": "admin@example.com",
        "role": "admin"
    }

    mock_connection.execute.return_value = mock_result
    mock_engine.begin.return_value.__enter__.return_value = mock_connection

    result = create_user(
        "ADMIN@example.com",
        "hashed_password",
        "admin"
    )

    assert result["email"] == "admin@example.com"
    assert result["role"] == "admin"


@patch("src.auth.repository.get_database_engine")
def test_get_user_by_email(mock_get_engine):
    mock_engine = MagicMock()
    mock_connection = MagicMock()
    mock_get_engine.return_value = mock_engine

    mock_result = MagicMock()
    mock_result.mappings.return_value.first.return_value = {
        "user_id": 1,
        "email": "admin@example.com",
        "role": "admin",
        "is_active": True
    }

    mock_connection.execute.return_value = mock_result
    mock_engine.connect.return_value.__enter__.return_value = mock_connection

    result = get_user_by_email("admin@example.com")

    assert result["email"] == "admin@example.com"