
from src.extraction.cities import CITIES
from src.extraction.weather_client import fetch_weather
from src.transformation.transform import transform_weather
from src.validation.weather_validator import validate_weather_data

from src.loading.database import get_database_engine
from src.loading.city_repository import upsert_city
from src.loading.weather_repository import insert_weather_measurements
from src.loading.ingestion_repository import (
    start_ingestion,
    finish_ingestion,
)

from src.utils.logger import get_logger


logger = get_logger("weather_pipeline")
SOURCE = "Open-Meteo API"


def run_pipeline():
    engine = get_database_engine()

    logger.info("=" * 55)
    logger.info("SOUTH AFRICA WEATHER DATA PIPELINE")
    logger.info("=" * 55)

    try:
        for city in CITIES:
            logger.info("Processing city: %s", city["name"])

            city_id = None
            ingestion_id = None
            records_loaded = 0

            try:
                # Register city and create ingestion record.
                with engine.begin() as connection:
                    city_id = upsert_city(connection, city)

                    ingestion_id = start_ingestion(
                        connection,
                        SOURCE,
                        city_id,
                    )

                # Extract
                raw_data = fetch_weather(city)
                logger.info("Extraction successful: %s", city["name"])

                # Transform
                df = transform_weather(raw_data, city)
                logger.info(
                    "Transformation successful: %s records",
                    len(df),
                )

                # Validate
                validate_weather_data(df)
                logger.info("Data quality validation successful")

                # Load and mark ingestion successful atomically.
                with engine.begin() as connection:
                    records_loaded = insert_weather_measurements(
                        connection,
                        df,
                        city_id,
                    )

                    finish_ingestion(
                        connection,
                        ingestion_id,
                        "SUCCESS",
                        records_loaded,
                    )

                logger.info(
                    "Loading successful: %s records",
                    records_loaded,
                )

            except Exception as error:
                logger.exception(
                    "Pipeline failed for %s",
                    city["name"],
                )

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
                        logger.exception(
                            "Could not update ingestion failure status"
                        )

    finally:
        engine.dispose()

    logger.info("Pipeline execution completed.")


if __name__ == "__main__":
    run_pipeline()
