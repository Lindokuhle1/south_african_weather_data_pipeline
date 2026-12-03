
import pandas as pd


def export_weather_csv(data: pd.DataFrame) -> bytes:
    """
    Convert weather measurements into a downloadable CSV file.

    Args:
        data: Weather measurements DataFrame.

    Returns:
        CSV content encoded as UTF-8 bytes.
    """
    if data.empty:
        return b""

    export_data = data.copy()

    if "measured_at" in export_data.columns:
        export_data["measured_at"] = pd.to_datetime(
            export_data["measured_at"],
            utc=True,
        ).dt.strftime("%Y-%m-%d %H:%M:%S UTC")

    return export_data.to_csv(index=False).encode("utf-8")


def export_city_summary_csv(data: pd.DataFrame) -> bytes:
    """Export city-level weather summaries."""
    if data.empty:
        return b""

    return data.to_csv(index=False).encode("utf-8")
