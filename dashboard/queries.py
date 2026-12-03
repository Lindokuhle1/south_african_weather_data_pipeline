
import pandas as pd
from sqlalchemy import text

from src.loading.database import get_database_engine


def get_weather_summary(start_date=None, end_date=None, city=None):
    query = """
        SELECT
            c.city_name,
            COUNT(w.city_id) AS total_records,
            ROUND(AVG(w.temperature_c)::numeric, 2) AS avg_temperature,
            ROUND(AVG(w.relative_humidity)::numeric, 2) AS avg_humidity,
            ROUND(AVG(w.wind_speed_kmh)::numeric, 2) AS avg_wind_speed,
            ROUND(COALESCE(SUM(w.precipitation_mm), 0)::numeric, 2)
                AS total_precipitation
        FROM cities c
        LEFT JOIN weather_measurements w
            ON c.city_id = w.city_id
            AND (
                CAST(:start_date AS TIMESTAMPTZ) IS NULL
                OR w.measured_at >= CAST(:start_date AS TIMESTAMPTZ)
            )
            AND (
                CAST(:end_date AS TIMESTAMPTZ) IS NULL
                OR w.measured_at < CAST(:end_date AS TIMESTAMPTZ)
            )
        WHERE (
            CAST(:city AS VARCHAR) IS NULL
            OR c.city_name = CAST(:city AS VARCHAR)
        )
        GROUP BY c.city_name
        ORDER BY c.city_name;
    """

    params = {
        "start_date": start_date,
        "end_date": end_date,
        "city": city,
    }

    engine = get_database_engine()

    try:
        with engine.connect() as connection:
            return pd.read_sql(
                text(query),
                connection,
                params=params,
            )
    finally:
        engine.dispose()


def get_weather_timeseries(start_date=None, end_date=None, city=None):
    query = """
        SELECT
            c.city_name,
            w.measured_at,
            w.temperature_c,
            w.relative_humidity,
            w.wind_speed_kmh,
            w.precipitation_mm
        FROM weather_measurements w
        JOIN cities c
            ON c.city_id = w.city_id
        WHERE (
            CAST(:start_date AS TIMESTAMPTZ) IS NULL
            OR w.measured_at >= CAST(:start_date AS TIMESTAMPTZ)
        )
          AND (
            CAST(:end_date AS TIMESTAMPTZ) IS NULL
            OR w.measured_at < CAST(:end_date AS TIMESTAMPTZ)
        )
          AND (
            CAST(:city AS VARCHAR) IS NULL
            OR c.city_name = CAST(:city AS VARCHAR)
        )
        ORDER BY w.measured_at;
    """

    params = {
        "start_date": start_date,
        "end_date": end_date,
        "city": city,
    }

    engine = get_database_engine()

    try:
        with engine.connect() as connection:
            return pd.read_sql(
                text(query),
                connection,
                params=params,
            )
    finally:
        engine.dispose()


def get_ingestion_status():
    query = """
        SELECT
            status,
            COUNT(*) AS total_batches,
            COALESCE(SUM(records_extracted), 0) AS total_records
        FROM ingestion_logs
        GROUP BY status
        ORDER BY status;
    """

    engine = get_database_engine()

    try:
        with engine.connect() as connection:
            return pd.read_sql(text(query), connection)
    finally:
        engine.dispose()
