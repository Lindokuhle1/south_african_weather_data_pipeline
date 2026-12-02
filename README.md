
# South African Weather Data Pipeline

A Python-based ETL (Extract, Transform, Load) pipeline that collects hourly weather data for major South African cities using the Open-Meteo API, processes the data using Pandas, validates data quality and stores the results in PostgreSQL.

## 1. Project Overview

The pipeline currently supports:

- Cape Town
- Johannesburg
- Durban
- Pretoria
- Bloemfontein

The application extracts historical and forecast weather observations, transforms the API responses into structured records, validates the data and loads it into PostgreSQL.

## 2. Architecture

```text
Open-Meteo API
      |
      v
  Extraction
      |
      v
Transformation
   (Pandas)
      |
      v
  Validation
      |
      v
    Loading
      |
      v
  PostgreSQL
      |
      v
 Ingestion Logs
```

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Pipeline development |
| Requests | API extraction |
| Pandas | Data transformation |
| PostgreSQL | Data storage |
| SQLAlchemy | Database connectivity |
| Docker | Database containerisation |
| Pytest | Automated testing |
| APScheduler | Scheduled execution |
| Python Logging | Application monitoring |
| Open-Meteo | Weather data source |

## 4. Project Structure

```text
south_african_weather_data_pipeline/
│
├── docs/
├── logs/
├── sql/
│   ├── schema.sql
│   └── data_quality_checks.sql
│
├── src/
│   ├── extraction/
│   ├── transformation/
│   ├── validation/
│   ├── loading/
│   ├── utils/
│   ├── main.py
│   └── scheduler.py
│
├── tests/
│   ├── unit/
│   └── integration/
│
├── .env.example
├── .gitignore
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## 5. Prerequisites

Install the following:

- Python 3.12 or later
- Docker Desktop
- Git

## 6. Installation

Clone the repository:

```bash
git clone <repository-url>
cd south_african_weather_data_pipeline
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## 7. Environment Configuration

Create your local environment file:

```bash
cp .env.example .env
```

Update `.env` with your database credentials and application configuration.

Never commit `.env` to version control.

## 8. Database Setup

Start PostgreSQL:

```bash
docker compose up -d
```

Verify the container:

```bash
docker compose ps
```

Create the database tables using the SQL schema:

```bash
docker exec -i weather_postgres psql \
  -U weather_admin \
  -d weather_analytics < sql/schema.sql
```

Apply any additional database migrations required by the current application version.

## 9. Run the Pipeline

Execute the ETL pipeline:

```bash
python -m src.main
```

## 10. Run the Scheduler

Start the scheduled ingestion service:

```bash
python -m src.scheduler
```

The default execution time is 06:00 in the Africa/Johannesburg timezone.

Configure the schedule using `.env`.

## 11. Testing

Run unit tests:

```bash
python -m pytest -v tests/unit/
```

Run integration tests:

```bash
python -m pytest -v tests/integration/
```

Run the complete test suite:

```bash
python -m pytest -v
```

## 12. Data Quality

The pipeline validates:

- Missing measurement timestamps
- Missing city names
- Invalid temperature values
- Relative humidity outside 0–100%
- Negative wind speeds
- Negative precipitation
- Duplicate city measurement timestamps

Additional SQL checks are available in `sql/data_quality_checks.sql`.

## 13. Logging and Monitoring

Application logs are written to:

```text
logs/pipeline.log
```

Ingestion execution details are stored in PostgreSQL in the `ingestion_logs` table.

These include:

- Ingestion status
- Records extracted
- Start and completion timestamps
- Execution duration
- Error messages

## 14. Future Improvements

- Dockerise the complete application.
- Implement automated cloud deployment.
- Introduce historical backfilling.
- Add pipeline monitoring and alerting.
- Implement CI/CD using GitHub Actions.
- Develop weather analytics and visualisation.
- Deploy scheduled ingestion using Azure services.

## 15. Data Source

Open-Meteo API:

https://open-meteo.com/

Weather data is provided by Open-Meteo under its applicable data and API terms.

## 16. Project Status

Development project. The pipeline is being built incrementally with emphasis on reliability, data quality, testing and maintainability.
