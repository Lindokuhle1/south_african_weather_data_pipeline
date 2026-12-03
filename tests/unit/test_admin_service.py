
from unittest.mock import patch

import pytest

from src.auth.admin_service import (
    list_users,
    change_user_role,
    change_user_status,
)


def make_user(user_id, role):
    return {
        "user_id": user_id,
        "email": f"user{user_id}@example.com",
        "role": role,
        "is_active": True,
    }


@patch("src.auth.admin_service.get_all_users")
def test_list_users_as_admin(mock_get_all_users):
    mock_get_all_users.return_value = []

    actor = make_user(1, "admin")

    result = list_users(actor)

    assert result == []
    mock_get_all_users.assert_called_once()


def test_viewer_cannot_list_users():
    actor = make_user(1, "viewer")

    with pytest.raises(PermissionError):
        list_users(actor)


@patch("src.auth.admin_service.update_user_role")
@patch("src.auth.admin_service.get_user_by_id")
def test_super_admin_can_assign_admin_role(
    mock_get_user,
    mock_update_role,
):
    mock_get_user.return_value = make_user(2, "viewer")
    mock_update_role.return_value = make_user(2, "admin")

    actor = make_user(1, "super_admin")

    result = change_user_role(actor, 2, "admin")

    assert result["role"] == "admin"
    mock_update_role.assert_called_once_with(2, "admin")


@patch("src.auth.admin_service.get_user_by_id")
def test_admin_cannot_assign_admin_role(mock_get_user):
    mock_get_user.return_value = make_user(2, "viewer")

    actor = make_user(1, "admin")

    with pytest.raises(PermissionError):
        change_user_role(actor, 2, "admin")


def test_user_cannot_change_own_role():
    actor = make_user(1, "super_admin")

    with pytest.raises(PermissionError):
        change_user_role(actor, 1, "admin")


@patch("src.auth.admin_service.update_user_status")
@patch("src.auth.admin_service.get_user_by_id")
def test_admin_can_deactivate_viewer(
    mock_get_user,
    mock_update_status,
):
    mock_get_user.return_value = make_user(2, "viewer")
    mock_update_status.return_value = {
        **make_user(2, "viewer"),
        "is_active": False,
    }

    actor = make_user(1, "admin")

    result = change_user_status(actor, 2, False)

    assert result["is_active"] is False
    mock_update_status.assert_called_once_with(2, False)


@patch("src.auth.admin_service.get_user_by_id")
def test_admin_cannot_deactivate_super_admin(mock_get_user):
    mock_get_user.return_value = make_user(2, "super_admin")

    actor = make_user(1, "admin")

    with pytest.raises(PermissionError):
        change_user_status(actor, 2, False)


def test_user_cannot_deactivate_own_account():
    actor = make_user(1, "super_admin")

    with pytest.raises(PermissionError):
        change_user_status(actor, 1, False)
