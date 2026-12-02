
import os

from dotenv import load_dotenv
from apscheduler.schedulers.blocking import BlockingScheduler

from src.main import run_pipeline
from src.utils.logger import get_logger


load_dotenv()

logger = get_logger("weather_scheduler")

TIMEZONE = os.getenv(
    "SCHEDULER_TIMEZONE",
    "Africa/Johannesburg"
)

HOUR = int(os.getenv("SCHEDULER_HOUR", "6"))
MINUTE = int(os.getenv("SCHEDULER_MINUTE", "0"))

if not 0 <= HOUR <= 23:
    raise ValueError("SCHEDULER_HOUR must be between 0 and 23")

if not 0 <= MINUTE <= 59:
    raise ValueError("SCHEDULER_MINUTE must be between 0 and 59")


scheduler = BlockingScheduler(timezone=TIMEZONE)


def scheduled_pipeline():
    logger.info("Starting scheduled weather pipeline")

    try:
        exit_code = run_pipeline()

        if exit_code == 0:
            logger.info("Scheduled pipeline completed successfully")
        else:
            logger.error(
                "Scheduled pipeline failed with exit code: %s",
                exit_code,
            )

    except Exception:
        logger.exception("Unexpected scheduled pipeline error")


def start_scheduler():
    scheduler.add_job(
        scheduled_pipeline,
        trigger="cron",
        hour=HOUR,
        minute=MINUTE,
        id="daily_weather_ingestion",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        misfire_grace_time=3600,
    )

    logger.info("Weather scheduler started")
    logger.info("Timezone: %s", TIMEZONE)
    logger.info("Scheduled execution: %02d:%02d", HOUR, MINUTE)

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Weather scheduler stopped")
        scheduler.shutdown()


if __name__ == "__main__":
    start_scheduler()
