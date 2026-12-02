
from sqlalchemy import text


def start_ingestion(connection, source, city_id):
    query = text("""
        INSERT INTO ingestion_logs (
            source,
            city_id,
            status,
            started_at
        )
        VALUES (
            :source,
            :city_id,
            'RUNNING',
            NOW()
        )
        RETURNING ingestion_id
    """)

    result = connection.execute(query, {
        "source": source,
        "city_id": city_id,
    })

    return result.scalar_one()


def finish_ingestion(
    connection,
    ingestion_id,
    status,
    records_extracted=0,
    error_message=None,
):
    query = text("""
        UPDATE ingestion_logs
        SET
            status = :status,
            records_extracted = :records_extracted,
            error_message = :error_message,
            completed_at = NOW(),
            duration_seconds = EXTRACT(
                EPOCH FROM (NOW() - started_at)
            )
        WHERE ingestion_id = :ingestion_id
    """)

    connection.execute(query, {
        "ingestion_id": ingestion_id,
        "status": status,
        "records_extracted": records_extracted,
        "error_message": error_message,
    })
