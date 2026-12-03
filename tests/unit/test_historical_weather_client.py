
import pytest

from src.extraction.historical_weather_client import (
    validate_date_range,
)


def test_valid_date_range():
    validate_date_range("2020-01-01", "2025-12-31")


def test_invalid_date_format():
    with pytest.raises(ValueError):
        validate_date_range("01-01-2020", "2025-12-31")


def test_start_date_after_end_date():
    with pytest.raises(ValueError):
        validate_date_range("2025-12-31", "2020-01-01")
