
from unittest.mock import patch

import pytest

from src.auth.invitation_service import (
    create_user_invitation,
    create_and_send_invitation,
    verify_user_invitation_otp,
    activate_user_account,
    _hash_token,
)


@pytest.fixture
def super_admin():
    return {
        "user_id": 1,
        "email": "admin@example.com",
        "role": "super_admin",
        "is_active": True,
    }


@pytest.fixture
def admin():
    return {
        "user_id": 2,
        "email": "cityadmin@example.com",
        "role": "admin",
        "is_active": True,
    }


@pytest.fixture
def available_cities():
    return [
        {
            "city_id": 1,
            "city_name": "Cape Town",
            "country": "South Africa",
        },
        {
            "city_id": 2,
            "city_name": "Durban",
            "country": "South Africa",
        },
        {
            "city_id": 3,
            "city_name": "Johannesburg",
            "country": "South Africa",
        },
    ]


# --------------------------------------------------
# INVITATION CREATION
# --------------------------------------------------

def test_create_user_invitation_success(
    super_admin,
    available_cities,
):
    with (
        patch(
            "src.auth.invitation_service.get_user_by_email",
            return_value=None,
        ),
        patch(
            "src.auth.invitation_service.get_all_cities",
            return_value=available_cities,
        ),
        patch(
            "src.auth.invitation_service.save_invitation"
        ) as save_invitation,
        patch(
            "src.auth.invitation_service.secrets.randbelow",
            return_value=123456,
        ),
        patch(
            "src.auth.invitation_service._hash_otp",
            return_value="hashed-otp",
        ),
    ):
        save_invitation.return_value = {
            "invitation_id": 1,
            "email": "newuser@example.com",
            "role": "viewer",
            "city_id": 2,
        }

        result = create_user_invitation(
            actor=super_admin,
            email="NewUser@example.com",
            role="viewer",
            city_id=2,
        )

    assert result["invitation"]["email"] == "newuser@example.com"
    assert result["token"]
    assert result["otp"] == "123456"

    saved_arguments = save_invitation.call_args.kwargs

    assert saved_arguments["email"] == "newuser@example.com"
    assert saved_arguments["role"] == "viewer"
    assert saved_arguments["city_id"] == 2
    assert saved_arguments["created_by"] == 1
    assert saved_arguments["otp_hash"] == "hashed-otp"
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
                city_id=2,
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
                city_id=2,
            )


def test_create_invitation_rejects_missing_city(super_admin):
    with pytest.raises(ValueError, match="Select a city"):
        create_user_invitation(
            actor=super_admin,
            email="newuser@example.com",
            role="viewer",
            city_id=None,
        )


def test_create_invitation_rejects_nonexistent_city(
    super_admin,
    available_cities,
):
    with (
        patch(
            "src.auth.invitation_service.get_user_by_email",
            return_value=None,
        ),
        patch(
            "src.auth.invitation_service.get_all_cities",
            return_value=available_cities,
        ),
    ):
        with pytest.raises(ValueError, match="does not exist"):
            create_user_invitation(
                actor=super_admin,
                email="newuser@example.com",
                role="viewer",
                city_id=99,
            )


@pytest.mark.parametrize(
    "invalid_city_id",
    [
        0,
        -1,
        "2",
        2.5,
        True,
        False,
    ],
)
def test_create_invitation_rejects_invalid_city_id(
    super_admin,
    invalid_city_id,
):
    with (
        patch(
            "src.auth.invitation_service.get_user_by_email",
            return_value=None,
        ),
        patch(
            "src.auth.invitation_service.get_all_cities",
        ) as get_all_cities,
    ):
        with pytest.raises(ValueError, match="valid city"):
            create_user_invitation(
                actor=super_admin,
                email="newuser@example.com",
                role="viewer",
                city_id=invalid_city_id,
            )

        get_all_cities.assert_not_called()


def test_super_admin_can_invite_into_any_existing_city(
    super_admin,
    available_cities,
):
    with (
        patch(
            "src.auth.invitation_service.get_user_by_email",
            return_value=None,
        ),
        patch(
            "src.auth.invitation_service.get_all_cities",
            return_value=available_cities,
        ),
        patch(
            "src.auth.invitation_service.save_invitation",
            return_value={
                "invitation_id": 1,
                "email": "newuser@example.com",
                "role": "viewer",
                "city_id": 3,
            },
        ),
        patch(
            "src.auth.invitation_service.secrets.randbelow",
            return_value=123456,
        ),
        patch(
            "src.auth.invitation_service._hash_otp",
            return_value="hashed-otp",
        ),
    ):
        result = create_user_invitation(
            actor=super_admin,
            email="newuser@example.com",
            role="viewer",
            city_id=3,
        )

    assert result["invitation"]["city_id"] == 3


