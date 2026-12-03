
import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from sqlalchemy.exc import IntegrityError

from src.auth.permissions import (
    Permission,
    Role,
    require_permission,
)

from src.auth.repository import (
    create_invitation as save_invitation,
    get_user_by_email,
    activate_invitation as activate_user_invitation,
)

from src.auth.security import hash_password


INVITATION_EXPIRY_HOURS = 24


def _validate_email(email: str) -> str:
    """Normalize and validate an email address."""

    email = email.strip().lower()

    if not email or "@" not in email:
        raise ValueError("Enter a valid email address.")

    if "." not in email.split("@")[-1]:
        raise ValueError("Enter a valid email address.")

    return email


def _hash_token(token: str) -> str:
    """Return the SHA-256 hash of an invitation token."""

    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_user_invitation(
    actor: dict,
    email: str,
    role: str = "viewer",
):
    """Create a secure invitation for a new user."""

    require_permission(actor, Permission.CREATE_USERS)

    email = _validate_email(email)

    valid_roles = {item.value for item in Role}

    if role not in valid_roles:
        raise ValueError("Invalid role.")

    if role == Role.ADMIN.value:
        require_permission(actor, Permission.ASSIGN_ADMIN)

    if role == Role.SUPER_ADMIN.value:
        require_permission(actor, Permission.MANAGE_SUPER_ADMINS)

    if get_user_by_email(email):
        raise ValueError(
            "An account with this email already exists."
        )

    # Generate a cryptographically secure token.
    token = secrets.token_urlsafe(32)

    # Store only the token hash in PostgreSQL.
    token_hash = _hash_token(token)

    expires_at = (
        datetime.now(timezone.utc)
        + timedelta(hours=INVITATION_EXPIRY_HOURS)
    )

    try:
        invitation = save_invitation(
            email=email,
            role=role,
            token_hash=token_hash,
            expires_at=expires_at,
            created_by=actor["user_id"],
        )

    except IntegrityError:
        raise ValueError(
            "An invitation for this email could not be created."
        ) from None

    # The raw token is returned once for email delivery.
    # Never store or log it.
    return {
        "invitation": invitation,
        "token": token,
    }


def activate_user_account(
    token: str,
    password: str,
    confirm_password: str,
):
    """Activate an invited account using its invitation token."""

    if not token or not password or not confirm_password:
        raise ValueError("All fields are required.")

    if password != confirm_password:
        raise ValueError("Passwords do not match.")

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
            "This invitation is invalid, expired, or has already been used."
        )

    return {
        "user_id": user["user_id"],
        "email": user["email"],
        "role": user["role"],
        "is_active": user["is_active"],
    }
