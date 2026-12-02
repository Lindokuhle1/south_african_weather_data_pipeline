
import pandas as pd


def transform_weather(raw_data, city):
    """
    Transform raw Open-Meteo JSON into a structured DataFrame.
    """

    hourly = raw_data.get("hourly")

    if not hourly:
        raise ValueError("Missing hourly weather data")

    df = pd.DataFrame(hourly)

    required_columns = [
        "time",
        "temperature_2m",
        "relative_humidity_2m",
        "wind_speed_10m",
        "precipitation",
        "weather_code"
    ]

    missing_columns = set(required_columns) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    df = df[required_columns].copy()

    df["city"] = city["name"]

    df.rename(
        columns={
            "time": "measured_at",
            "temperature_2m": "temperature_c",
            "relative_humidity_2m": "relative_humidity",
            "wind_speed_10m": "wind_speed_kmh",
            "precipitation": "precipitation_mm"
        },
        inplace=True
    )

    df["measured_at"] = pd.to_datetime(
        df["measured_at"],
        utc=True,
        errors="coerce"
    )

    numeric_columns = [
        "temperature_c",
        "relative_humidity",
        "wind_speed_kmh",
        "precipitation_mm",
        "weather_code"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    df.dropna(
        subset=["measured_at"],
        inplace=True
    )

    df.drop_duplicates(
        subset=["city", "measured_at"],
        inplace=True
    )

    df.reset_index(drop=True, inplace=True)

    return df
