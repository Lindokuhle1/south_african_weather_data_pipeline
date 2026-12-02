
import pytest
from sqlalchemy import text

from src.loading.database import get_database_engine
from src.loading.city_repository import upsert_city
from src.loading.ingestion_repository import (
    start_ingestion,
    finish_ingestion,
)


@pytest.fixture
def db_engine():
    engine = get_database_engine()
    yield engine
    engine.dispose()


def test_ingestion_lifecycle_success(db_engine):
    city = {
        "name": "Ingestion Test City",
        "latitude": -30.0,
        "longitude": 25.0,
    }

    ingestion_id = None
    city_id = None

    try:
        with db_engine.begin() as connection:
            city_id = upsert_city(connection, city)

            ingestion_id = start_ingestion(
                connection,
                "Open-Meteo API",
                city_id,
            )

            running_status = connection.execute(
                text("""
                    SELECT status
                    FROM ingestion_logs
                    WHERE ingestion_id = :id
                """),
                {"id": ingestion_id},
            ).scalar_one()

            assert running_status == "RUNNING"

        with db_engine.begin() as connection:
            finish_ingestion(
                connection,
                ingestion_id,
                "SUCCESS",
                records_extracted=48,
            )

        with db_engine.connect() as connection:
            result = connection.execute(
                text("""
                    SELECT status, records_extracted,
                           completed_at, duration_seconds
                    FROM ingestion_logs
                    WHERE ingestion_id = :id
                """),
                {"id": ingestion_id},
            ).mappings().one()

        assert result["status"] == "SUCCESS"
        assert result["records_extracted"] == 48
        assert result["completed_at"] is not None
        assert result["duration_seconds"] is not None
        assert float(result["duration_seconds"]) >= 0

    finally:
        with db_engine.begin() as connection:
            if ingestion_id is not None:
                connection.execute(
                    text("""
                        DELETE FROM ingestion_logs
                        WHERE ingestion_id = :id
                    """),
                    {"id": ingestion_id},
                )

            if city_id is not None:
                connection.execute(
                    text("""
                        DELETE FROM cities
                        WHERE city_id = :id
                    """),
                    {"id": city_id},
                )


def test_ingestion_lifecycle_failure(db_engine):
    city = {
        "name": "Ingestion Failure Test City",
        "latitude": -31.0,
        "longitude": 26.0,
    }

    ingestion_id = None
    city_id = None

    try:
        with db_engine.begin() as connection:
            city_id = upsert_city(connection, city)

            ingestion_id = start_ingestion(
                connection,
                "Open-Meteo API",
                city_id,
            )

        with db_engine.begin() as connection:
            finish_ingestion(
                connection,
                ingestion_id,
                "FAILED",
                records_extracted=0,
                error_message="Simulated API failure",
            )

        with db_engine.connect() as connection:
            result = connection.execute(
                text("""
                    SELECT status, error_message, completed_at
                    FROM ingestion_logs
                    WHERE ingestion_id = :id
                """),
                {"id": ingestion_id},
            ).mappings().one()

        assert result["status"] == "FAILED"
        assert result["error_message"] == "Simulated API failure"
        assert result["completed_at"] is not None

    finally:
        with db_engine.begin() as connection:
            if ingestion_id is not None:
                connection.execute(
                    text("""
                        DELETE FROM ingestion_logs
                        WHERE ingestion_id = :id
                    """),
                    {"id": ingestion_id},
                )

            if city_id is not None:
                connection.execute(
                    text("""
                        DELETE FROM cities
                        WHERE city_id = :id
                    """),
                    {"id": city_id},
                )
