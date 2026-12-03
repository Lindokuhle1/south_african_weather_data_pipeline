from sqlalchemy import text

from src.loading.database import get_database_engine


def create_user(email: str, password_hash: str, role: str = "user"):
    """
    Create a new user account.
    """

    query = text("""
        INSERT INTO users (email, password_hash, role)
        VALUES (:email, :password_hash, :role)
        RETURNING user_id, email, role, is_active, created_at
    """)

    engine = get_database_engine()

    try:
        with engine.begin() as connection:
            result = connection.execute(
                query,
                {
                    "email": email.strip().lower(),
                    "password_hash": password_hash,
                    "role": role
                }
            )

            return dict(result.mappings().one())

    finally:
        engine.dispose()


def get_user_by_email(email: str):
    """
    Retrieve a user by email address.
    """

    query = text("""
        SELECT
            user_id,
            email,
            password_hash,
            role,
            is_active,
            created_at
        FROM users
        WHERE LOWER(email) = LOWER(:email)
        LIMIT 1
    """)

    engine = get_database_engine()

    try:
        with engine.connect() as connection:
            result = connection.execute(
                query,
                {"email": email.strip()}
            )

            user = result.mappings().first()

            return dict(user) if user else None

    finally:
        engine.dispose()
