
from src.extraction.historical_weather_client import (
    fetch_historical_weather,
)
from src.transformation.transform import transform_weather
from src.validation.weather_validator import validate_weather_data

from src.loading.city_repository import upsert_city
from src.loading.weather_repository import (
    insert_weather_measurements,
)
from src.loading.ingestion_repository import (
    start_ingestion,
    finish_ingestion,
)

SOURCE = "Open-Meteo Historical Archive API"


def backfill_city(engine, city, start_date, end_date):
    """
    Backfill historical weather data for one city.

    Returns the number of records loaded.
    """

    city_id = None
    ingestion_id = None
    records_loaded = 0

    try:
        # Step 1: Register the city and start ingestion tracking.
        with engine.begin() as connection:
            city_id = upsert_city(connection, city)

            ingestion_id = start_ingestion(
                connection,
                SOURCE,
                city_id,
            )

        # Step 2: Extract historical weather data.
        raw_data = fetch_historical_weather(
            city,
            start_date,
            end_date,
        )

        # Step 3: Transform the raw API response.
        dataframe = transform_weather(raw_data, city)

        # Step 4: Validate the transformed data.
        validate_weather_data(dataframe)

        # Step 5: Load measurements and complete ingestion.
        with engine.begin() as connection:
            records_loaded = insert_weather_measurements(
                connection,
                dataframe,
                city_id,
            )

            finish_ingestion(
                connection,
                ingestion_id,
                "SUCCESS",
                records_loaded,
            )

        return records_loaded

    except Exception as error:
        # Record the failed ingestion without hiding the original error.
        if ingestion_id is not None:
            try:
                with engine.begin() as connection:
                    finish_ingestion(
                        connection,
                        ingestion_id,
                        "FAILED",
                        records_loaded,
                        str(error),
                    )
            except Exception:
                # Preserve the original exception.
                pass

        raise
