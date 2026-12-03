
from unittest.mock import MagicMock

import pytest
from requests import patch
from requests import patch

from src.auth import service

from src.auth.repository import (
    create_user,
    get_user_by_email,
    get_user_by_id,
    get_all_users,
    update_user_role,
    update_user_status,
)


def test_register_user_creates_viewer(monkeypatch):
    created_user = {
        "user_id": 1,
        "email": "new@example.com",
        "role": "viewer",
    }

    monkeypatch.setattr(
        service,
        "get_user_by_email",
        lambda email: None,
    )

    monkeypatch.setattr(
        service,
        "hash_password",
        lambda password: "hashed_password",
    )

    def fake_create_user(email, password_hash, role):
        assert role == "viewer"
        return created_user

    monkeypatch.setattr(
        service,
        "create_user",
        fake_create_user,
    )

    result = service.register_user(
        "NEW@example.com",
        "StrongPassword123!",
        "StrongPassword123!",
    )

    assert result["role"] == "viewer"
    assert result["email"] == "new@example.com"


def test_register_user_rejects_password_mismatch():
    with pytest.raises(ValueError, match="Passwords do not match"):
        service.register_user(
            "new@example.com",
            "StrongPassword123!",
            "DifferentPassword123!",
        )


def test_register_user_rejects_short_password():
    with pytest.raises(ValueError, match="at least 12"):
        service.register_user(
            "new@example.com",
            "short",
            "short",
        )


def test_register_user_rejects_existing_email(monkeypatch):
    monkeypatch.setattr(
        service,
        "get_user_by_email",
        lambda email: {"email": email},
    )

    with pytest.raises(ValueError, match="already exists"):
        service.register_user(
            "existing@example.com",
            "StrongPassword123!",
            "StrongPassword123!",
        )



@patch("src.auth.repository.get_database_engine")
def test_get_user_by_id(mock_get_engine):
    mock_engine = MagicMock()
    mock_connection = MagicMock()
    mock_get_engine.return_value = mock_engine

    mock_result = MagicMock()
    mock_result.mappings.return_value.first.return_value = {
        "user_id": 1,
        "email": "admin@example.com",
        "role": "admin",
        "is_active": True,
    }

    mock_connection.execute.return_value = mock_result
    mock_engine.connect.return_value.__enter__.return_value = mock_connection

    result = get_user_by_id(1)

    assert result["user_id"] == 1
    assert result["email"] == "admin@example.com"


@patch("src.auth.repository.get_database_engine")
def test_get_all_users(mock_get_engine):
    mock_engine = MagicMock()
    mock_connection = MagicMock()
    mock_get_engine.return_value = mock_engine

    mock_result = MagicMock()
    mock_result.mappings.return_value.all.return_value = [
        {
            "user_id": 1,
            "email": "admin@example.com",
            "role": "admin",
            "is_active": True,
        },
        {
            "user_id": 2,
            "email": "analyst@example.com",
            "role": "analyst",
            "is_active": True,
        },
    ]

    mock_connection.execute.return_value = mock_result
    mock_engine.connect.return_value.__enter__.return_value = mock_connection

    result = get_all_users()

    assert len(result) == 2
    assert result[0]["role"] == "admin"
    assert result[1]["role"] == "analyst"


@patch("src.auth.repository.get_database_engine")
def test_update_user_role(mock_get_engine):
    mock_engine = MagicMock()
    mock_connection = MagicMock()
    mock_get_engine.return_value = mock_engine

    mock_result = MagicMock()
    mock_result.mappings.return_value.first.return_value = {
        "user_id": 2,
        "email": "analyst@example.com",
        "role": "viewer",
        "is_active": True,
    }

    mock_connection.execute.return_value = mock_result
    mock_engine.begin.return_value.__enter__.return_value = mock_connection

    result = update_user_role(2, "viewer")

    assert result["user_id"] == 2
    assert result["role"] == "viewer"

@patch("src.auth.repository.get_database_engine")
def test_update_user_status(mock_get_engine):
    mock_engine = MagicMock()
    mock_connection = MagicMock()
    mock_get_engine.return_value = mock_engine

    mock_result = MagicMock()
    mock_result.mappings.return_value.first.return_value = {
        "user_id": 2,
        "email": "analyst@example.com",
        "role": "analyst",
        "is_active": False,
    }

    mock_connection.execute.return_value = mock_result
    mock_engine.begin.return_value.__enter__.return_value = mock_connection

    result = update_user_status(2, False)

    assert result["user_id"] == 2
    assert result["is_active"] is False