def test_admin_can_invite_into_assigned_city(
    admin,
    available_cities,
):
    with (
        patch(
            "src.auth.invitation_service.get_user_by_email",
            return_value=None,
        ),
        patch(
            "src.auth.invitation_service.get_all_cities",
            return_value=available_cities,
        ),
        patch(
            "src.auth.invitation_service.get_user_city_ids",
            return_value=[1, 2],
        ),
        patch(
            "src.auth.invitation_service.save_invitation",
            return_value={
                "invitation_id": 2,
                "email": "newuser@example.com",
                "role": "viewer",
                "city_id": 2,
            },
        ),
        patch(
            "src.auth.invitation_service.secrets.randbelow",
            return_value=123456,
        ),
        patch(
            "src.auth.invitation_service._hash_otp",
            return_value="hashed-otp",
        ),
    ):
        result = create_user_invitation(
            actor=admin,
            email="newuser@example.com",
            role="viewer",
            city_id=2,
        )

    assert result["invitation"]["city_id"] == 2


def test_admin_cannot_invite_into_unassigned_city(
    admin,
    available_cities,
):
    with (
        patch(
            "src.auth.invitation_service.get_user_by_email",
            return_value=None,
        ),
        patch(
            "src.auth.invitation_service.get_all_cities",
            return_value=available_cities,
        ),
        patch(
            "src.auth.invitation_service.get_user_city_ids",
            return_value=[1, 2],
        ),
    ):
        with pytest.raises(
            PermissionError,
            match="outside your assigned access",
        ):
            create_user_invitation(
                actor=admin,
                email="newuser@example.com",
                role="viewer",
                city_id=3,
            )


# --------------------------------------------------
# OTP VERIFICATION
# --------------------------------------------------

def test_verify_invitation_otp_success():
    with (
        patch(
            "src.auth.invitation_service._hash_otp",
            return_value="hashed-otp",
        ),
        patch(
            "src.auth.invitation_service.verify_invitation_otp",
            return_value=True,
        ) as verify_otp,
    ):
        result = verify_user_invitation_otp(
            token="valid-token",
            otp="123456",
        )

    assert result is True

    verify_otp.assert_called_once_with(
        token_hash=verify_otp.call_args.kwargs["token_hash"],
        otp_hash="hashed-otp",
    )


def test_verify_invitation_otp_rejects_invalid_otp():
    with pytest.raises(ValueError, match="six-digit OTP"):
        verify_user_invitation_otp(
            token="valid-token",
            otp="123",
        )


def test_verify_invitation_otp_rejects_wrong_otp():
    with (
        patch(
            "src.auth.invitation_service._hash_otp",
            return_value="hashed-wrong-otp",
        ),
        patch(
            "src.auth.invitation_service.verify_invitation_otp",
            return_value=False,
        ),
    ):
        with pytest.raises(ValueError, match="OTP is invalid"):
            verify_user_invitation_otp(
                token="valid-token",
                otp="999999",
            )


# --------------------------------------------------
# ACCOUNT ACTIVATION
# --------------------------------------------------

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


# --------------------------------------------------
# INVITATION EMAIL DELIVERY
# --------------------------------------------------

def test_create_and_send_invitation_success(super_admin):
    invitation = {
        "invitation_id": 10,
        "email": "newuser@example.com",
        "role": "viewer",
        "city_id": 2,
    }

    created_result = {
        "invitation": invitation,
        "token": "test-invitation-token",
        "otp": "123456",
    }

    with (
        patch(
            "src.auth.invitation_service.os.getenv",
            return_value="http://localhost:8501",
        ),
        patch(
            "src.auth.invitation_service.create_user_invitation",
            return_value=created_result,
        ) as create_invitation,
        patch(
            "src.auth.invitation_service.send_email",
        ) as send_email,
    ):
        result = create_and_send_invitation(
            actor=super_admin,
            email="newuser@example.com",
            role="viewer",
            city_id=2,
        )

    create_invitation.assert_called_once_with(
        actor=super_admin,
        email="newuser@example.com",
        role="viewer",
        city_id=2,
    )

    send_email.assert_called_once()

    email_arguments = send_email.call_args.kwargs

    assert email_arguments["recipient"] == "newuser@example.com"
    assert "123456" in email_arguments["body"]
    assert "test-invitation-token" in email_arguments["body"]

    assert result["email"] == "newuser@example.com"
    assert result["email_sent"] is True
    assert result["role"] == "viewer"
    assert result["city_id"] == 2

    # Raw credentials must not be returned to the administrator.
    assert "token" not in result
    assert "otp" not in result


def test_create_and_send_invitation_revokes_on_email_failure(
    super_admin,
):
    created_result = {
        "invitation": {
            "invitation_id": 11,
            "email": "newuser@example.com",
            "role": "viewer",
            "city_id": 2,
        },
        "token": "test-invitation-token",
        "otp": "123456",
    }

    with (
        patch(
            "src.auth.invitation_service.os.getenv",
            return_value="http://localhost:8501",
        ),
        patch(
            "src.auth.invitation_service.create_user_invitation",
            return_value=created_result,
        ),
        patch(
            "src.auth.invitation_service.send_email",
            side_effect=RuntimeError("SMTP connection failed"),
        ),
        patch(
            "src.auth.invitation_service.revoke_invitation",
        ) as revoke_invitation,
    ):
        with pytest.raises(
            RuntimeError,
            match="email delivery failed",
        ):
            create_and_send_invitation(
                actor=super_admin,
                email="newuser@example.com",
                role="viewer",
                city_id=2,
            )

    revoke_invitation.assert_called_once_with(
        _hash_token("test-invitation-token")
    )
