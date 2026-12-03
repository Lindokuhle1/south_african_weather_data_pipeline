
from src.auth.permissions import (
    Permission,
    Role,
    require_permission,
    is_super_admin,
)
from sqlalchemy.exc import IntegrityError

from src.auth.repository import (
    create_user,
    get_user_by_email,
    get_all_users,
    get_user_by_id,
    update_user_role,
    update_user_status,
)

from src.auth.security import hash_password

from src.auth.repository import (
    get_all_users,
    get_user_by_id,
    update_user_role,
    update_user_status,
)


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

def create_managed_user(
    actor: dict,
    email: str,
    password: str,
    confirm_password: str,
    role: str = "viewer",
):
    """Create a user account with administrator-controlled role assignment."""

    # Check whether the actor can create accounts.
    require_permission(actor, Permission.CREATE_USERS)

    # Validate role.
    valid_roles = {item.value for item in Role}

    if role not in valid_roles:
        raise ValueError("Invalid role.")

    # Restrict elevated role assignments.
    if role == Role.ADMIN.value:
        require_permission(actor, Permission.ASSIGN_ADMIN)

    if role == Role.SUPER_ADMIN.value:
        require_permission(actor, Permission.MANAGE_SUPER_ADMINS)

    # Normalize email.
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

    # Hash the password before persistence.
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
