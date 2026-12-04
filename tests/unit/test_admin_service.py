
from unittest.mock import patch

import pytest

from src.auth.admin_service import (
    list_users,
    change_user_role,
    change_user_status,
    change_user_city_access,
)


def make_user(user_id, role):
    return {
        "user_id": user_id,
        "email": f"user{user_id}@example.com",
        "role": role,
        "is_active": True,
    }


# --------------------------------------------------
# USER MANAGEMENT TESTS
# --------------------------------------------------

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


# --------------------------------------------------
# CITY ACCESS MANAGEMENT TESTS
# --------------------------------------------------

@patch("src.auth.admin_service.replace_user_city_access")
@patch("src.auth.admin_service.get_all_cities")
@patch("src.auth.admin_service.get_user_by_id")
def test_super_admin_can_assign_cities(
    mock_get_user,
    mock_get_cities,
    mock_replace_access,
):
    mock_get_user.return_value = make_user(2, "analyst")

    mock_get_cities.return_value = [
        {"city_id": 1, "city_name": "Cape Town"},
        {"city_id": 2, "city_name": "Durban"},
    ]

    mock_replace_access.return_value = [1, 2]

    actor = make_user(1, "super_admin")

    result = change_user_city_access(
        actor,
        2,
        [1, 2],
    )

    assert result == [1, 2]

    mock_replace_access.assert_called_once_with(
        user_id=2,
        city_ids=[1, 2],
        assigned_by=1,
    )


@patch("src.auth.admin_service.replace_user_city_access")
@patch("src.auth.admin_service.get_all_cities")
@patch("src.auth.admin_service.get_user_by_id")
def test_admin_can_assign_cities_to_analyst(
    mock_get_user,
    mock_get_cities,
    mock_replace_access,
):
    mock_get_user.return_value = make_user(2, "analyst")

    mock_get_cities.return_value = [
        {"city_id": 1, "city_name": "Cape Town"},
    ]

    mock_replace_access.return_value = [1]

    actor = make_user(1, "admin")

    result = change_user_city_access(
        actor,
        2,
        [1],
    )

    assert result == [1]

    mock_replace_access.assert_called_once_with(
        user_id=2,
        city_ids=[1],
        assigned_by=1,
    )


@patch("src.auth.admin_service.get_user_by_id")
def test_admin_cannot_manage_another_admin_city_access(
    mock_get_user,
):
    mock_get_user.return_value = make_user(2, "admin")

    actor = make_user(1, "admin")

    with pytest.raises(PermissionError):
        change_user_city_access(actor, 2, [1])


@patch("src.auth.admin_service.get_user_by_id")
def test_admin_cannot_manage_super_admin_city_access(
    mock_get_user,
):
    mock_get_user.return_value = make_user(2, "super_admin")

    actor = make_user(1, "admin")

    with pytest.raises(PermissionError):
        change_user_city_access(actor, 2, [1])


def test_user_cannot_change_own_city_access():
    actor = make_user(1, "super_admin")

    with pytest.raises(PermissionError):
        change_user_city_access(actor, 1, [1])


@patch("src.auth.admin_service.get_user_by_id")
def test_city_access_target_must_exist(mock_get_user):
    mock_get_user.return_value = None

    actor = make_user(1, "super_admin")

    with pytest.raises(ValueError, match="User not found"):
        change_user_city_access(actor, 2, [1])


@patch("src.auth.admin_service.get_all_cities")
@patch("src.auth.admin_service.get_user_by_id")
def test_invalid_city_id_is_rejected(
    mock_get_user,
    mock_get_cities,
):
    mock_get_user.return_value = make_user(2, "viewer")

    mock_get_cities.return_value = [
        {"city_id": 1, "city_name": "Cape Town"},
    ]

    actor = make_user(1, "super_admin")

    with pytest.raises(
        ValueError,
        match="selected cities do not exist",
    ):
        change_user_city_access(actor, 2, [999])


@patch("src.auth.admin_service.replace_user_city_access")
@patch("src.auth.admin_service.get_all_cities")
@patch("src.auth.admin_service.get_user_by_id")
def test_empty_city_list_revokes_all_access(
    mock_get_user,
    mock_get_cities,
    mock_replace_access,
):
    mock_get_user.return_value = make_user(2, "viewer")
    mock_get_cities.return_value = []
    mock_replace_access.return_value = []

    actor = make_user(1, "super_admin")

    result = change_user_city_access(
        actor,
        2,
        [],
    )

    assert result == []

    mock_replace_access.assert_called_once_with(
        user_id=2,
        city_ids=[],
        assigned_by=1,
    )


@patch("src.auth.admin_service.get_user_by_id")
def test_invalid_city_id_type_is_rejected(mock_get_user):
    mock_get_user.return_value = make_user(2, "viewer")

    actor = make_user(1, "super_admin")

    with pytest.raises(ValueError, match="Invalid city ID"):
        change_user_city_access(actor, 2, ["1"])


@patch("src.auth.admin_service.get_user_by_id")
def test_boolean_city_id_is_rejected(mock_get_user):
    mock_get_user.return_value = make_user(2, "viewer")

    actor = make_user(1, "super_admin")

    with pytest.raises(ValueError, match="Invalid city ID"):
        change_user_city_access(actor, 2, [True])


@patch("src.auth.admin_service.get_user_by_id")
def test_admin_cannot_assign_cities_to_super_admin(
    mock_get_user,
):
    mock_get_user.return_value = make_user(2, "super_admin")

    actor = make_user(1, "admin")

    with pytest.raises(PermissionError):
        change_user_city_access(actor, 2, [1])
