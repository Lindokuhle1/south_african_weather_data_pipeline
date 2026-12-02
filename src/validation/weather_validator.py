
import pandas as pd


REQUIRED_COLUMNS = [
    "measured_at",
    "temperature_c",
    "relative_humidity",
    "wind_speed_kmh",
    "precipitation_mm",
    "weather_code",
    "city",
]


def validate_weather_data(df: pd.DataFrame) -> None:
    """Validate transformed weather measurements."""

    if df.empty:
        raise ValueError("Weather dataset is empty")

    missing_columns = set(REQUIRED_COLUMNS) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    if df["measured_at"].isna().any():
        raise ValueError("Missing measurement timestamps")

    if df["city"].isna().any():
        raise ValueError("Missing city names")

    temperature = df["temperature_c"].dropna()

    if temperature.lt(-90).any() or temperature.gt(60).any():
        raise ValueError("Temperature outside acceptable range")

    humidity = df["relative_humidity"].dropna()

    if humidity.lt(0).any() or humidity.gt(100).any():
        raise ValueError("Relative humidity outside 0-100 range")

    if df["wind_speed_kmh"].dropna().lt(0).any():
        raise ValueError("Negative wind speed detected")

    if df["precipitation_mm"].dropna().lt(0).any():
        raise ValueError("Negative precipitation detected")

    if df.duplicated(subset=["city", "measured_at"]).any():
        raise ValueError("Duplicate city measurement timestamps detected")
