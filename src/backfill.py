
import argparse

from src.extraction.cities import CITIES
from src.extraction.historical_weather_client import (
    validate_date_range,
)
from src.loading.database import get_database_engine
from src.services.historical_backfill import backfill_city
from src.utils.logger import get_logger


logger = get_logger("historical_backfill")


def run_backfill(start_date, end_date):
    """
    Run historical backfill for all configured cities.
    """

    validate_date_range(start_date, end_date)

    engine = get_database_engine()

    successful_cities = 0
    failed_cities = 0
    total_records_loaded = 0

    logger.info("=" * 60)
    logger.info("HISTORICAL WEATHER BACKFILL")
    logger.info("Start date: %s", start_date)
    logger.info("End date: %s", end_date)
    logger.info("Cities: %s", len(CITIES))
    logger.info("=" * 60)

    try:
        for city in CITIES:
            logger.info("Processing city: %s", city["name"])

            try:
                records_loaded = backfill_city(
                    engine=engine,
                    city=city,
                    start_date=start_date,
                    end_date=end_date,
                )

                successful_cities += 1
                total_records_loaded += records_loaded

                logger.info(
                    "%s completed: %s records loaded",
                    city["name"],
                    records_loaded,
                )

            except Exception:
                failed_cities += 1

                logger.exception(
                    "Backfill failed for city: %s",
                    city["name"],
                )

    finally:
        engine.dispose()

    logger.info("=" * 60)
    logger.info("BACKFILL SUMMARY")
    logger.info("Successful cities: %s", successful_cities)
    logger.info("Failed cities: %s", failed_cities)
    logger.info("Total records loaded: %s", total_records_loaded)
    logger.info("=" * 60)

    return 1 if failed_cities > 0 else 0


def main():
    parser = argparse.ArgumentParser(
        description="Historical South African weather backfill"
    )

    parser.add_argument(
        "--start-date",
        required=True,
        help="Historical start date (YYYY-MM-DD)",
    )

    parser.add_argument(
        "--end-date",
        required=True,
        help="Historical end date (YYYY-MM-DD)",
    )

    args = parser.parse_args()

    return run_backfill(
        start_date=args.start_date,
        end_date=args.end_date,
    )


if __name__ == "__main__":
    raise SystemExit(main())
