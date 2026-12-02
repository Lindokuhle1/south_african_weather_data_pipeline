
import os
import requests

from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("OPEN_METEO_BASE_URL")

WEATHER_VARIABLES = [
    "temperature_2m",
    "relative_humidity_2m",
    "wind_speed_10m",
    "precipitation",
    "weather_code"
]


def fetch_weather(city):
    """
    Extract hourly weather data for a given city.
    """

    if not BASE_URL:
        raise ValueError("Open-Meteo API URL is not configured")

    params = {
        "latitude": city["latitude"],
        "longitude": city["longitude"],
        "hourly": ",".join(WEATHER_VARIABLES),
        "past_days": 1,
        "forecast_days": 1,
        "timezone": "UTC"
    }

    try:
        response = requests.get(
            BASE_URL,
            params=params,
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        if "hourly" not in data:
            raise ValueError(
                f"Missing hourly data for {city['name']}"
            )

        return data

    except requests.exceptions.RequestException as error:
        raise RuntimeError(
            f"API extraction failed for {city['name']}: {error}"
        ) from error
