
import pytest

from src.auth.permissions import (
    Role,
    Permission,
    get_role_permissions,
    has_permission,
    require_permission,
    is_admin,
    is_super_admin,
)


def make_user(role, is_active=True):
    return {
        "user_id": 1,
        "email": "test@example.com",
        "role": role,
        "is_active": is_active,
    }


def test_super_admin_has_system_management_permissions():

    permissions = get_role_permissions(Role.SUPER_ADMIN.value)

    assert Permission.MANAGE_SYSTEM_SETTINGS in permissions
    assert Permission.MANAGE_SUPER_ADMINS in permissions


def test_admin_can_manage_users_but_not_super_admins():

    permissions = get_role_permissions(Role.ADMIN.value)

    assert Permission.CREATE_USERS in permissions
    assert Permission.ASSIGN_ANALYST_VIEWER in permissions
    assert Permission.MANAGE_SUPER_ADMINS not in permissions


def test_analyst_can_export_reports():

    user = make_user(Role.ANALYST.value)

    assert has_permission(
        user,
        Permission.EXPORT_REPORTS,
    )


def test_viewer_cannot_export_reports():

    user = make_user(Role.VIEWER.value)

    assert not has_permission(
        user,
        Permission.EXPORT_REPORTS,
    )


def test_viewer_can_view_dashboard():

    user = make_user(Role.VIEWER.value)

    assert has_permission(
        user,
        Permission.VIEW_DASHBOARD,
    )


def test_inactive_user_has_no_permissions():

    user = make_user(
        Role.SUPER_ADMIN.value,
        is_active=False,
    )

    assert not has_permission(
        user,
        Permission.VIEW_DASHBOARD,
    )


def test_missing_user_has_no_permissions():

    assert not has_permission(
        None,
        Permission.VIEW_DASHBOARD,
    )


def test_invalid_role_has_no_permissions():

    assert get_role_permissions("unknown") == set()


def test_require_permission_rejects_viewer_export():

    user = make_user(Role.VIEWER.value)

    with pytest.raises(PermissionError):
        require_permission(
            user,
            Permission.EXPORT_REPORTS,
        )


def test_super_admin_is_admin():

    user = make_user(Role.SUPER_ADMIN.value)

    assert is_admin(user)
    assert is_super_admin(user)


def test_admin_is_not_super_admin():

    user = make_user(Role.ADMIN.value)

    assert is_admin(user)
    assert not is_super_admin(user)


def test_analyst_is_not_admin():

    user = make_user(Role.ANALYST.value)

    assert not is_admin(user)
    assert not is_super_admin(user)
