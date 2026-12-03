
import pandas as pd
import pytest
from unittest.mock import patch

from dashboard.queries import (
    get_weather_measurements_paginated,
    get_weather_measurements_count,
)


def test_pagination_calculates_correct_offset():
    with patch(
        "dashboard.queries.execute_query",
        return_value=pd.DataFrame(),
    ) as mock_query:

        get_weather_measurements_paginated(
            page=3,
            page_size=100,
        )

        params = mock_query.call_args.args[1]

        assert params["offset"] == 200
        assert params["page_size"] == 100


def test_pagination_rejects_invalid_page():
    with pytest.raises(ValueError):
        get_weather_measurements_paginated(page=0)


def test_pagination_rejects_invalid_page_size():
    with pytest.raises(ValueError):
        get_weather_measurements_paginated(page_size=2000)


def test_pagination_first_page():
    with patch(
        "dashboard.queries.execute_query",
        return_value=pd.DataFrame(),
    ) as mock_query:

        get_weather_measurements_paginated(
            page=1,
            page_size=50,
        )

        params = mock_query.call_args.args[1]

        assert params["offset"] == 0


def test_measurement_count():
    expected = pd.DataFrame({"total_records": [500]})

    with patch(
        "dashboard.queries.execute_query",
        return_value=expected,
    ) as mock_query:

        result = get_weather_measurements_count()

        assert result.iloc[0]["total_records"] == 500
        mock_query.assert_called_once()
