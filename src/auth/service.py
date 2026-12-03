
from sqlalchemy.exc import IntegrityError

from src.auth.repository import create_user, get_user_by_email
from src.auth.security import hash_password, verify_password


def authenticate_user(email: str, password: str):
    """Authenticate an active user using their email and password."""

    if not email or not password:
        return None

    user = get_user_by_email(email.strip().lower())

    if not user:
        return None

    if not user["is_active"]:
        return None

    if not verify_password(password, user["password_hash"]):
        return None

    return {
        "user_id": user["user_id"],
        "email": user["email"],
        "role": user["role"],
        "is_active": user["is_active"],
    }


def register_user(
    email: str,
    password: str,
    confirm_password: str,
):
    """Register a new account with the least-privileged role."""

    email = email.strip().lower()

    if not email or not password or not confirm_password:
        raise ValueError("All fields are required.")

    if "@" not in email or "." not in email.split("@")[-1]:
        raise ValueError("Enter a valid email address.")

    if password != confirm_password:
        raise ValueError("Passwords do not match.")

    if len(password.encode("utf-8")) < 12:
        raise ValueError("Password must contain at least 12 characters.")

    if len(password.encode("utf-8")) > 72:
        raise ValueError("Password cannot exceed 72 UTF-8 bytes.")

    if get_user_by_email(email):
        raise ValueError("An account with this email already exists.")

    password_hash = hash_password(password)

    try:
        return create_user(
            email=email,
            password_hash=password_hash,
            role="viewer",
        )
    except IntegrityError:
        raise ValueError(
            "An account with this email already exists."
        ) from None
