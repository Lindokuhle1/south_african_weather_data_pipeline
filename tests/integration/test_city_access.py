import uuid

import pytest
from sqlalchemy import text

from src.loading.database import get_database_engine
from src.loading.city_repository import upsert_city
from dashboard import queries


@pytest.fixture
def city_access_data(monkeypatch):
    """
    Create isolated Cape Town and Durban test records.

    Redirect dashboard queries to the integration-test engine
    so the actual SQL executes against PostgreSQL.
    """
    engine = get_database_engine()

    monkeypatch.setattr(
        queries,
        "get_database_engine",
        lambda: engine,
    )

    unique_id = uuid.uuid4().hex[:8]

    cape_town = {
        "name": f"Access Test Cape Town {unique_id}",
        "latitude": -33.9249,
        "longitude": 18.4241,
    }

    durban = {
        "name": f"Access Test Durban {unique_id}",
        "latitude": -29.8587,
        "longitude": 31.0218,
    }

    city_ids = []

    try:
        with engine.begin() as connection:
            cape_town_id = upsert_city(connection, cape_town)
            durban_id = upsert_city(connection, durban)

            city_ids.extend([cape_town_id, durban_id])

            connection.execute(
                text("""
                    INSERT INTO weather_measurements (
                        city_id,
                        measured_at,
                        temperature_c,
                        relative_humidity,
                        wind_speed_kmh,
                        precipitation_mm,
                        weather_code
                    )
                    VALUES
                        (
                            :cape_town_id,
                            '2026-12-01 10:00:00+00',
                            25.5,
                            60,
                            15.0,
                            0.0,
                            1
                        ),
                        (
                            :durban_id,
                            '2026-12-01 11:00:00+00',
                            28.0,
                            75,
                            12.0,
                            1.5,
                            2
                        )
                """),
                {
                    "cape_town_id": cape_town_id,
                    "durban_id": durban_id,
                },
            )

        yield {
            "cape_town_id": cape_town_id,
            "durban_id": durban_id,
            "cape_town_name": cape_town["name"],
            "durban_name": durban["name"],
        }

    finally:
        if city_ids:
            with engine.begin() as connection:
                connection.execute(
                    text("""
                        DELETE FROM weather_measurements
                        WHERE city_id = ANY(
                            CAST(:city_ids AS INTEGER[])
                        )
                    """),
                    {"city_ids": city_ids},
                )

                connection.execute(
                    text("""
                        DELETE FROM cities
                        WHERE city_id = ANY(
                            CAST(:city_ids AS INTEGER[])
                        )
                    """),
                    {"city_ids": city_ids},
                )

        engine.dispose()


def test_user_can_only_access_assigned_city(city_access_data):
    data = city_access_data

    result = queries.get_weather_measurements_paginated(
        allowed_city_ids=[data["cape_town_id"]],
        is_super_admin=False,
    )

    city_names = result["city_name"].tolist()

    assert data["cape_town_name"] in city_names
    assert data["durban_name"] not in city_names


def test_user_without_assigned_cities_cannot_access_weather(
    city_access_data,
):
    result = queries.get_weather_measurements_paginated(
        allowed_city_ids=[],
        is_super_admin=False,
    )

    assert result.empty


def test_super_admin_can_access_all_cities(city_access_data):
    data = city_access_data

    result = queries.get_weather_measurements_paginated(
        allowed_city_ids=[],
        is_super_admin=True,
    )

    city_names = result["city_name"].tolist()

    assert data["cape_town_name"] in city_names
    assert data["durban_name"] in city_names


def test_super_admin_can_access_all_cities(city_access_data):
    data = city_access_data

    result = queries.get_weather_measurements_paginated(
        start_date="2026-12-01T09:00:00Z",
        end_date="2026-12-01T12:00:00Z",
        allowed_city_ids=[],
        is_super_admin=True,
    )

    city_names = result["city_name"].tolist()

    assert data["cape_town_name"] in city_names
    assert data["durban_name"] in city_names