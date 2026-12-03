from src.auth.repository import get_user_by_email
from src.auth.security import verify_password


def authenticate_user(email: str, password: str):
    """
    Authenticate a user using email and password.

    Returns:
        dict: Authenticated user information.
        None: If authentication fails.
    """

    if not email or not password:
        return None

    user = get_user_by_email(email.strip().lower())

    if not user:
        return None

    if not user["is_active"]:
        return None

    password_is_valid = verify_password(
        password,
        user["password_hash"]
    )

    if not password_is_valid:
        return None

    return {
        "user_id": user["user_id"],
        "email": user["email"],
        "role": user["role"],
        "is_active": user["is_active"]
    }