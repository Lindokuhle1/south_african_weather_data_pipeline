
from enum import Enum


class Role(str, Enum):
    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    ANALYST = "analyst"
    VIEWER = "viewer"


class Permission(str, Enum):
    VIEW_DASHBOARD = "view_dashboard"
    VIEW_ANALYTICS = "view_analytics"
    FILTER_DATA = "filter_data"
    EXPORT_REPORTS = "export_reports"
    VIEW_DATA_QUALITY = "view_data_quality"
    VIEW_INGESTION_STATUS = "view_ingestion_status"

    VIEW_USERS = "view_users"
    CREATE_USERS = "create_users"
    EDIT_USERS = "edit_users"
    DEACTIVATE_USERS = "deactivate_users"

    ASSIGN_ANALYST_VIEWER = "assign_analyst_viewer"
    ASSIGN_ADMIN = "assign_admin"
    MANAGE_SUPER_ADMINS = "manage_super_admins"

    VIEW_AUDIT_LOGS = "view_audit_logs"
    MANAGE_SYSTEM_SETTINGS = "manage_system_settings"


ROLE_PERMISSIONS = {
    Role.SUPER_ADMIN: {
        Permission.VIEW_DASHBOARD,
        Permission.VIEW_ANALYTICS,
        Permission.FILTER_DATA,
        Permission.EXPORT_REPORTS,
        Permission.VIEW_DATA_QUALITY,
        Permission.VIEW_INGESTION_STATUS,
        Permission.VIEW_USERS,
        Permission.CREATE_USERS,
        Permission.EDIT_USERS,
        Permission.DEACTIVATE_USERS,
        Permission.ASSIGN_ANALYST_VIEWER,
        Permission.ASSIGN_ADMIN,
        Permission.MANAGE_SUPER_ADMINS,
        Permission.VIEW_AUDIT_LOGS,
        Permission.MANAGE_SYSTEM_SETTINGS,
    },

    Role.ADMIN: {
        Permission.VIEW_DASHBOARD,
        Permission.VIEW_ANALYTICS,
        Permission.FILTER_DATA,
        Permission.EXPORT_REPORTS,
        Permission.VIEW_DATA_QUALITY,
        Permission.VIEW_INGESTION_STATUS,
        Permission.VIEW_USERS,
        Permission.CREATE_USERS,
        Permission.EDIT_USERS,
        Permission.DEACTIVATE_USERS,
        Permission.ASSIGN_ANALYST_VIEWER,
        Permission.VIEW_AUDIT_LOGS,
    },

    Role.ANALYST: {
        Permission.VIEW_DASHBOARD,
        Permission.VIEW_ANALYTICS,
        Permission.FILTER_DATA,
        Permission.EXPORT_REPORTS,
        Permission.VIEW_DATA_QUALITY,
        Permission.VIEW_INGESTION_STATUS,
    },

    Role.VIEWER: {
        Permission.VIEW_DASHBOARD,
        Permission.VIEW_ANALYTICS,
        Permission.FILTER_DATA,
        Permission.VIEW_DATA_QUALITY,
        Permission.VIEW_INGESTION_STATUS,
    },
}


def get_role_permissions(role: str) -> set[Permission]:
    """
    Return the permissions assigned to a role.
    """

    try:
        selected_role = Role(role)
    except (ValueError, TypeError):
        return set()

    return ROLE_PERMISSIONS[selected_role]


def has_permission(
    user: dict | None,
    permission: Permission,
) -> bool:
    """
    Check whether an authenticated user has a permission.
    """

    if not user or not user.get("is_active", False):
        return False

    permissions = get_role_permissions(user.get("role"))

    return permission in permissions


def require_permission(
    user: dict | None,
    permission: Permission,
) -> None:
    """
    Raise an exception if the user lacks a permission.
    """

    if not has_permission(user, permission):
        raise PermissionError(
            f"You do not have permission: {permission.value}"
        )


def is_admin(user: dict | None) -> bool:
    """
    Check whether the user is an administrator.
    """

    if not user or not user.get("is_active", False):
        return False

    return user.get("role") in {
        Role.SUPER_ADMIN.value,
        Role.ADMIN.value,
    }


def is_super_admin(user: dict | None) -> bool:
    """
    Check whether the user is a Super Admin.
    """

    if not user or not user.get("is_active", False):
        return False

    return user.get("role") == Role.SUPER_ADMIN.value
