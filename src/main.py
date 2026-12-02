
from sqlalchemy import engine

from src.extraction.cities import CITIES
from src.extraction.weather_client import fetch_weather
from src.transformation.transform import transform_weather

from src.loading.database import get_database_engine
from src.loading.city_repository import upsert_city
from src.loading.weather_repository import insert_weather_measurements
from src.loading.ingestion_repository import log_ingestion
from src.validation.weather_validator import validate_weather_data

from src.utils.logger import get_logger


BASE_URL = "Open-Meteo API"

logger = get_logger("weather_pipeline")

def run_pipeline():

    engine = get_database_engine()

    print("=" * 55)
    print("SOUTH AFRICA WEATHER DATA PIPELINE")
    print("=" * 55)

    try:
        for city in CITIES:

            print(f"\nProcessing: {city['name']}")

            city_id = None
            records_loaded = 0

            try:
                # 1. Extract
                raw_data = fetch_weather(city)

                logger.info("Extraction successful")

                # 2. Transform
                df = transform_weather(raw_data, city)

                print(f"Transformation successful: {len(df)} records")
                validate_weather_data(df)
                print("Data quality validation successful")
                

                # 3. Load
                with engine.begin() as connection:

                    city_id = upsert_city(connection, city)

                    records_loaded = insert_weather_measurements(
                        connection,
                        df,
                        city_id
                    )

                    log_ingestion(
                        connection,
                        BASE_URL,
                        city_id,
                        "SUCCESS",
                        records_loaded
                    )

                print(f"Loading successful: {records_loaded} records")

            except Exception as error:

                print(f"ERROR processing {city['name']}: {error}")

                if city_id is not None:
                    try:
                        with engine.begin() as connection:
                            log_ingestion(
                                connection,
                                BASE_URL,
                                city_id,
                                "FAILED",
                                records_loaded,
                                str(error)
                            )
                    except Exception as logging_error:
                        print(f"Logging failed: {logging_error}")

    finally:
        engine.dispose()

    print("\nPipeline execution completed.")


if __name__ == "__main__":
    run_pipeline()
