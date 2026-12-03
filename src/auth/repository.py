import hmac
from sqlalchemy import text
from datetime import datetime, timezone

from src.loading.database import get_database_engine


def create_user(email: str, password_hash: str, role: str = "viewer"):
    """Create a new user account."""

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
                    "role": role,
                },
            )

            return dict(result.mappings().one())

    finally:
        engine.dispose()


def get_user_by_email(email: str):
    """Retrieve a user by email address."""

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
                {"email": email.strip()},
            )

            user = result.mappings().first()

            return dict(user) if user else None

    finally:
        engine.dispose()


def get_user_by_id(user_id: int):
    """Retrieve a user by their ID."""

    query = text("""
        SELECT
            user_id,
            email,
            role,
            is_active,
            created_at,
            updated_at
        FROM users
        WHERE user_id = :user_id
    """)

    engine = get_database_engine()

    try:
        with engine.connect() as connection:
            result = connection.execute(
                query,
                {"user_id": user_id},
            )

            user = result.mappings().first()

            return dict(user) if user else None

    finally:
        engine.dispose()


def get_all_users():
    """Retrieve all users without exposing password hashes."""

    query = text("""
        SELECT
            user_id,
            email,
            role,
            is_active,
            created_at,
            updated_at
        FROM users
        ORDER BY created_at DESC
    """)

    engine = get_database_engine()

    try:
        with engine.connect() as connection:
            result = connection.execute(query)

            return [
                dict(user)
                for user in result.mappings().all()
            ]

    finally:
        engine.dispose()


def update_user_role(user_id: int, role: str):
    """Update a user's role."""

    query = text("""
        UPDATE users
        SET
            role = :role,
            updated_at = CURRENT_TIMESTAMP
        WHERE user_id = :user_id
        RETURNING user_id, email, role, is_active, updated_at
    """)

    engine = get_database_engine()

    try:
        with engine.begin() as connection:
            result = connection.execute(
                query,
                {
                    "user_id": user_id,
                    "role": role,
                },
            )

            user = result.mappings().first()

            return dict(user) if user else None

    finally:
        engine.dispose()


def update_user_status(user_id: int, is_active: bool):
    """Activate or deactivate a user account."""

    query = text("""
        UPDATE users
        SET
            is_active = :is_active,
            updated_at = CURRENT_TIMESTAMP
        WHERE user_id = :user_id
        RETURNING user_id, email, role, is_active, updated_at
    """)

    engine = get_database_engine()

    try:
        with engine.begin() as connection:
            result = connection.execute(
                query,
                {
                    "user_id": user_id,
                    "is_active": is_active,
                },
            )

            user = result.mappings().first()

            return dict(user) if user else None

    finally:
        engine.dispose()



def create_invitation(
    email: str,
    role: str,
    token_hash: str,
    otp_hash: str,
    expires_at,
    otp_expires_at,
    city_id: int,
    created_by: int,
):
    """Create or replace a pending invitation."""

    revoke_query = text("""
        UPDATE user_invitations
        SET revoked_at = CURRENT_TIMESTAMP
        WHERE LOWER(email) = LOWER(:email)
          AND accepted_at IS NULL
          AND revoked_at IS NULL
    """)

    insert_query = text("""
        INSERT INTO user_invitations (
            email,
            role,
            token_hash,
            otp_hash,
            expires_at,
            otp_expires_at,
            city_id,
            created_by
        )
        VALUES (
            :email,
            :role,
            :token_hash,
            :otp_hash,
            :expires_at,
            :otp_expires_at,
            :city_id,
            :created_by
        )
        RETURNING
            invitation_id,
            email,
            role,
            city_id,
            expires_at,
            otp_expires_at,
            created_at
    """)

    engine = get_database_engine()

    try:
        with engine.begin() as connection:
            connection.execute(
                revoke_query,
                {"email": email.strip().lower()},
            )

            result = connection.execute(
                insert_query,
                {
                    "email": email.strip().lower(),
                    "role": role,
                    "token_hash": token_hash,
                    "otp_hash": otp_hash,
                    "expires_at": expires_at,
                    "otp_expires_at": otp_expires_at,
                    "city_id": city_id,
                    "created_by": created_by,
                },
            )

            return dict(result.mappings().one())

    finally:
        engine.dispose()


