
from sqlalchemy import text


def insert_weather_measurements(connection, df, city_id):

    query = text("""
        INSERT INTO weather_measurements (
            city_id,
            measured_at,
            temperature_c,
            relative_humidity,
            wind_speed_kmh,
            precipitation_mm,
            weather_code
        )
        VALUES (
            :city_id,
            :measured_at,
            :temperature_c,
            :relative_humidity,
            :wind_speed_kmh,
            :precipitation_mm,
            :weather_code
        )
        ON CONFLICT (city_id, measured_at)
        DO UPDATE SET
            temperature_c = EXCLUDED.temperature_c,
            relative_humidity = EXCLUDED.relative_humidity,
            wind_speed_kmh = EXCLUDED.wind_speed_kmh,
            precipitation_mm = EXCLUDED.precipitation_mm,
            weather_code = EXCLUDED.weather_code
    """)

    records = df.to_dict(orient="records")

    for record in records:
        record["city_id"] = city_id

    if records:
        connection.execute(query, records)

    return len(records)
