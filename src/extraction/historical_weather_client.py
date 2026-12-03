
from datetime import datetime

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from src.extraction.weather_client import WEATHER_VARIABLES


ARCHIVE_BASE_URL = "https://archive-api.open-meteo.com/v1/archive"


def create_http_session():
    """
    Create an HTTP session with retry handling.
    """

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


def validate_date_range(start_date, end_date):
    """
    Validate historical extraction dates.
    """

    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
    except ValueError as error:
        raise ValueError(
            "Dates must use YYYY-MM-DD format"
        ) from error

    if start > end:
        raise ValueError(
            "Start date cannot be after end date"
        )


def fetch_historical_weather(city, start_date, end_date):
    """
    Extract historical hourly weather data for a city.
    """

    validate_date_range(start_date, end_date)

    params = {
        "latitude": city["latitude"],
        "longitude": city["longitude"],
        "start_date": start_date,
        "end_date": end_date,
        "hourly": ",".join(WEATHER_VARIABLES),
        "timezone": "UTC",
    }

    try:
        with create_http_session() as session:
            response = session.get(
                ARCHIVE_BASE_URL,
                params=params,
                timeout=60,
            )

            response.raise_for_status()
            data = response.json()

        if "hourly" not in data:
            raise ValueError(
                f"Historical API returned no hourly data "
                f"for {city['name']}"
            )

        return data

    except requests.exceptions.RequestException as error:
        raise RuntimeError(
            f"Historical extraction failed for "
            f"{city['name']}: {error}"
        ) from error


from datetime import datetime

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from src.extraction.weather_client import WEATHER_VARIABLES


ARCHIVE_BASE_URL = "https://archive-api.open-meteo.com/v1/archive"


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


def validate_date_range(start_date, end_date):
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
    except ValueError as error:
        raise ValueError(
            "Dates must use YYYY-MM-DD format"
        ) from error

    if start > end:
        raise ValueError(
            "Start date cannot be after end date"
        )


def fetch_historical_weather(city, start_date, end_date):
    validate_date_range(start_date, end_date)

    params = {
        "latitude": city["latitude"],
        "longitude": city["longitude"],
        "start_date": start_date,
        "end_date": end_date,
        "hourly": ",".join(WEATHER_VARIABLES),
        "timezone": "UTC",
    }

    try:
        with create_http_session() as session:
            response = session.get(
                ARCHIVE_BASE_URL,
                params=params,
                timeout=60,
            )

            response.raise_for_status()
            data = response.json()

        if "hourly" not in data:
            raise ValueError(
                f"Historical API returned no hourly data "
                f"for {city['name']}"
            )

        return data

    except requests.exceptions.RequestException as error:
        raise RuntimeError(
            f"Historical extraction failed for "
            f"{city['name']}: {error}"
        ) from error
