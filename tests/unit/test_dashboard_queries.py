
import pandas as pd
import pytest

from unittest.mock import patch

from dashboard import queries


@pytest.fixture
def mock_query_execution():
    with patch("dashboard.queries.execute_query") as mock:
        yield mock


def test_get_weather_summary(mock_query_execution):
    expected = pd.DataFrame({
        "city_name": ["Cape Town"],
        "total_records": [100],
        "avg_temperature": [22.5],
        "avg_humidity": [65.0],
        "avg_wind_speed": [12.5],
        "total_precipitation": [20.5],
    })

    mock_query_execution.return_value = expected

    result = queries.get_weather_summary(
        start_date="2026-01-01",
        end_date="2026-01-31",
        city="Cape Town",
    )

    pd.testing.assert_frame_equal(result, expected)

    mock_query_execution.assert_called_once()


def test_get_weather_timeseries(mock_query_execution):
    expected = pd.DataFrame({
        "city_name": ["Cape Town"],
        "measured_at": pd.to_datetime(["2026-01-01 10:00:00"]),
        "temperature_c": [24.5],
        "relative_humidity": [60.0],
        "wind_speed_kmh": [10.0],
        "precipitation_mm": [0.0],
    })

    mock_query_execution.return_value = expected

    result = queries.get_weather_timeseries(city="Cape Town")

    pd.testing.assert_frame_equal(result, expected)


def test_get_daily_weather_trends(mock_query_execution):
    expected = pd.DataFrame({
        "city_name": ["Cape Town"],
        "measured_date": pd.to_datetime(["2026-01-01"]),
        "avg_temperature": [23.5],
        "avg_humidity": [65.0],
        "avg_wind_speed": [11.0],
        "total_precipitation": [5.0],
    })

    mock_query_execution.return_value = expected

    result = queries.get_daily_weather_trends()

    pd.testing.assert_frame_equal(result, expected)


def test_get_city_comparison(mock_query_execution):
    expected = pd.DataFrame({
        "city_name": ["Cape Town", "Durban"],
        "total_records": [100, 120],
        "avg_temperature": [22.5, 25.0],
        "avg_humidity": [65.0, 70.0],
        "avg_wind_speed": [12.0, 14.0],
        "total_precipitation": [20.0, 35.0],
    })

    mock_query_execution.return_value = expected

    result = queries.get_city_comparison()

    pd.testing.assert_frame_equal(result, expected)


def test_get_precipitation_analysis(mock_query_execution):
    expected = pd.DataFrame({
        "city_name": ["Cape Town"],
        "measured_date": pd.to_datetime(["2026-01-01"]),
        "daily_precipitation": [8.5],
    })

    mock_query_execution.return_value = expected

    result = queries.get_precipitation_analysis(city="Cape Town")

    pd.testing.assert_frame_equal(result, expected)


def test_get_ingestion_status(mock_query_execution):
    expected = pd.DataFrame({
        "status": ["SUCCESS"],
        "total_batches": [5],
        "total_records": [240],
    })

    mock_query_execution.return_value = expected

    result = queries.get_ingestion_status()

    pd.testing.assert_frame_equal(result, expected)


def test_get_data_quality_summary(mock_query_execution):
    expected = pd.DataFrame({
        "total_records": [100],
        "missing_temperature": [0],
        "missing_humidity": [1],
        "missing_wind_speed": [0],
        "missing_precipitation": [2],
        "invalid_temperature": [0],
        "invalid_humidity": [0],
        "invalid_wind_speed": [0],
    })

    mock_query_execution.return_value = expected

    result = queries.get_data_quality_summary()

    pd.testing.assert_frame_equal(result, expected)


def test_execute_query_returns_dataframe():
    expected = pd.DataFrame({"value": [1]})

    with patch("dashboard.queries.get_database_engine") as mock_engine_factory:
        mock_engine = mock_engine_factory.return_value
        mock_connection = mock_engine.connect.return_value.__enter__.return_value

        with patch(
            "dashboard.queries.pd.read_sql",
            return_value=expected,
        ) as mock_read_sql:
            result = queries.execute_query("SELECT 1")

    pd.testing.assert_frame_equal(result, expected)
    mock_read_sql.assert_called_once()
    mock_engine.dispose.assert_called_once()


def test_weather_query_denies_user_with_no_assigned_cities(
    mock_query_execution,
):
    mock_query_execution.return_value = pd.DataFrame()

    result = queries.get_weather_timeseries(
        allowed_city_ids=[],
        is_super_admin=False,
    )

    assert result.empty

    sql, params = mock_query_execution.call_args.args

    assert params["allowed_city_ids"] == []
    assert params["is_super_admin"] is False
    assert "c.city_id = ANY(CAST(:allowed_city_ids AS INTEGER[]))" in str(sql)


def test_weather_query_restricts_user_to_assigned_cities(
    mock_query_execution,
):
    mock_query_execution.return_value = pd.DataFrame()

    queries.get_weather_timeseries(
        allowed_city_ids=[1, 3],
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
