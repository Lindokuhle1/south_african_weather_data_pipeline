
-- =====================================================
-- WEATHER DATA PIPELINE: PERFORMANCE INDEXES
-- =====================================================

-- 1. Composite index for city and timestamp filtering.
CREATE INDEX IF NOT EXISTS idx_weather_city_measured_at
ON weather_measurements (city_id, measured_at DESC);


-- 2. Timestamp index for date-range queries.
CREATE INDEX IF NOT EXISTS idx_weather_measured_at
ON weather_measurements (measured_at DESC);


-- 3. City name lookup index.
CREATE INDEX IF NOT EXISTS idx_cities_city_name
ON cities (city_name);


-- 4. Ingestion status filtering.
CREATE INDEX IF NOT EXISTS idx_ingestion_logs_status
ON ingestion_logs (status);


-- 5. Ingestion history ordering.
CREATE INDEX IF NOT EXISTS idx_ingestion_logs_started_at
ON ingestion_logs (started_at DESC);


-- =====================================================
-- VERIFY INDEX CREATION
-- =====================================================

SELECT
    tablename,
    indexname,
    indexdef
FROM pg_indexes
WHERE schemaname = 'public'
ORDER BY tablename, indexname;