def get_invitation_by_token_hash(token_hash: str):
    """Retrieve an invitation using its token hash."""

    query = text("""
        SELECT
            invitation_id,
            email,
            role,
            token_hash,
            otp_hash,
            otp_expires_at,
            otp_attempts,
            otp_verified_at,
            city_id,
            expires_at,
            accepted_at,
            revoked_at,
            created_by
        FROM user_invitations
        WHERE token_hash = :token_hash
        LIMIT 1
    """)

    engine = get_database_engine()

    try:
        with engine.connect() as connection:
            result = connection.execute(
                query,
                {"token_hash": token_hash},
            )

            invitation = result.mappings().first()

            return dict(invitation) if invitation else None

    finally:
        engine.dispose()


def verify_invitation_otp(
    token_hash: str,
    otp_hash: str,
):
    """
    Verify an OTP atomically.

    Maximum five attempts are allowed.
    """

    select_query = text("""
        SELECT
            invitation_id,
            otp_hash,
            otp_expires_at,
            otp_attempts,
            otp_verified_at
        FROM user_invitations
        WHERE token_hash = :token_hash
          AND accepted_at IS NULL
          AND revoked_at IS NULL
          AND expires_at > CURRENT_TIMESTAMP
        FOR UPDATE
    """)

    increment_attempt_query = text("""
        UPDATE user_invitations
        SET otp_attempts = otp_attempts + 1
        WHERE invitation_id = :invitation_id
    """)

    verify_query = text("""
        UPDATE user_invitations
        SET otp_verified_at = CURRENT_TIMESTAMP
        WHERE invitation_id = :invitation_id
          AND otp_verified_at IS NULL
    """)

    engine = get_database_engine()

    try:
        with engine.begin() as connection:
            result = connection.execute(
                select_query,
                {"token_hash": token_hash},
            )

            invitation = result.mappings().first()

            if not invitation:
                return False

            if invitation["otp_verified_at"] is not None:
                return True

            if invitation["otp_expires_at"] is None:
                return False

            if invitation["otp_expires_at"] <= datetime.now(timezone.utc):
                return False

            if invitation["otp_attempts"] >= 5:
                return False

            stored_hash = invitation["otp_hash"]

            if not stored_hash or not hmac.compare_digest(
                stored_hash.strip(),
                otp_hash,
            ):
                connection.execute(
                    increment_attempt_query,
                    {
                        "invitation_id": invitation["invitation_id"],
                    },
                )
                return False

            connection.execute(
                verify_query,
                {
                    "invitation_id": invitation["invitation_id"],
                },
            )

            return True

    finally:
        engine.dispose()


def activate_invitation(
    token_hash: str,
    password_hash: str,
):
    """
    Atomically create a user, assign their city and accept the invitation.

    OTP verification must already have succeeded.
    """

    select_query = text("""
        SELECT
            invitation_id,
            email,
            role,
            city_id,
            created_by
        FROM user_invitations
        WHERE token_hash = :token_hash
          AND accepted_at IS NULL
          AND revoked_at IS NULL
          AND expires_at > CURRENT_TIMESTAMP
          AND otp_verified_at IS NOT NULL
          AND city_id IS NOT NULL
        FOR UPDATE
    """)

    insert_user_query = text("""
        INSERT INTO users (
            email,
            password_hash,
            role,
            is_active
        )
        VALUES (
            :email,
            :password_hash,
            :role,
            TRUE
        )
        RETURNING
            user_id,
            email,
            role,
            is_active,
            created_at
    """)

    assign_city_query = text("""
        INSERT INTO user_city_access (
            user_id,
            city_id,
            assigned_by
        )
        VALUES (
            :user_id,
            :city_id,
            :assigned_by
        )
    """)

    accept_query = text("""
        UPDATE user_invitations
        SET accepted_at = CURRENT_TIMESTAMP
        WHERE invitation_id = :invitation_id
          AND accepted_at IS NULL
          AND revoked_at IS NULL
    """)

    engine = get_database_engine()

    try:
        with engine.begin() as connection:
            invitation_result = connection.execute(
                select_query,
                {"token_hash": token_hash},
            )

            invitation = invitation_result.mappings().first()

            if not invitation:
                return None

            user_result = connection.execute(
                insert_user_query,
                {
                    "email": invitation["email"],
                    "password_hash": password_hash,
                    "role": invitation["role"],
                },
            )

            user = dict(user_result.mappings().one())

            connection.execute(
                assign_city_query,
                {
                    "user_id": user["user_id"],
                    "city_id": invitation["city_id"],
                    "assigned_by": invitation["created_by"],
                },
            )

            connection.execute(
                accept_query,
                {
                    "invitation_id": invitation["invitation_id"],
                },
            )

            return user

    finally:
        engine.dispose()


