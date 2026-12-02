
from sqlalchemy import text


def log_ingestion(
    connection,
    source,
    city_id,
    status,
    records_extracted=0,
    error_message=None
):
    query = text("""
        INSERT INTO ingestion_logs (
            source,
            city_id,
            status,
            records_extracted,
            error_message,
            completed_at
        )
        VALUES (
            :source,
            :city_id,
            :status,
            :records_extracted,
            :error_message,
            NOW()
        )
    """)

    connection.execute(
        query,
        {
            "source": source,
            "city_id": city_id,
            "status": status,
            "records_extracted": records_extracted,
            "error_message": error_message
        }
    )
