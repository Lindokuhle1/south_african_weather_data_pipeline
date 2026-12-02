
CREATE TABLE IF NOT EXISTS cities (
    city_id SERIAL PRIMARY KEY,
    city_name VARCHAR(100) NOT NULL UNIQUE,
    country VARCHAR(100) NOT NULL DEFAULT 'South Africa',
    latitude DECIMAL(9, 6) NOT NULL,
    longitude DECIMAL(9, 6) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS weather_measurements (
    measurement_id BIGSERIAL PRIMARY KEY,

    city_id INTEGER NOT NULL
        REFERENCES cities(city_id),

    measured_at TIMESTAMPTZ NOT NULL,

    temperature_c DECIMAL(6, 2),
    relative_humidity INTEGER,
    wind_speed_kmh DECIMAL(7, 2),
    precipitation_mm DECIMAL(7, 2),

    weather_code INTEGER,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT unique_city_measurement
        UNIQUE (city_id, measured_at)
);

CREATE TABLE IF NOT EXISTS ingestion_logs (
    ingestion_id BIGSERIAL PRIMARY KEY,

    source VARCHAR(100) NOT NULL,
    city_id INTEGER REFERENCES cities(city_id),

    status VARCHAR(30) NOT NULL,
    records_extracted INTEGER DEFAULT 0,

    error_message TEXT,

    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_weather_city_time
ON weather_measurements(city_id, measured_at);

CREATE INDEX IF NOT EXISTS idx_weather_measured_at
ON weather_measurements(measured_at);
