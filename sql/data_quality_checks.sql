
-- 1. Check that all five cities are present
SELECT
    COUNT(*) AS total_cities
FROM cities;


-- 2. Check measurement counts per city
SELECT
    c.city_name,
    COUNT(w.measurement_id) AS total_records
FROM cities c
LEFT JOIN weather_measurements w
    ON c.city_id = w.city_id
GROUP BY c.city_name
ORDER BY c.city_name;


-- 3. Check for missing measurement values
SELECT
    COUNT(*) AS total_records,
    COUNT(*) FILTER (WHERE measured_at IS NULL) AS missing_timestamps,
    COUNT(*) FILTER (WHERE temperature_c IS NULL) AS missing_temperature,
    COUNT(*) FILTER (WHERE relative_humidity IS NULL) AS missing_humidity,
    COUNT(*) FILTER (WHERE wind_speed_kmh IS NULL) AS missing_wind_speed,
    COUNT(*) FILTER (WHERE precipitation_mm IS NULL) AS missing_precipitation,
    COUNT(*) FILTER (WHERE weather_code IS NULL) AS missing_weather_code
FROM weather_measurements;


-- 4. Check for invalid weather values
SELECT *
FROM weather_measurements
WHERE
    temperature_c NOT BETWEEN -90 AND 60
    OR relative_humidity NOT BETWEEN 0 AND 100
    OR wind_speed_kmh < 0
    OR precipitation_mm < 0;


-- 5. Check for duplicate city measurements
SELECT
    city_id,
    measured_at,
    COUNT(*) AS duplicate_count
FROM weather_measurements
GROUP BY city_id, measured_at
HAVING COUNT(*) > 1;


-- 6. Check the time range of collected data
SELECT
    MIN(measured_at) AS earliest_measurement,
    MAX(measured_at) AS latest_measurement
FROM weather_measurements;


-- 7. Check ingestion execution results
SELECT
    status,
    COUNT(*) AS ingestion_count,
    SUM(records_extracted) AS total_records
FROM ingestion_logs
GROUP BY status;
