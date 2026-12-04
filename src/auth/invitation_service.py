
import hashlib
import hmac
import os
import secrets

from datetime import datetime, timedelta, timezone
from urllib.parse import quote

from dotenv import load_dotenv
from sqlalchemy.exc import IntegrityError

from src.auth.email_service import send_email

from src.auth.permissions import (
    Permission,
    Role,
    require_permission,
    is_super_admin,
)

from src.auth.repository import (
    create_invitation as save_invitation,
    get_user_by_email,
    get_user_city_ids,
    get_all_cities,
    verify_invitation_otp,
    activate_invitation as activate_user_invitation,
    revoke_invitation,
)

from src.auth.security import hash_password


load_dotenv()


INVITATION_EXPIRY_HOURS = 24
OTP_EXPIRY_MINUTES = 10
OTP_MAX_ATTEMPTS = 5


def _validate_email(email: str) -> str:
    """Normalize and validate an email address."""

    if not isinstance(email, str):
        raise ValueError("Enter a valid email address.")

    email = email.strip().lower()

    if not email or "@" not in email:
        raise ValueError("Enter a valid email address.")

    if "." not in email.split("@")[-1]:
        raise ValueError("Enter a valid email address.")

    return email


def _hash_token(token: str) -> str:
    """Hash an invitation token."""

    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def _hash_otp(otp: str) -> str:
    """Hash an OTP using the private application secret."""

    secret = os.getenv("OTP_SECRET")

    if not secret:
        raise RuntimeError(
            "OTP_SECRET is not configured."
        )

    return hmac.new(
        secret.encode("utf-8"),
        otp.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def _validate_invitation_city(
    actor: dict,
    city_id: int,
) -> None:
    """
    Validate the invitation city and actor's city permissions.

    Super admins can select any existing city.
    Admins can only select cities assigned to them.
    """

    if city_id is None:
        raise ValueError(
            "Select a city for this user."
        )

    if (
        isinstance(city_id, bool)
        or not isinstance(city_id, int)
        or city_id <= 0
    ):
        raise ValueError(
            "Select a valid city for this user."
        )

    cities = get_all_cities()

    valid_city_ids = {
        city["city_id"]
        for city in cities
    }

    if city_id not in valid_city_ids:
        raise ValueError(
            "The selected city does not exist."
        )

    if not is_super_admin(actor):
        assigned_city_ids = get_user_city_ids(
            actor["user_id"]
        )

        if city_id not in assigned_city_ids:
            raise PermissionError(
                "You cannot invite users into a city "
                "outside your assigned access."
            )


def create_user_invitation(
    actor: dict,
    email: str,
    role: str,
    city_id: int,
):
    """
    Create an invitation with a token, OTP and city assignment.

    Enforces role-level and city-level authorization.
    """

    require_permission(
        actor,
        Permission.CREATE_USERS,
    )

    email = _validate_email(email)

    # Validate the requested role.
    valid_roles = {
        item.value for item in Role
    }

    if role not in valid_roles:
        raise ValueError(
            "Invalid role."
        )

    # Enforce elevated-role permissions.
    if role == Role.ADMIN.value:
        require_permission(
            actor,
            Permission.ASSIGN_ADMIN,
        )

    if role == Role.SUPER_ADMIN.value:
        require_permission(
            actor,
            Permission.MANAGE_SUPER_ADMINS,
        )

    # Prevent invitations for existing accounts.
    if get_user_by_email(email):
        raise ValueError(
            "An account with this email already exists."
        )

    # Validate city existence and actor's city permissions.
    _validate_invitation_city(
        actor=actor,
        city_id=city_id,
    )

    # Generate invitation credentials.
    token = secrets.token_urlsafe(32)

    otp = f"{secrets.randbelow(1_000_000):06d}"

    token_hash = _hash_token(token)
    otp_hash = _hash_otp(otp)

    now = datetime.now(timezone.utc)

    expires_at = now + timedelta(
        hours=INVITATION_EXPIRY_HOURS
    )

    otp_expires_at = now + timedelta(
        minutes=OTP_EXPIRY_MINUTES
    )

    # Persist invitation.
    try:
        invitation = save_invitation(
            email=email,
            role=role,
            token_hash=token_hash,
            otp_hash=otp_hash,
            expires_at=expires_at,
            otp_expires_at=otp_expires_at,
            city_id=city_id,
            created_by=actor["user_id"],
        )

    except IntegrityError:
        raise ValueError(
            "An invitation for this email could not be created."
        ) from None

    return {
        "invitation": invitation,
        "token": token,
        "otp": otp,
    }


def verify_user_invitation_otp(
    token: str,
    otp: str,
) -> bool:
    """Verify the six-digit invitation OTP."""

    if not token or not otp:
        raise ValueError(
            "Invitation token and OTP are required."
        )

    if not otp.isdigit() or len(otp) != 6:
        raise ValueError(
            "Enter a valid six-digit OTP."
        )

    token_hash = _hash_token(token)
    otp_hash = _hash_otp(otp)

    verified = verify_invitation_otp(
        token_hash=token_hash,
        otp_hash=otp_hash,
    )

    if not verified:
        raise ValueError(
            "The OTP is invalid, expired, or the maximum "
            "number of attempts has been reached."
        )

    return True


def activate_user_account(
    token: str,
    password: str,
    confirm_password: str,
):
    """Activate an account after successful OTP verification."""

    if not token or not password or not confirm_password:
        raise ValueError(
            "All fields are required."
        )

    if password != confirm_password:
        raise ValueError(
            "Passwords do not match."
        )

    password_bytes = password.encode("utf-8")

    if len(password_bytes) < 12:
        raise ValueError(
            "Password must contain at least 12 characters."
        )

    if len(password_bytes) > 72:
        raise ValueError(
            "Password cannot exceed 72 UTF-8 bytes."
        )

    token_hash = _hash_token(token)
    password_hash = hash_password(password)

    try:
        user = activate_user_invitation(
            token_hash=token_hash,
            password_hash=password_hash,
        )

    except IntegrityError:
        raise ValueError(
            "This invitation cannot be used. "
            "The email may already have an account."
        ) from None

    if not user:
        raise ValueError(
            "This invitation is invalid, expired, "
            "or has not passed OTP verification."
        )

    return {
        "user_id": user["user_id"],
        "email": user["email"],
        "role": user["role"],
        "is_active": user["is_active"],
    }


def create_and_send_invitation(
    actor: dict,
    email: str,
    role: str,
    city_id: int,
):
    """
    Create an invitation and email its activation credentials.

    Revoke the invitation if email delivery fails.
    """

    app_base_url = os.getenv("APP_BASE_URL")

    if not app_base_url:
        raise RuntimeError(
            "APP_BASE_URL is not configured."
        )

    app_base_url = app_base_url.rstrip("/")

    result = create_user_invitation(
        actor=actor,
        email=email,
        role=role,
        city_id=city_id,
    )

    token = result["token"]
    otp = result["otp"]

    token_hash = _hash_token(token)

    activation_url = (
        f"{app_base_url}/?page=activate"
        f"&token={quote(token, safe='')}"
    )

    subject = "Weather Analytics - Account Activation"

    body = f"""
Hello,

An administrator has invited you to access the
South African Weather Analytics platform.

To activate your account:

1. Open the activation link below.
2. Enter the six-digit OTP.
3. Create and confirm your password.

Activation link:
{activation_url}

Your six-digit OTP:
{otp}

Security information:
- This invitation expires in 24 hours.
- The OTP expires in 10 minutes.
- You have a maximum of {OTP_MAX_ATTEMPTS} OTP verification attempts.
- Do not share this email or its activation credentials.

If you were not expecting this invitation, ignore this email.

South African Weather Analytics Team
""".strip()

    try:
        send_email(
            recipient=email,
            subject=subject,
            body=body,
        )

    except Exception as exc:
        try:
            revoke_invitation(token_hash)
        except Exception:
            pass

        raise RuntimeError(
            "Invitation was created but email delivery failed. "
            "The invitation has been revoked where possible. "
            "Please try again."
        ) from exc

    return {
        "invitation": result["invitation"],
        "email": email,
        "role": role,
        "city_id": city_id,
        "email_sent": True,
    }
