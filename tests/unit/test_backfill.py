
import pytest

from src.backfill import generate_monthly_ranges


def test_generate_monthly_ranges():
    result = generate_monthly_ranges(
        "2020-01-15",
        "2020-03-10",
    )

    assert result == [
        ("2020-01-15", "2020-01-31"),
        ("2020-02-01", "2020-02-29"),
        ("2020-03-01", "2020-03-10"),
    ]


def test_generate_single_month_range():
    result = generate_monthly_ranges(
        "2020-05-01",
        "2020-05-31",
    )

    assert result == [
        ("2020-05-01", "2020-05-31"),
    ]


def test_invalid_date_range():
    with pytest.raises(ValueError):
        generate_monthly_ranges(
            "2025-12-31",
            "2020-01-01",
        )
