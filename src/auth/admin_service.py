
from sqlalchemy.exc import IntegrityError

from src.auth.permissions import (
    Permission,
    Role,
    require_permission,
    is_super_admin,
)

from src.auth.repository import (
    create_user,
    get_user_by_email,
    get_all_users,
    get_user_by_id,
    update_user_role,
    update_user_status,
    get_all_cities,
    replace_user_city_access,
)

from src.auth.security import hash_password


def list_users(actor: dict):
    """Return all users if the actor has permission."""

    require_permission(actor, Permission.VIEW_USERS)

    return get_all_users()


def change_user_role(actor: dict, target_user_id: int, new_role: str):
    """Change a user's role subject to administrator permissions."""

    require_permission(actor, Permission.EDIT_USERS)

    if new_role not in {role.value for role in Role}:
        raise ValueError("Invalid role.")

    if actor["user_id"] == target_user_id:
        raise PermissionError("You cannot change your own role.")

    target_user = get_user_by_id(target_user_id)

    if not target_user:
        raise ValueError("User not found.")

    if new_role in {Role.ADMIN.value, Role.SUPER_ADMIN.value}:
        if not is_super_admin(actor):
            raise PermissionError(
                "Only a super admin can assign administrator roles."
            )

    if target_user["role"] == Role.SUPER_ADMIN.value:
        if not is_super_admin(actor):
            raise PermissionError(
                "Only a super admin can modify another super admin."
            )

    return update_user_role(target_user_id, new_role)


def change_user_status(actor: dict, target_user_id: int, is_active: bool):
    """Activate or deactivate a user account."""

    require_permission(actor, Permission.DEACTIVATE_USERS)

    if actor["user_id"] == target_user_id:
        raise PermissionError("You cannot change your own account status.")

    target_user = get_user_by_id(target_user_id)

    if not target_user:
        raise ValueError("User not found.")

    if target_user["role"] == Role.SUPER_ADMIN.value:
        raise PermissionError(
            "Super admin accounts cannot be modified through this operation."
        )

    return update_user_status(target_user_id, is_active)


def change_user_city_access(
    actor: dict,
    target_user_id: int,
    city_ids: list[int],
):
    """
    Replace the cities assigned to a user.

    Super admins can manage admin, analyst, and viewer accounts.
    Admins can manage analyst and viewer accounts only.
    An empty city_ids list revokes all city access.
    """

    require_permission(
        actor,
        Permission.ASSIGN_ANALYST_VIEWER,
    )

    if actor["user_id"] == target_user_id:
        raise PermissionError(
            "You cannot change your own city assignments."
        )

    target_user = get_user_by_id(target_user_id)

    if not target_user:
        raise ValueError("User not found.")

    if target_user["role"] == Role.SUPER_ADMIN.value:
        raise PermissionError(
            "Super admin city access cannot be modified."
        )

    if not is_super_admin(actor):
        allowed_roles = {
            Role.ANALYST.value,
            Role.VIEWER.value,
        }

        if target_user["role"] not in allowed_roles:
            raise PermissionError(
                "Admins can only manage analyst and viewer city access."
            )

    if not isinstance(city_ids, (list, tuple, set)):
        raise ValueError(
            "City assignments must be provided as a list."
        )

    if any(
        isinstance(city_id, bool) or not isinstance(city_id, int)
        for city_id in city_ids
    ):
        raise ValueError("Invalid city ID.")

    normalized_city_ids = sorted(set(city_ids))

    available_city_ids = {
        city["city_id"]
        for city in get_all_cities()
    }

    invalid_city_ids = (
        set(normalized_city_ids) - available_city_ids
    )

    if invalid_city_ids:
        raise ValueError(
            "One or more selected cities do not exist."
        )

    return replace_user_city_access(
        user_id=target_user_id,
        city_ids=normalized_city_ids,
        assigned_by=actor["user_id"],
    )


def create_managed_user(
    actor: dict,
    email: str,
    password: str,
    confirm_password: str,
    role: str = "viewer",
):
    """Create a user account with administrator-controlled role assignment."""

    require_permission(actor, Permission.CREATE_USERS)

    valid_roles = {item.value for item in Role}

    if role not in valid_roles:
        raise ValueError("Invalid role.")

    if role == Role.ADMIN.value:
        require_permission(actor, Permission.ASSIGN_ADMIN)

    if role == Role.SUPER_ADMIN.value:
        require_permission(actor, Permission.MANAGE_SUPER_ADMINS)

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
            role=role,
        )

    except IntegrityError:
        raise ValueError(
            "An account with this email already exists."
        ) from None
