
# Changelog

All notable changes to this project will be documented in this file.

The format follows the principles of [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Planned
- Complete Alembic database migration setup.
- Dockerise the complete application.
- Implement historical weather data backfilling.
- Introduce cloud deployment using Azure.
- Add monitoring and alerting.

## [0.1.0] - 2026-12-02

### Added
- Open-Meteo API integration.
- Weather extraction for five South African cities.
- Pandas-based data transformation.
- Weather data quality validation.
- PostgreSQL database integration.
- City and weather measurement repositories.
- Ingestion execution tracking.
- Application logging.
- HTTP retry handling.
- Pipeline execution failure reporting.
- APScheduler daily execution.
- Environment-based configuration.
- `.env.example` configuration template.
- Project README documentation.
- System architecture documentation.
- Unit and integration tests.
- GitHub Actions continuous integration.
- Initial Alembic migration setup.

### Infrastructure
- Docker Compose PostgreSQL environment.
- PostgreSQL database schema.
- SQL data quality checks.
