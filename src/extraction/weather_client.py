
import os

import requests
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

load_dotenv()

BASE_URL = os.getenv("OPEN_METEO_BASE_URL")

WEATHER_VARIABLES = [
    "temperature_2m",
    "relative_humidity_2m",
    "wind_speed_10m",
    "precipitation",
    "weather_code",
]


def create_http_session():
    retry_strategy = Retry(
        total=3,
        connect=3,
        read=3,
        status=3,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=frozenset(["GET"]),
        respect_retry_after_header=True,
    )

    adapter = HTTPAdapter(max_retries=retry_strategy)

    session = requests.Session()
    session.mount("https://", adapter)
    session.mount("http://", adapter)

    return session


def fetch_weather(city):
    if not BASE_URL:
        raise ValueError("Open-Meteo API URL is not configured")

    params = {
        "latitude": city["latitude"],
        "longitude": city["longitude"],
        "hourly": ",".join(WEATHER_VARIABLES),
        "past_days": 1,
        "forecast_days": 1,
        "timezone": "UTC",
    }

    try:
        with create_http_session() as session:
            response = session.get(
                BASE_URL,
                params=params,
                timeout=30,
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
