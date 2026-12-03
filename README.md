# South African Weather Data Pipeline

A Python-based data engineering project that collects hourly weather data for major South African cities using the [Open-Meteo API](https://open-meteo.com/), processes the data using Pandas, validates data quality, and stores the results in PostgreSQL.

The project includes an interactive Streamlit analytics dashboard, user authentication, and role-based access control.

## 1. Project Overview

The South African Weather Data Pipeline demonstrates an end-to-end data engineering workflow, from API extraction to data storage, analytics, visualisation and application access management.

Supported cities:

- Cape Town
- Johannesburg
- Durban
- Pretoria
- Bloemfontein

The application extracts historical and forecast weather observations, transforms API responses into structured records, validates the data, and loads the results into PostgreSQL.

Users access weather analytics through an interactive dashboard. Different application roles determine which administrative and analytical features they can access.

## 2. Architecture

### Data Engineering Architecture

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
              +------+------+
              |             |
              v             v
        Ingestion Logs   Analytics
                            |
                            v
                     Streamlit Dashboard
```

### Application Architecture

```text
                 Streamlit Application
                          |
                          v
                   Authentication
                          |
                          v
                  Role-Based Access
                          |
           +--------------+--------------+
           |              |              |
           v              v              v
       Super Admin      Admin         Analyst
           |              |              |
           +--------------+              |
                          |               |
                          v               v
                     User Management  Analytics
                          |
                          v
                        Viewer
                          |
                          v
                   Read-only Dashboard
```

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application and pipeline development |
| Requests | API extraction |
| Pandas | Data transformation and analysis |
| PostgreSQL | Relational data storage |
| SQLAlchemy | Database connectivity |
| Docker | Database containerisation |
| Pytest | Automated testing |
| APScheduler | Scheduled pipeline execution |
| Python Logging | Application monitoring |
| Streamlit | Interactive dashboard |
| Plotly | Data visualisation |
| bcrypt | Password hashing |
| Open-Meteo | Weather data source |
| Git | Version control |

## 4. Project Structure

```text
south_african_weather_data_pipeline/
│
├── dashboard/
│   ├── __init__.py
│   ├── app.py
│   ├── auth_ui.py
│   ├── components.py
│   ├── queries.py
│   └── exports.py
│
├── docs/
├── logs/
│
├── sql/
│   ├── schema.sql
│   ├── auth_schema.sql
│   └── data_quality_checks.sql
│
├── src/
│   ├── auth/
│   │   ├── __init__.py
│   │   ├── security.py
│   │   ├── repository.py
│   │   ├── service.py
│   │   └── permissions.py
│   │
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

Example configuration:

```dotenv
DB_HOST=localhost
DB_PORT=5435
DB_NAME=weather_analytics
DB_USER=weather_admin
DB_PASSWORD=your_database_password

OPEN_METEO_BASE_URL=https://api.open-meteo.com/v1/forecast

SCHEDULER_TIMEZONE=Africa/Johannesburg
SCHEDULER_HOUR=6
SCHEDULER_MINUTE=0
```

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

Create the database tables:

```bash
docker exec -i weather_postgres psql \
  -U weather_admin \
  -d weather_analytics < sql/schema.sql
```

Create authentication tables:

```bash
docker exec -i weather_postgres psql \
  -U weather_admin \
  -d weather_analytics < sql/auth_schema.sql
```

Apply additional database migrations when required.

## 9. Run the Pipeline

```bash
python -m src.main
```

The pipeline performs:

1. Extraction of weather data.
2. Transformation into structured records.
3. Data validation.
4. Loading into PostgreSQL.
5. Recording of ingestion execution details.

## 10. Historical Data Backfilling

Historical backfilling retrieves weather observations for previous dates, providing a larger dataset for historical analysis.

Refer to the backfill module and its configuration for the supported date range and execution command.

## 11. Run the Scheduler

```bash
python -m src.scheduler
```

The default execution time is 06:00 in the `Africa/Johannesburg` timezone.

Configure the schedule using `.env`.

## 12. Analytics Dashboard

Start the Streamlit dashboard:

```bash
python -m streamlit run dashboard/app.py
```

Dashboard features:

- Weather summary KPI cards.
- Average temperature and humidity.
- Temperature and humidity time-series charts.
- City comparisons.
- Daily weather trends.
- Precipitation analysis.
- Data quality metrics.
- Pipeline ingestion status.
- Paginated weather measurements.
- CSV exports.
- Hourly, daily, weekly and monthly aggregated weather trends.
- Date and city filters.

## 13. Authentication and Role-Based Access Control

The application uses role-based access control (RBAC) to determine which features authenticated users can access.

### 13.1 Available Roles

| Role | Description |
|---|---|
| `super_admin` | Full application and administrator management privileges |
| `admin` | User management and system administration |
| `analyst` | Weather analytics, data quality and report exports |
| `viewer` | Read-only dashboard access |

### 13.2 Role Permissions

| Permission | Super Admin | Admin | Analyst | Viewer |
|---|:---:|:---:|:---:|:---:|
| Access weather dashboard | Yes | Yes | Yes | Yes |
| View weather analytics | Yes | Yes | Yes | Yes |
| Apply dashboard filters | Yes | Yes | Yes | Yes |
| Export CSV reports | Yes | Yes | Yes | No |
| View data quality metrics | Yes | Yes | Yes | Yes |
| View ingestion status | Yes | Yes | Yes | Yes |
| View registered users | Yes | Yes | No | No |
| Create user accounts | Yes | Yes | No | No |
| Edit user accounts | Yes | Yes | No | No |
| Activate/deactivate users | Yes | Yes | No | No |
| Assign analyst/viewer roles | Yes | Yes | No | No |
| Assign administrator roles | Yes | No | No | No |
| Manage administrators | Yes | No | No | No |
| Manage system configuration | Yes | No | No | No |
| Access audit logs | Yes | Yes | No | No |

### 13.3 Super Admin

The Super Admin has the highest level of access.

Responsibilities:

- Manage all application users.
- Create and manage administrators.
- Assign and revoke administrative roles.
- Configure application permissions.
- Access system monitoring.
- Review administrative audit logs.
- Manage application configuration.

### 13.4 Admin

Administrators manage day-to-day application access.

Responsibilities:

- Register new users.
- Edit user information.
- Assign analyst and viewer roles.
- Activate and deactivate accounts.
- View user statistics.
- Monitor application activity.
- Review audit logs.

Administrators cannot create or modify Super Admin accounts.

### 13.5 Analyst

Analysts work with the weather dataset.

Responsibilities:

- Access weather analytics.
- Compare cities.
- Analyse temperature and humidity trends.
- Review precipitation.
- Monitor data quality.
- Export weather reports.

Analysts cannot manage user accounts.

### 13.6 Viewer

Viewers have read-only access.

Responsibilities:

- View dashboard KPIs.
- Explore weather charts.
- Apply available filters.
- View weather trends.
- Review dashboard information.

Viewers cannot export reports or manage application users.

## 14. Initial Administrator Account

The application requires an initial administrator account to manage user access.

For local development, use the following account identifier:

| Field | Value |
|---|---|
| Email | `admin@example.com` |
| Role | `super_admin` |
| Password | Set locally during administrator provisioning |

The initial administrator must be created through a controlled provisioning process.

Do not hard-code passwords in the application or commit actual credentials to the repository.

New registrations must receive the `viewer` role by default. Users must not be able to select their own administrative privileges during signup.

## 15. Security Considerations

Security practices include:

- Password hashing using bcrypt.
- No plain-text password storage.
- Environment-based database configuration.
- Role-based access checks.
- Account activation checks.
- Restricted administrator management.
- Protection against unauthorised role changes.

Before production deployment, implement secure session management, login rate limiting, audit logging and appropriate protection against unauthorised account changes.

## 16. Testing

Run unit tests:

```bash
python -m pytest -v tests/unit/
```

Run integration tests:

```bash
python -m pytest -v tests/integration/
```

Run all tests:

```bash
python -m pytest -v
```

Compile the dashboard:

```bash
python -m py_compile dashboard/app.py dashboard/auth_ui.py
```

## 17. Data Quality

The pipeline validates:

- Missing measurement timestamps.
- Missing city names.
- Invalid temperature values.
- Relative humidity outside 0–100%.
- Negative wind speeds.
- Negative precipitation.
- Duplicate city measurement timestamps.

Additional SQL checks are available in:

```text
sql/data_quality_checks.sql
```

## 18. Logging and Monitoring

Application logs are written to:

```text
logs/pipeline.log
```

Ingestion execution details are stored in PostgreSQL in the `ingestion_logs` table.

These include:

- Ingestion status.
- Records extracted.
- Start and completion timestamps.
- Execution duration.
- Error messages.

Future administrative monitoring will extend visibility into application activity and system operations.

## 19. Future Improvements

- Complete the administrative dashboard.
- Implement full user and role management.
- Add administrative audit logging.
- Improve pipeline monitoring and alerting.
- Dockerise the complete application.
- Implement CI/CD using GitHub Actions.
- Deploy scheduled ingestion using Azure services.
- Introduce cloud-based PostgreSQL hosting.
- Expand historical weather analytics.
- Implement automated data quality reporting.

## 20. Data Source

Open-Meteo API:

https://open-meteo.com/

Historical weather API:

https://archive-api.open-meteo.com/v1/archive

Weather data is provided by Open-Meteo under its applicable data and API terms.

## 21. Project Status

**Development project — actively being developed.**

The project focuses on building a reliable and maintainable data engineering application using Python, PostgreSQL, automated testing, data quality validation, analytics, authentication and role-based access control.

The implementation is developed incrementally, with emphasis on clean code, modular architecture, data integrity, testing and practical engineering principles.