def get_user_city_ids(user_id: int):
    """Return all city IDs assigned to a user."""

    query = text("""
        SELECT city_id
        FROM user_city_access
        WHERE user_id = :user_id
        ORDER BY city_id
    """)

    engine = get_database_engine()

    try:
        with engine.connect() as connection:
            result = connection.execute(
                query,
                {"user_id": user_id},
            )

            return [
                row["city_id"]
                for row in result.mappings().all()
            ]

    finally:
        engine.dispose()


def get_all_cities():
    """Return available cities for invitation assignment."""

    query = text("""
        SELECT
            city_id,
            city_name,
            country
        FROM cities
        ORDER BY city_name
    """)

    engine = get_database_engine()

    try:
        with engine.connect() as connection:
            result = connection.execute(query)

            return [
                dict(city)
                for city in result.mappings().all()
            ]

    finally:
        engine.dispose()


def revoke_invitation(token_hash: str):
    """Revoke a pending invitation."""

    query = text("""
        UPDATE user_invitations
        SET revoked_at = CURRENT_TIMESTAMP
        WHERE token_hash = :token_hash
          AND accepted_at IS NULL
          AND revoked_at IS NULL
    """)

    engine = get_database_engine()

    try:
        with engine.begin() as connection:
            result = connection.execute(
                query,
                {"token_hash": token_hash},
            )

            return result.rowcount > 0

    finally:
        engine.dispose()


def get_invitation_by_token_hash(token_hash: str):
    """Retrieve an invitation using its token hash."""

    query = text("""
        SELECT
            invitation_id,
            email,
            role,
            token_hash,
            expires_at,
            accepted_at,
            revoked_at,
            created_by
        FROM user_invitations
        WHERE token_hash = :token_hash
        LIMIT 1
    """)

    engine = get_database_engine()

    try:
        with engine.connect() as connection:

            result = connection.execute(
                query,
                {"token_hash": token_hash},
            )

            invitation = result.mappings().first()

            return dict(invitation) if invitation else None

    finally:
        engine.dispose()


def activate_invitation(token_hash: str, password_hash: str):
    """Atomically create a user and accept a valid invitation."""

    select_query = text("""
        SELECT
            invitation_id,
            email,
            role
        FROM user_invitations
        WHERE token_hash = :token_hash
          AND accepted_at IS NULL
          AND revoked_at IS NULL
          AND expires_at > CURRENT_TIMESTAMP
        FOR UPDATE
    """)

    insert_user_query = text("""
        INSERT INTO users (
            email,
            password_hash,
            role,
            is_active
        )
        VALUES (
            :email,
            :password_hash,
            :role,
            TRUE
        )
        RETURNING
            user_id,
            email,
            role,
            is_active,
            created_at
    """)

    accept_query = text("""
        UPDATE user_invitations
        SET accepted_at = CURRENT_TIMESTAMP
        WHERE invitation_id = :invitation_id
          AND accepted_at IS NULL
          AND revoked_at IS NULL
    """)

    engine = get_database_engine()

    try:
        with engine.begin() as connection:

            invitation_result = connection.execute(
                select_query,
                {"token_hash": token_hash},
            )

            invitation = invitation_result.mappings().first()

            if not invitation:
                return None

            user_result = connection.execute(
                insert_user_query,
                {
                    "email": invitation["email"],
                    "password_hash": password_hash,
                    "role": invitation["role"],
                },
            )

            user = dict(user_result.mappings().one())

            connection.execute(
                accept_query,
                {
                    "invitation_id": invitation["invitation_id"],
                },
            )

            return user

    finally:
        engine.dispose()
