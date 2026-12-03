
import argparse
from datetime import date, timedelta

from src.extraction.cities import CITIES
from src.extraction.historical_weather_client import (
    validate_date_range,
)
from src.loading.database import get_database_engine
from src.services.historical_backfill import backfill_city
from src.utils.logger import get_logger


logger = get_logger("historical_backfill")


def generate_monthly_ranges(start_date, end_date):
    """
    Split an inclusive date range into monthly batches.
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
            next_month = date(
                current.year,
                current.month + 1,
                1,
            )

        batch_end = min(end, next_month - timedelta(days=1))

        ranges.append((
            current.isoformat(),
            batch_end.isoformat(),
        ))

        current = batch_end + timedelta(days=1)

    return ranges


def run_backfill(start_date, end_date):
    """
    Run historical backfill for all configured cities
    using monthly API requests.
    """

    monthly_ranges = generate_monthly_ranges(
        start_date,
        end_date,
    )

    engine = get_database_engine()

    successful_batches = 0
    failed_batches = 0
    total_records_loaded = 0

    logger.info("=" * 60)
    logger.info("HISTORICAL WEATHER BACKFILL")
    logger.info("Start date: %s", start_date)
    logger.info("End date: %s", end_date)
    logger.info("Cities: %s", len(CITIES))
    logger.info("Monthly batches per city: %s", len(monthly_ranges))
    logger.info(
        "Total planned batches: %s",
        len(CITIES) * len(monthly_ranges),
    )
    logger.info("=" * 60)

    try:
        for city in CITIES:
            logger.info("Processing city: %s", city["name"])

            for batch_start, batch_end in monthly_ranges:
                logger.info(
                    "Processing %s: %s to %s",
                    city["name"],
                    batch_start,
                    batch_end,
                )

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
                        "Batch completed: %s records loaded",
                        records_loaded,
                    )

                except Exception:
                    failed_batches += 1

                    logger.exception(
                        "Batch failed for %s: %s to %s",
                        city["name"],
                        batch_start,
                        batch_end,
                    )

    finally:
        engine.dispose()

    logger.info("=" * 60)
    logger.info("BACKFILL SUMMARY")
    logger.info("Successful batches: %s", successful_batches)
    logger.info("Failed batches: %s", failed_batches)
    logger.info("Total records loaded: %s", total_records_loaded)
    logger.info("=" * 60)

    return 1 if failed_batches > 0 else 0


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
