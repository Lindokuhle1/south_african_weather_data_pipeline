
from unittest.mock import MagicMock, patch

from src.main import run_pipeline


@patch("src.main.get_database_engine")
@patch("src.main.finish_ingestion")
@patch("src.main.start_ingestion")
@patch("src.main.upsert_city")
@patch("src.main.insert_weather_measurements")
@patch("src.main.validate_weather_data")
@patch("src.main.transform_weather")
@patch("src.main.fetch_weather")
@patch("src.main.CITIES", [
    {"name": "Cape Town", "latitude": -33.9249, "longitude": 18.4241},
    {"name": "Johannesburg", "latitude": -26.2041, "longitude": 28.0473},
])
def test_pipeline_success(
    mock_fetch,
    mock_transform,
    mock_validate,
    mock_insert,
    mock_upsert,
    mock_start,
    mock_finish,
    mock_engine,
):
    engine = MagicMock()
    mock_engine.return_value = engine

    mock_upsert.side_effect = [1, 2]
    mock_start.side_effect = [101, 102]
    mock_insert.return_value = 48

    mock_fetch.return_value = {"hourly": {}}
    mock_transform.return_value = MagicMock()

    result = run_pipeline()

    assert result == 0
    assert mock_fetch.call_count == 2
    assert mock_finish.call_count == 2
    engine.dispose.assert_called_once()


@patch("src.main.get_database_engine")
@patch("src.main.finish_ingestion")
@patch("src.main.start_ingestion")
@patch("src.main.upsert_city")
@patch("src.main.insert_weather_measurements")
@patch("src.main.validate_weather_data")
@patch("src.main.transform_weather")
@patch("src.main.fetch_weather")
@patch("src.main.CITIES", [
    {"name": "Cape Town", "latitude": -33.9249, "longitude": 18.4241},
    {"name": "Johannesburg", "latitude": -26.2041, "longitude": 28.0473},
])
def test_pipeline_partial_failure(
    mock_fetch,
    mock_transform,
    mock_validate,
    mock_insert,
    mock_upsert,
    mock_start,
    mock_finish,
    mock_engine,
):
    engine = MagicMock()
    mock_engine.return_value = engine

    mock_upsert.side_effect = [1, 2]
    mock_start.side_effect = [101, 102]
    mock_fetch.side_effect = [
        RuntimeError("Simulated API failure"),
        {"hourly": {}},
    ]

    mock_transform.return_value = MagicMock()
    mock_insert.return_value = 48

    result = run_pipeline()

    assert result == 1
    assert mock_fetch.call_count == 2
    assert mock_finish.call_count == 2
    engine.dispose.assert_called_once()


@patch("src.main.get_database_engine")
@patch("src.main.finish_ingestion")
@patch("src.main.start_ingestion")
@patch("src.main.upsert_city")
@patch("src.main.insert_weather_measurements")
@patch("src.main.validate_weather_data")
@patch("src.main.transform_weather")
@patch("src.main.fetch_weather")
@patch("src.main.CITIES", [
    {"name": "Cape Town", "latitude": -33.9249, "longitude": 18.4241},
])
def test_pipeline_total_failure(
    mock_fetch,
    mock_transform,
    mock_validate,
    mock_insert,
    mock_upsert,
    mock_start,
    mock_finish,
    mock_engine,
):
    engine = MagicMock()
    mock_engine.return_value = engine

    mock_upsert.return_value = 1
    mock_start.return_value = 101
    mock_fetch.side_effect = RuntimeError("Simulated API failure")

    result = run_pipeline()

    assert result == 1
    mock_finish.assert_called_once()
    assert mock_finish.call_args.args[2] == "FAILED"
    engine.dispose.assert_called_once()
