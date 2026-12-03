
import argparse
from datetime import date, timedelta

from src.extraction.cities import CITIES
from src.extraction.historical_weather_client import validate_date_range
from src.loading.database import get_database_engine
from src.services.historical_backfill import backfill_city
from src.utils.logger import get_logger


logger = get_logger("historical_backfill")


def generate_monthly_ranges(start_date, end_date):
    """
    Split a date range into calendar-month batches.

    Example:
    2020-01-15 to 2020-03-10 becomes:
    January 15-31
    February 1-29
    March 1-10
    """
    validate_date_range(start_date, end_date)

    start = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)

    ranges = []
    current = start

    while current <= end:
        if current.month == 12:
            next_month = date(current.year + 1, 1, 1)
        else:
            next_month = date(current.year, current.month + 1, 1)

        batch_end = min(end, next_month - timedelta(days=1))

        ranges.append(
            (current.isoformat(), batch_end.isoformat())
        )

        current = batch_end + timedelta(days=1)

    return ranges


def run_backfill(start_date, end_date, city_name=None):
    if city_name:
        selected_cities = [
            city for city in CITIES
            if city["name"].lower() == city_name.lower()
        ]

        if not selected_cities:
            valid_cities = ", ".join(
                city["name"] for city in CITIES
            )
            raise ValueError(
                f"Unknown city: {city_name}. "
                f"Available cities: {valid_cities}"
            )
    else:
        selected_cities = CITIES
    monthly_ranges = generate_monthly_ranges(
        start_date,
        end_date
    )

    engine = get_database_engine()

    successful_batches = 0
    failed_batches = 0
    total_records_loaded = 0

    logger.info("Starting historical weather backfill")
    logger.info("Date range: %s to %s", start_date, end_date)
    logger.info("Monthly batches: %s", len(monthly_ranges))
    logger.info("Cities: %s", len(selected_cities))

    try:
        for city in selected_cities:
            logger.info("Processing city: %s", city["name"])

            for batch_start, batch_end in monthly_ranges:
                try:
                    records_loaded = backfill_city(
                        engine=engine,
                        city=city,
                        start_date=batch_start,
                        end_date=batch_end,
                    )

                    successful_batches += 1
                    total_records_loaded += records_loaded

                    logger.info(
                        "SUCCESS | %s | %s to %s | %s records",
                        city["name"],
                        batch_start,
                        batch_end,
                        records_loaded,
                    )

                except Exception:
                    failed_batches += 1

                    logger.exception(
                        "FAILED | %s | %s to %s",
                        city["name"],
                        batch_start,
                        batch_end,
                    )

    finally:
        engine.dispose()

    logger.info("Historical backfill completed")
    logger.info("Successful batches: %s", successful_batches)
    logger.info("Failed batches: %s", failed_batches)
    logger.info("Total records loaded: %s", total_records_loaded)

    return 1 if failed_batches > 0 else 0


def main():
    parser = argparse.ArgumentParser(
        description="Historical weather data backfill"
    )

    parser.add_argument(
        "--start-date",
        required=True,
        help="Start date in YYYY-MM-DD format",
    )

    parser.add_argument(
        "--end-date",
        required=True,
        help="End date in YYYY-MM-DD format",
    )
    parser.add_argument(
    "--city",
    required=False,
    help="Optional city filter, e.g. Cape Town",
    )

    args = parser.parse_args()

    return run_backfill(
        start_date=args.start_date,
        end_date=args.end_date,
    )


if __name__ == "__main__":
    raise SystemExit(main())
