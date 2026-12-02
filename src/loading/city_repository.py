
from sqlalchemy import text


def upsert_city(connection, city):

    query = text("""
        INSERT INTO cities (
            city_name,
            latitude,
            longitude
        )
        VALUES (
            :city_name,
            :latitude,
            :longitude
        )
        ON CONFLICT (city_name)
        DO UPDATE SET
            latitude = EXCLUDED.latitude,
            longitude = EXCLUDED.longitude
        RETURNING city_id
    """)

    result = connection.execute(
        query,
        {
            "city_name": city["name"],
            "latitude": city["latitude"],
            "longitude": city["longitude"]
        }
    )

    return result.scalar_one()
