
import pandas as pd
from sqlalchemy import text

from src.loading.database import get_database_engine


def execute_query(query, params=None):
    """Execute a SQL query and return the result as a DataFrame."""
    engine = get_database_engine()

    try:
        with engine.connect() as connection:
            return pd.read_sql(
                text(query),
                connection,
                params=params or {},
            )
    finally:
        engine.dispose()


def _build_query_params(
    start_date=None,
    end_date=None,
    city=None,
    allowed_city_ids=None,
    is_super_admin=False,
):
    """
    Build common query parameters.

    Only super admins can bypass city-level restrictions.
    An empty allowed_city_ids list grants no access.
    """
    return {
        "start_date": start_date,
        "end_date": end_date,
        "city": city,
        "allowed_city_ids": list(allowed_city_ids or []),
        "is_super_admin": is_super_admin,
    }


def get_weather_summary(
    start_date=None,
    end_date=None,
    city=None,
    allowed_city_ids=None,
    is_super_admin=False,
):
    """Return weather summaries for permitted cities."""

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
            :is_super_admin IS TRUE
            OR c.city_id = ANY(CAST(:allowed_city_ids AS INTEGER[]))
        )
          AND (
            CAST(:city AS VARCHAR) IS NULL
            OR c.city_name = CAST(:city AS VARCHAR)
        )
        GROUP BY c.city_name
        ORDER BY c.city_name;
    """

    return execute_query(
        query,
        _build_query_params(
            start_date,
            end_date,
            city,
            allowed_city_ids,
            is_super_admin,
        ),
    )


def get_weather_timeseries(
    start_date=None,
    end_date=None,
    city=None,
    allowed_city_ids=None,
    is_super_admin=False,
):
    """Return weather time-series for permitted cities."""

    query = """
        SELECT
            c.city_name,
            w.measured_at,
            w.temperature_c,
            w.relative_humidity,
            w.wind_speed_kmh,
            w.precipitation_mm
        FROM weather_measurements w
        JOIN cities c ON c.city_id = w.city_id
        WHERE (
            :is_super_admin IS TRUE
            OR c.city_id = ANY(CAST(:allowed_city_ids AS INTEGER[]))
        )
          AND (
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

    return execute_query(
        query,
        _build_query_params(
            start_date,
            end_date,
            city,
            allowed_city_ids,
            is_super_admin,
        ),
    )


def get_daily_weather_trends(
    start_date=None,
    end_date=None,
    city=None,
    allowed_city_ids=None,
    is_super_admin=False,
):
    """Return daily average weather measurements."""

    query = """
        SELECT
            c.city_name,
            DATE_TRUNC('day', w.measured_at) AS measured_date,
            ROUND(AVG(w.temperature_c)::numeric, 2) AS avg_temperature,
            ROUND(AVG(w.relative_humidity)::numeric, 2) AS avg_humidity,
            ROUND(AVG(w.wind_speed_kmh)::numeric, 2) AS avg_wind_speed,
            ROUND(SUM(w.precipitation_mm)::numeric, 2) AS total_precipitation
        FROM weather_measurements w
        JOIN cities c ON c.city_id = w.city_id
        WHERE (
            :is_super_admin IS TRUE
            OR c.city_id = ANY(CAST(:allowed_city_ids AS INTEGER[]))
        )
          AND (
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
        GROUP BY c.city_name, DATE_TRUNC('day', w.measured_at)
        ORDER BY measured_date;
    """

    return execute_query(
        query,
        _build_query_params(
            start_date,
            end_date,
            city,
            allowed_city_ids,
            is_super_admin,
        ),
    )


def get_city_comparison(
    start_date=None,
    end_date=None,
    city=None,
    allowed_city_ids=None,
    is_super_admin=False,
):
    """Compare weather conditions across permitted cities."""

    query = """
        SELECT
            c.city_name,
            COUNT(w.city_id) AS total_records,
            ROUND(AVG(w.temperature_c)::numeric, 2) AS avg_temperature,
            ROUND(AVG(w.relative_humidity)::numeric, 2) AS avg_humidity,
            ROUND(AVG(w.wind_speed_kmh)::numeric, 2) AS avg_wind_speed,
            ROUND(SUM(w.precipitation_mm)::numeric, 2) AS total_precipitation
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
            :is_super_admin IS TRUE
            OR c.city_id = ANY(CAST(:allowed_city_ids AS INTEGER[]))
        )
          AND (
            CAST(:city AS VARCHAR) IS NULL
            OR c.city_name = CAST(:city AS VARCHAR)
        )
        GROUP BY c.city_name
        ORDER BY avg_temperature DESC NULLS LAST;
    """

    return execute_query(
        query,
        _build_query_params(
            start_date,
            end_date,
            city,
            allowed_city_ids,
            is_super_admin,
        ),
    )


def get_precipitation_analysis(
    start_date=None,
    end_date=None,
    city=None,
    allowed_city_ids=None,
    is_super_admin=False,
):
    """Return daily precipitation totals for permitted cities."""

    query = """
        SELECT
            c.city_name,
            DATE_TRUNC('day', w.measured_at) AS measured_date,
            ROUND(SUM(w.precipitation_mm)::numeric, 2)
                AS daily_precipitation
        FROM weather_measurements w
        JOIN cities c ON c.city_id = w.city_id
        WHERE (
            :is_super_admin IS TRUE
            OR c.city_id = ANY(CAST(:allowed_city_ids AS INTEGER[]))
        )
          AND (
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
        GROUP BY c.city_name, DATE_TRUNC('day', w.measured_at)
        ORDER BY measured_date;
    """

    return execute_query(
        query,
        _build_query_params(
            start_date,
            end_date,
            city,
            allowed_city_ids,
            is_super_admin,
        ),
    )


def get_ingestion_status(
    allowed_city_ids=None,
    is_super_admin=False,
):
    """
    Summarise ingestion outcomes for permitted cities.

    Restricted users cannot see ingestion records with NULL city IDs.
    """

    query = """
        SELECT
            status,
            COUNT(*) AS total_batches,
            COALESCE(SUM(records_extracted), 0) AS total_records
        FROM ingestion_logs
        WHERE (
            :is_super_admin IS TRUE
            OR (
                city_id IS NOT NULL
                AND city_id = ANY(CAST(:allowed_city_ids AS INTEGER[]))
            )
        )
        GROUP BY status
        ORDER BY status;
    """

    return execute_query(
        query,
        {
            "allowed_city_ids": list(allowed_city_ids or []),
            "is_super_admin": is_super_admin,
        },
    )


def get_data_quality_summary(
    allowed_city_ids=None,
    is_super_admin=False,
):
    """Identify missing or invalid measurements in permitted cities."""

    query = """
        SELECT
            COUNT(*) AS total_records,
            COUNT(*) FILTER (
                WHERE w.temperature_c IS NULL
            ) AS missing_temperature,
            COUNT(*) FILTER (
                WHERE w.relative_humidity IS NULL
            ) AS missing_humidity,
            COUNT(*) FILTER (
                WHERE w.wind_speed_kmh IS NULL
            ) AS missing_wind_speed,
            COUNT(*) FILTER (
                WHERE w.precipitation_mm IS NULL
            ) AS missing_precipitation,
            COUNT(*) FILTER (
                WHERE w.temperature_c < -90 OR w.temperature_c > 60
            ) AS invalid_temperature,
            COUNT(*) FILTER (
                WHERE w.relative_humidity < 0
                    OR w.relative_humidity > 100
            ) AS invalid_humidity,
            COUNT(*) FILTER (
                WHERE w.wind_speed_kmh < 0
            ) AS invalid_wind_speed
        FROM weather_measurements w
        JOIN cities c ON c.city_id = w.city_id
        WHERE (
            :is_super_admin IS TRUE
            OR c.city_id = ANY(CAST(:allowed_city_ids AS INTEGER[]))
        );
    """

    return execute_query(
        query,
        {
            "allowed_city_ids": list(allowed_city_ids or []),
            "is_super_admin": is_super_admin,
        },
    )


def get_weather_measurements_paginated(
    start_date=None,
    end_date=None,
    city=None,
    page=1,
    page_size=100,
    allowed_city_ids=None,
    is_super_admin=False,
):
    """Retrieve a page of measurements for permitted cities."""

    if page < 1:
        raise ValueError("Page must be greater than or equal to 1.")

    if page_size < 1 or page_size > 1000:
        raise ValueError("Page size must be between 1 and 1000.")

    offset = (page - 1) * page_size

    query = """
        SELECT
            c.city_name,
            w.measured_at,
            w.temperature_c,
            w.relative_humidity,
            w.wind_speed_kmh,
            w.precipitation_mm
        FROM weather_measurements w
        JOIN cities c ON c.city_id = w.city_id
        WHERE (
            :is_super_admin IS TRUE
            OR c.city_id = ANY(CAST(:allowed_city_ids AS INTEGER[]))
        )
          AND (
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
        ORDER BY w.measured_at DESC, c.city_name
        LIMIT :page_size
        OFFSET :offset;
    """

    params = _build_query_params(
        start_date,
        end_date,
        city,
        allowed_city_ids,
        is_super_admin,
    )

    params.update({
        "page_size": page_size,
        "offset": offset,
    })

    return execute_query(query, params)


def get_weather_measurements_count(
    start_date=None,
    end_date=None,
    city=None,
    allowed_city_ids=None,
    is_super_admin=False,
):
    """Count measurements matching filters and city permissions."""

    query = """
        SELECT COUNT(*) AS total_records
        FROM weather_measurements w
        JOIN cities c ON c.city_id = w.city_id
        WHERE (
            :is_super_admin IS TRUE
            OR c.city_id = ANY(CAST(:allowed_city_ids AS INTEGER[]))
        )
          AND (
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
        );
    """

    return execute_query(
        query,
        _build_query_params(
            start_date,
            end_date,
            city,
            allowed_city_ids,
            is_super_admin,
        ),
    )


def get_weather_aggregated(
    start_date=None,
    end_date=None,
    city=None,
    interval="day",
    allowed_city_ids=None,
    is_super_admin=False,
):
    """Retrieve aggregated measurements for permitted cities."""

    allowed_intervals = {
        "hour": "hour",
        "day": "day",
        "week": "week",
        "month": "month",
    }

    if interval not in allowed_intervals:
        raise ValueError(
            "Interval must be hour, day, week or month."
        )

    date_interval = allowed_intervals[interval]

    query = f"""
        SELECT
            c.city_name,
            DATE_TRUNC('{date_interval}', w.measured_at)
                AS measured_period,
            ROUND(AVG(w.temperature_c)::numeric, 2)
                AS avg_temperature,
            ROUND(AVG(w.relative_humidity)::numeric, 2)
                AS avg_humidity,
            ROUND(AVG(w.wind_speed_kmh)::numeric, 2)
                AS avg_wind_speed,
            ROUND(SUM(w.precipitation_mm)::numeric, 2)
                AS total_precipitation,
            COUNT(*) AS total_measurements
        FROM weather_measurements w
        JOIN cities c ON c.city_id = w.city_id
        WHERE (
            :is_super_admin IS TRUE
            OR c.city_id = ANY(CAST(:allowed_city_ids AS INTEGER[]))
        )
          AND (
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
        GROUP BY
            c.city_name,
            DATE_TRUNC('{date_interval}', w.measured_at)
        ORDER BY measured_period;
    """

    return execute_query(
        query,
        _build_query_params(
            start_date,
            end_date,
            city,
            allowed_city_ids,
            is_super_admin,
        ),
    )


def get_weather_date_range(
    allowed_city_ids=None,
    is_super_admin=False,
):
    """Return the available date range for permitted cities."""

    query = """
        SELECT
            MIN(w.measured_at) AS min_date,
            MAX(w.measured_at) AS max_date
        FROM weather_measurements w
        JOIN cities c ON c.city_id = w.city_id
        WHERE (
            :is_super_admin IS TRUE
            OR c.city_id = ANY(CAST(:allowed_city_ids AS INTEGER[]))
        );
    """

    return execute_query(
        query,
        {
            "allowed_city_ids": list(allowed_city_ids or []),
            "is_super_admin": is_super_admin,
        },
    )

def test_weather_query_denies_user_with_no_assigned_cities(
    mock_query_execution,
):
    mock_query_execution.return_value = pd.DataFrame()

    result = queries.get_weather_timeseries(
        allowed_city_ids=[],
        is_super_admin=False,
    )

    assert result.empty

    _, params = mock_query_execution.call_args.args

    assert params["allowed_city_ids"] == []
    assert params["is_super_admin"] is False

    sql = str(mock_query_execution.call_args.args[0])

    assert "c.city_id = ANY(CAST(:allowed_city_ids AS INTEGER[]))" in sql


def test_weather_query_restricts_user_to_assigned_cities(
    mock_query_execution,
):
    mock_query_execution.return_value = pd.DataFrame()

    assigned_city_ids = [1, 3]

    queries.get_weather_timeseries(
        allowed_city_ids=assigned_city_ids,
        is_super_admin=False,
    )

    _, params = mock_query_execution.call_args.args

    assert params["allowed_city_ids"] == [1, 3]
    assert params["is_super_admin"] is False


def test_weather_query_allows_super_admin_access(
    mock_query_execution,
):
    mock_query_execution.return_value = pd.DataFrame()

    queries.get_weather_timeseries(
        allowed_city_ids=[],
        is_super_admin=True,
    )

    _, params = mock_query_execution.call_args.args

    assert params["allowed_city_ids"] == []
    assert params["is_super_admin"] is True
