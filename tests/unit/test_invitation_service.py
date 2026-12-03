from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import pytest

from src.auth.invitation_service import (
    create_user_invitation,
    activate_user_account,
)


@pytest.fixture
def super_admin():
    return {
        "user_id": 1,
        "email": "admin@example.com",
        "role": "super_admin",
        "is_active": True,
    }


def test_create_user_invitation_success(super_admin):
    with (
        patch(
            "src.auth.invitation_service.get_user_by_email",
            return_value=None,
        ),
        patch(
            "src.auth.invitation_service.save_invitation"
        ) as save_invitation,
    ):
        save_invitation.return_value = {
            "invitation_id": 1,
            "email": "newuser@example.com",
            "role": "viewer",
        }

        result = create_user_invitation(
            actor=super_admin,
            email="NewUser@example.com",
            role="viewer",
        )

    assert result["invitation"]["email"] == "newuser@example.com"
    assert result["token"]

    saved_arguments = save_invitation.call_args.kwargs

    assert saved_arguments["email"] == "newuser@example.com"
    assert saved_arguments["role"] == "viewer"
    assert saved_arguments["created_by"] == 1
    assert saved_arguments["token_hash"] != result["token"]


def test_create_invitation_rejects_existing_user(super_admin):
    with patch(
        "src.auth.invitation_service.get_user_by_email",
        return_value={"user_id": 2},
    ):
        with pytest.raises(ValueError, match="already exists"):
            create_user_invitation(
                actor=super_admin,
                email="existing@example.com",
                role="viewer",
            )


def test_create_invitation_rejects_invalid_role(super_admin):
    with patch(
        "src.auth.invitation_service.get_user_by_email",
        return_value=None,
    ):
        with pytest.raises(ValueError, match="Invalid role"):
            create_user_invitation(
                actor=super_admin,
                email="newuser@example.com",
                role="invalid_role",
            )


def test_activate_user_account_success():
    with (
        patch(
            "src.auth.invitation_service.activate_user_invitation"
        ) as activate_invitation,
        patch(
            "src.auth.invitation_service.hash_password",
            return_value="hashed-password",
        ),
    ):
        activate_invitation.return_value = {
            "user_id": 10,
            "email": "newuser@example.com",
            "role": "viewer",
            "is_active": True,
        }

        result = activate_user_account(
            token="valid-token",
            password="StrongPassword123",
            confirm_password="StrongPassword123",
        )

    assert result["user_id"] == 10
    assert result["email"] == "newuser@example.com"
    assert result["role"] == "viewer"
    assert result["is_active"] is True


def test_activate_user_account_rejects_password_mismatch():
    with pytest.raises(ValueError, match="Passwords do not match"):
        activate_user_account(
            token="valid-token",
            password="StrongPassword123",
            confirm_password="DifferentPassword123",
        )


def test_activate_user_account_rejects_short_password():
    with pytest.raises(ValueError, match="at least 12 characters"):
        activate_user_account(
            token="valid-token",
            password="short",
            confirm_password="short",
        )


def test_activate_user_account_rejects_invalid_invitation():
    with (
        patch(
            "src.auth.invitation_service.activate_user_invitation",
            return_value=None,
        ),
        patch(
            "src.auth.invitation_service.hash_password",
            return_value="hashed-password",
        ),
    ):
        with pytest.raises(ValueError, match="invalid, expired"):
            activate_user_account(
                token="invalid-token",
                password="StrongPassword123",
                confirm_password="StrongPassword123",
            )