
import pandas as pd
import pytest

from src.transformation.transform import transform_weather
from pandas.api.types import is_datetime64_any_dtype


@pytest.fixture
def sample_city():
    return {
        "name": "Cape Town",
        "latitude": -33.9249,
        "longitude": 18.4241,
    }


@pytest.fixture
def sample_weather_data():
    return {
        "hourly": {
            "time": [
                "2026-12-01T10:00",
                "2026-12-01T11:00",
                "2026-12-01T12:00",
            ],
            "temperature_2m": [22.5, 23.0, 24.1],
            "relative_humidity_2m": [65, 60, 55],
            "wind_speed_10m": [12.0, 14.5, 10.0],
            "precipitation": [0.0, 0.0, 0.2],
            "weather_code": [1, 1, 2],
        }
    }


def test_transform_returns_dataframe(sample_weather_data, sample_city):
    df = transform_weather(sample_weather_data, sample_city)

    assert isinstance(df, pd.DataFrame)


def test_transform_returns_correct_number_of_records(
    sample_weather_data, sample_city
):
    df = transform_weather(sample_weather_data, sample_city)

    assert len(df) == 3


def test_transform_includes_expected_columns(
    sample_weather_data, sample_city
):
    df = transform_weather(sample_weather_data, sample_city)

    expected_columns = {
        "measured_at",
        "temperature_c",
        "relative_humidity",
        "wind_speed_kmh",
        "precipitation_mm",
        "weather_code",
        "city",
    }

    assert set(df.columns) == expected_columns


def test_transform_assigns_correct_city(sample_weather_data, sample_city):
    df = transform_weather(sample_weather_data, sample_city)

    assert (df["city"] == "Cape Town").all()



def test_transform_converts_timestamps_to_utc(
    sample_weather_data, sample_city
):
    df = transform_weather(sample_weather_data, sample_city)

    assert is_datetime64_any_dtype(df["measured_at"].dtype)
    assert str(df["measured_at"].dt.tz) == "UTC"



def test_transform_removes_duplicate_timestamps(
    sample_weather_data, sample_city
):
    sample_weather_data["hourly"]["time"].append(
        "2026-12-01T10:00"
    )

    for column in [
        "temperature_2m",
        "relative_humidity_2m",
        "wind_speed_10m",
        "precipitation",
        "weather_code",
    ]:
        sample_weather_data["hourly"][column].append(
            sample_weather_data["hourly"][column][0]
        )

    df = transform_weather(sample_weather_data, sample_city)

    assert len(df) == 3


def test_transform_rejects_missing_hourly_data(sample_city):
    with pytest.raises(ValueError, match="Missing hourly weather data"):
        transform_weather({}, sample_city)


def test_transform_rejects_missing_columns(sample_city):
    invalid_data = {
        "hourly": {
            "time": ["2026-12-01T10:00"],
            "temperature_2m": [22.5],
        }
    }

    with pytest.raises(ValueError, match="Missing columns"):
        transform_weather(invalid_data, sample_city)
