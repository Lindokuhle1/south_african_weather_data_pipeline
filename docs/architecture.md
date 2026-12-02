
# System Architecture

## 1. Overview

The South African Weather Data Pipeline is a Python-based ETL application that extracts hourly weather observations from Open-Meteo, transforms and validates the data, and loads it into PostgreSQL.

The application supports five South African cities and provides automated execution, ingestion tracking, logging and automated testing.

## 2. Architecture Diagram

```mermaid
flowchart TD
    A[Open-Meteo API] --> B[Extraction Layer]
    B --> C[Transformation Layer]
    C --> D[Validation Layer]
    D --> E[Loading Layer]
    E --> F[(PostgreSQL)]

    F --> G[Weather Measurements]
    F --> H[Cities]
    F --> I[Ingestion Logs]

    J[APScheduler] --> K[Pipeline Orchestrator]
    K --> B

    L[Python Logging] --> M[Application Log File]
```

## 3. Application Layers

### Extraction Layer

Responsible for communicating with the Open-Meteo API.

Responsibilities:
- Construct API requests.
- Retrieve hourly weather observations.
- Handle HTTP errors.
- Retry temporary request failures.

### Transformation Layer

Uses Pandas to convert API responses into structured tabular data.

Responsibilities:
- Select required weather variables.
- Rename columns.
- Convert timestamps to UTC.
- Convert numeric values.
- Remove duplicate records.

### Validation Layer

Ensures that extracted and transformed records meet data quality requirements.

Responsibilities:
- Validate required columns.
- Check missing timestamps.
- Validate temperature ranges.
- Validate humidity ranges.
- Detect negative measurements.
- Detect duplicate records.

### Loading Layer

Uses SQLAlchemy and PostgreSQL to persist weather measurements.

Responsibilities:
- Register cities.
- Insert and update measurements.
- Track ingestion execution.
- Record ingestion failures.

### Scheduling Layer

Uses APScheduler to execute the pipeline automatically.

Default schedule:
- Timezone: Africa/Johannesburg
- Frequency: Daily
- Execution time: 06:00

## 4. Database Design

### cities

Stores supported city information.

### weather_measurements

Stores hourly weather observations associated with cities.

### ingestion_logs

Stores pipeline execution history, including:
- Execution status.
- Records processed.
- Start and completion timestamps.
- Execution duration.
- Error messages.

## 5. Reliability and Error Handling

The application implements:
- HTTP retries for temporary API failures.
- Database transaction management.
- Data validation before loading.
- Per-city failure tracking.
- Application logging.
- Automated unit and integration testing.

## 6. Development and Deployment

Development environment:
- Python virtual environment.
- Docker Compose.
- PostgreSQL.
- Local environment configuration.

Continuous Integration:
- GitHub Actions.
- Automated unit tests.
- Automated integration tests.
- Temporary PostgreSQL service.

Future deployment target:
- Azure Functions.
- Azure Database for PostgreSQL.
- Azure monitoring and alerting.
