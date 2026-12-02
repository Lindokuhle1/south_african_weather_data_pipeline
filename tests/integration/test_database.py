
import pytest

from src.loading.database import get_database_engine
from src.loading.city_repository import upsert_city
from src.loading.weather_repository import insert_weather_measurements

import pandas as pd


@pytest.fixture
def db_engine():
    engine = get_database_engine()

    yield engine

    engine.dispose()


def test_database_connection(db_engine):
    with db_engine.connect() as connection:
        result = connection.exec_driver_sql(
            "SELECT 1"
        ).scalar_one()

    assert result == 1


def test_city_upsert(db_engine):
    city = {
        "name": "Integration Test City",
        "latitude": -30.0000,
        "longitude": 25.0000,
    }

    with db_engine.begin() as connection:
        first_id = upsert_city(connection, city)

    with db_engine.begin() as connection:
        second_id = upsert_city(connection, city)

    assert first_id == second_id

    # Remove the test city after verification.
    with db_engine.begin() as connection:
        connection.exec_driver_sql(
            "DELETE FROM cities WHERE city_id = %s",
            (first_id,)
        )


def test_weather_measurement_insert(db_engine):
    city = {
        "name": "Weather Integration Test City",
        "latitude": -31.0000,
        "longitude": 26.0000,
    }

    sample_data = pd.DataFrame([
        {
            "measured_at": pd.Timestamp(
                "2026-12-01T10:00:00Z"
            ),
            "temperature_c": 25.5,
            "relative_humidity": 60,
            "wind_speed_kmh": 15.0,
            "precipitation_mm": 0.0,
            "weather_code": 1,
        }
    ])

    with db_engine.begin() as connection:
        city_id = upsert_city(connection, city)

        inserted_count = insert_weather_measurements(
            connection,
            sample_data,
            city_id
        )

        assert inserted_count == 1

        result = connection.exec_driver_sql(
            """
            SELECT temperature_c
            FROM weather_measurements
            WHERE city_id = %s
              AND measured_at = %s
            """,
            (
                city_id,
                sample_data.iloc[0]["measured_at"].to_pydatetime()
            )
        ).scalar_one()

        assert float(result) == 25.5

        # Clean up test records.
        connection.exec_driver_sql(
            "DELETE FROM weather_measurements WHERE city_id = %s",
            (city_id,)
        )
        connection.exec_driver_sql(
            "DELETE FROM cities WHERE city_id = %s",
            (city_id,)
        )


def test_duplicate_weather_measurement_updates_existing_record(db_engine):
    city = {
        "name": "Duplicate Test City",
        "latitude": -32.0000,
        "longitude": 27.0000,
    }

    measured_at = pd.Timestamp("2026-12-01T10:00:00Z")

    first_data = pd.DataFrame([{
        "measured_at": measured_at,
        "temperature_c": 20.0,
        "relative_humidity": 60,
        "wind_speed_kmh": 10.0,
        "precipitation_mm": 0.0,
        "weather_code": 1,
    }])

    updated_data = pd.DataFrame([{
        "measured_at": measured_at,
        "temperature_c": 25.0,
        "relative_humidity": 55,
        "wind_speed_kmh": 12.0,
        "precipitation_mm": 0.2,
        "weather_code": 2,
    }])

    with db_engine.begin() as connection:
        city_id = upsert_city(connection, city)

        insert_weather_measurements(
            connection, first_data, city_id
        )

        insert_weather_measurements(
            connection, updated_data, city_id
        )

        result = connection.exec_driver_sql(
            """
            SELECT temperature_c
            FROM weather_measurements
            WHERE city_id = %s
              AND measured_at = %s
            """,
            (city_id, measured_at.to_pydatetime())
        ).scalar_one()

        assert float(result) == 25.0

        connection.exec_driver_sql(
            "DELETE FROM weather_measurements WHERE city_id = %s",
            (city_id,)
        )
        connection.exec_driver_sql(
            "DELETE FROM cities WHERE city_id = %s",
            (city_id,)
        )
