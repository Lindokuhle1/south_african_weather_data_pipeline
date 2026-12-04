
import pandas as pd

from dashboard.exports import (
    export_weather_csv,
    export_city_summary_csv,
)


def test_export_weather_csv():
    data = pd.DataFrame({
        "city_name": ["Cape Town"],
        "measured_at": pd.to_datetime(
            ["2026-01-01 10:00:00"],
            utc=True,
        ),
        "temperature_c": [24.5],
    })

    result = export_weather_csv(data)

    assert isinstance(result, bytes)
    assert b"Cape Town" in result
    assert b"24.5" in result
    assert b"measured_at" in result


def test_export_weather_csv_empty_dataframe():
    data = pd.DataFrame()

    result = export_weather_csv(data)

    assert result == b""


def test_export_city_summary_csv():
    data = pd.DataFrame({
        "city_name": ["Cape Town", "Durban"],
        "avg_temperature": [22.5, 25.0],
    })

    result = export_city_summary_csv(data)

    assert isinstance(result, bytes)
    assert b"Cape Town" in result
    assert b"Durban" in result


def test_export_city_summary_csv_empty_dataframe():
    data = pd.DataFrame()

    result = export_city_summary_csv(data)

    assert result == b""


def test_export_weather_csv_only_exports_provided_city_data():
    data = pd.DataFrame({
        "city_name": ["Cape Town"],
        "measured_at": pd.to_datetime(
            ["2026-01-01 10:00:00"],
            utc=True,
        ),
        "temperature_c": [24.5],
    })

    result = export_weather_csv(data)

    assert b"Cape Town" in result
    assert b"Durban" not in result


def test_export_city_summary_csv_only_exports_provided_city_data():
    data = pd.DataFrame({
        "city_name": ["Cape Town"],
        "avg_temperature": [22.5],
    })

    result = export_city_summary_csv(data)

    assert b"Cape Town" in result
    assert b"Durban" not in result