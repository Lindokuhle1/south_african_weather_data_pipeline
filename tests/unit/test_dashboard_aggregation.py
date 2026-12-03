
import pandas as pd
import pytest
from unittest.mock import patch

from dashboard.queries import get_weather_aggregated


@pytest.mark.parametrize(
    "interval",
    ["hour", "day", "week", "month"],
)
def test_supported_aggregation_intervals(interval):
    with patch(
        "dashboard.queries.execute_query",
        return_value=pd.DataFrame(),
    ) as mock_query:

        result = get_weather_aggregated(
            interval=interval,
        )

        assert isinstance(result, pd.DataFrame)
        mock_query.assert_called_once()


def test_invalid_aggregation_interval():
    with pytest.raises(ValueError):
        get_weather_aggregated(interval="year")


def test_aggregation_passes_filters():
    with patch(
        "dashboard.queries.execute_query",
        return_value=pd.DataFrame(),
    ) as mock_query:

        get_weather_aggregated(
            start_date="2026-01-01",
            end_date="2026-02-01",
            city="Cape Town",
            interval="day",
        )

        params = mock_query.call_args.args[1]

        assert params["start_date"] == "2026-01-01"
        assert params["end_date"] == "2026-02-01"
        assert params["city"] == "Cape Town"
