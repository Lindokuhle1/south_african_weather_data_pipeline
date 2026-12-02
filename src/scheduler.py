
import time

from apscheduler.schedulers.blocking import BlockingScheduler

from src.main import run_pipeline
from src.utils.logger import get_logger


logger = get_logger("weather_scheduler")

scheduler = BlockingScheduler(timezone="Africa/Johannesburg")


def scheduled_pipeline():
    logger.info("Starting scheduled weather pipeline")

    try:
        exit_code = run_pipeline()

        if exit_code == 0:
            logger.info("Scheduled pipeline completed successfully")
        else:
            logger.error(
                "Scheduled pipeline completed with failures. Exit code: %s",
                exit_code,
            )

    except Exception:
        logger.exception("Unexpected scheduled pipeline error")


def start_scheduler():
    scheduler.add_job(
        scheduled_pipeline,
        trigger="cron",
        hour=6,
        minute=0,
        id="daily_weather_ingestion",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        misfire_grace_time=3600,
    )

    logger.info("Weather scheduler started")
    logger.info("Next scheduled run: 06:00 Africa/Johannesburg")

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Weather scheduler stopped")
        scheduler.shutdown()


if __name__ == "__main__":
    start_scheduler()
