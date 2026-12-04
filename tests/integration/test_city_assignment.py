
import uuid

import pytest
from sqlalchemy import text

from src.auth.repository import (
    get_user_city_ids,
    replace_user_city_access,
)
from src.loading.database import get_database_engine


@pytest.fixture
def city_assignment_data():
    engine = get_database_engine()

    unique = uuid.uuid4().hex[:12]

    user_ids = []
    city_ids = []

    try:
        with engine.begin() as connection:
            # Create two test users.
            for suffix in ("actor", "target"):
                user_id = connection.execute(
                    text("""
                        INSERT INTO users (
                            email,
                            password_hash,
                            role,
                            is_active
                        )
                        VALUES (
                            :email,
                            :password_hash,
                            'admin',
                            TRUE
                        )
                        RETURNING user_id
                    """),
                    {
                        "email": f"{suffix}_{unique}@example.com",
                        "password_hash": "integration-test-hash",
                    },
                ).scalar_one()

                user_ids.append(user_id)

            # Create three test cities.
            for index in range(3):
                city_id = connection.execute(
                    text("""
                        INSERT INTO cities (
                            city_name,
                            country,
                            latitude,
                            longitude
                        )
                        VALUES (
                            :city_name,
                            'South Africa',
                            :latitude,
                            :longitude
                        )
                        RETURNING city_id
                    """),
                    {
                        "city_name": f"Assignment Test {unique} {index}",
                        "latitude": -30.0 + index,
                        "longitude": 25.0 + index,
                    },
                ).scalar_one()

                city_ids.append(city_id)

        yield {
            "actor_id": user_ids[0],
            "target_id": user_ids[1],
            "city_ids": city_ids,
        }

    finally:
        with engine.begin() as connection:
            if user_ids:
                connection.execute(
                    text("""
                        DELETE FROM user_city_access
                        WHERE user_id = ANY(:user_ids)
                    """),
                    {"user_ids": user_ids},
                )

                connection.execute(
                    text("""
                        DELETE FROM users
                        WHERE user_id = ANY(:user_ids)
                    """),
                    {"user_ids": user_ids},
                )

            if city_ids:
                connection.execute(
                    text("""
                        DELETE FROM cities
                        WHERE city_id = ANY(:city_ids)
                    """),
                    {"city_ids": city_ids},
                )

        engine.dispose()


def test_assign_multiple_cities(city_assignment_data):
    target_id = city_assignment_data["target_id"]
    actor_id = city_assignment_data["actor_id"]
    city_ids = city_assignment_data["city_ids"]

    result = replace_user_city_access(
        target_id,
        city_ids[:2],
        actor_id,
    )

    assert result == sorted(city_ids[:2])
    assert get_user_city_ids(target_id) == sorted(city_ids[:2])


def test_replace_existing_city_assignments(city_assignment_data):
    target_id = city_assignment_data["target_id"]
    actor_id = city_assignment_data["actor_id"]
    city_ids = city_assignment_data["city_ids"]

    replace_user_city_access(
        target_id,
        city_ids[:2],
        actor_id,
    )

    replace_user_city_access(
        target_id,
        [city_ids[2]],
        actor_id,
    )

    assert get_user_city_ids(target_id) == [city_ids[2]]


def test_empty_city_list_revokes_all_access(city_assignment_data):
    target_id = city_assignment_data["target_id"]
    actor_id = city_assignment_data["actor_id"]
    city_ids = city_assignment_data["city_ids"]

    replace_user_city_access(
        target_id,
        city_ids,
        actor_id,
    )

    replace_user_city_access(
        target_id,
        [],
        actor_id,
    )

    assert get_user_city_ids(target_id) == []


def test_invalid_city_rolls_back_existing_assignments(
    city_assignment_data,
):
    target_id = city_assignment_data["target_id"]
    actor_id = city_assignment_data["actor_id"]
    city_ids = city_assignment_data["city_ids"]

    replace_user_city_access(
        target_id,
        city_ids[:2],
        actor_id,
    )

    with pytest.raises(Exception):
        replace_user_city_access(
            target_id,
            [999999999],
            actor_id,
        )

    assert get_user_city_ids(target_id) == sorted(city_ids[:2])

