
import sys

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

    successful_cities = 0
    failed_cities = 0
    total_records_loaded = 0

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
                with engine.begin() as connection:
                    city_id = upsert_city(connection, city)
                    ingestion_id = start_ingestion(
                        connection, SOURCE, city_id
                    )

                raw_data = fetch_weather(city)

                df = transform_weather(raw_data, city)

                validate_weather_data(df)

                with engine.begin() as connection:
                    records_loaded = insert_weather_measurements(
                        connection, df, city_id
                    )

                    finish_ingestion(
                        connection,
                        ingestion_id,
                        "SUCCESS",
                        records_loaded,
                    )

                successful_cities += 1
                total_records_loaded += records_loaded

                logger.info(
                    "%s completed successfully: %s records",
                    city["name"],
                    records_loaded,
                )

            except Exception as error:
                failed_cities += 1

                logger.exception(
                    "Pipeline failed for city: %s",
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

    logger.info("=" * 55)
    logger.info("PIPELINE EXECUTION SUMMARY")
    logger.info("Successful cities: %s", successful_cities)
    logger.info("Failed cities: %s", failed_cities)
    logger.info("Total records loaded: %s", total_records_loaded)
    logger.info("=" * 55)

    if failed_cities > 0:
        logger.error("Pipeline completed with failures.")
        return 1

    logger.info("Pipeline completed successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(run_pipeline())
