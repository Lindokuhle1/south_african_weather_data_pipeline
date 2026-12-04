# South African Weather Data Pipeline

A Python data engineering application that collects weather data for selected South African cities using the [Open-Meteo API](https://open-meteo.com/), transforms and validates the data, and stores it in PostgreSQL. The project also includes a Streamlit analytics dashboard, authentication, role-based permissions, and city-level data access controls.

> **Project status:** Active development. Some application workflows and deployment capabilities remain under development. See [Project status](#project-status).

## 1. Overview

The project demonstrates an end-to-end data engineering workflow:

1. Extract weather observations from Open-Meteo.
2. Transform API responses into structured records using Pandas.
3. Validate records before loading.
4. Persist measurements and ingestion information in PostgreSQL.
5. Explore the data through a Streamlit dashboard.
6. Control application features and city-level data visibility through authentication and authorization.

Supported cities currently include:

- Cape Town
- Johannesburg
- Durban
- Pretoria
- Bloemfontein

The configured city list may be extended as the project develops.

## 2. Architecture

### Data pipeline

```text
Open-Meteo API
      |
      v
Extraction
      |
      v
Transformation (Pandas)
      |
      v
Validation
      |
      v
Loading (SQLAlchemy)
      |
      v
PostgreSQL
      |
      +------> Dashboard queries
      |
      +------> Ingestion and quality reporting
```

### Application access

```text
                 Streamlit Application
                          |
                          v
                    Authentication
                          |
                          v
                 Role-based permissions
                          |
                          v
                City-level access scope
                          |
             +------------+------------+
             |            |            |
         Super Admin    Admin       Analyst / Viewer
             |            |            |
             +------------+            |
                    |                  |
             User administration   Weather dashboard
```

The application applies access restrictions in the query layer as well as in the user interface. Hiding a dashboard control is not treated as sufficient authorization.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Pipeline and application development |
| Requests | HTTP API communication |
| Pandas | Data transformation and analysis |
| PostgreSQL | Relational data storage |
| SQLAlchemy | Database access and SQL execution |
| Docker Compose | Local PostgreSQL environment |
| Pytest | Automated tests |
| APScheduler | Scheduled pipeline execution |
| Python logging | Application and pipeline logs |
| Streamlit | Analytics and administration interface |
| Plotly | Data visualisation |
| bcrypt | Password hashing |
| Open-Meteo | Weather data provider |
| Git / GitHub Actions | Version control and CI |

## 4. Repository Structure

The repository evolves as features are added. The main areas include:

```text
south_african_weather_data_pipeline/
├── dashboard/
│   ├── app.py
│   ├── auth_ui.py
│   ├── admin.py
│   ├── components.py
│   ├── queries.py
│   └── exports.py
├── docs/
│   └── architecture.md
├── migrations/
├── sql/
│   ├── schema.sql
│   ├── auth_schema.sql
│   └── migrations/
├── src/
│   ├── auth/
│   │   ├── security.py
│   │   ├── repository.py
│   │   ├── service.py
│   │   ├── permissions.py
│   │   ├── admin_service.py
│   │   ├── invitation_service.py
│   │   └── email_service.py
│   ├── extraction/
│   ├── transformation/
│   ├── validation/
│   ├── loading/
│   ├── utils/
│   ├── main.py
│   └── scheduler.py
├── tests/
│   ├── unit/
│   └── integration/
├── .env.example
├── docker-compose.yml
├── requirements.txt
├── CHANGELOG.md
├── CONTRIBUTING.md
└── README.md
```

Some modules and directories may differ between branches or development stages. Use the repository itself as the source of truth.

## 5. Prerequisites

- Python version supported by the dependencies in `requirements.txt`.
- Docker Desktop or Docker Engine with Docker Compose.
- Git.
- Access to the Open-Meteo API.
- SMTP credentials for testing invitation email delivery.

Use the Python version specified by the project configuration, if one is defined. The local development environment has been tested with Python 3.14.6, but dependency compatibility should be checked before changing Python versions.

## 6. Local Setup

Clone the repository and enter the project directory:

```bash
git clone <repository-url>
cd south_african_weather_data_pipeline
```

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Create a local environment file:

```bash
cp .env.example .env
```

Populate the required values locally. Do not commit `.env`.

## 7. Environment Configuration

The application uses environment variables for database connectivity, API configuration, scheduling, authentication and email delivery.

Database settings:

```dotenv
DB_HOST=localhost
DB_PORT=5435
DB_NAME=weather_analytics
DB_USER=weather_admin
DB_PASSWORD=replace_with_local_password
```

Pipeline settings may include:

```dotenv
OPEN_METEO_BASE_URL=https://api.open-meteo.com/v1/forecast
SCHEDULER_TIMEZONE=Africa/Johannesburg
SCHEDULER_HOUR=6
SCHEDULER_MINUTE=0
```

Authentication and invitation settings:

```dotenv
OTP_SECRET=replace_with_a_long_random_secret
APP_BASE_URL=http://localhost:8501
```

Email delivery settings depend on the SMTP provider:

```dotenv
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_smtp_username
SMTP_PASSWORD=your_smtp_app_password
EMAIL_FROM=your_sender_address
```

These are configuration examples, not production credentials. Use a dedicated SMTP credential or app password where required by the provider. Never paste secrets into source files, issue trackers or documentation.

The application must have a valid `OTP_SECRET` to generate and verify invitation OTP hashes. `APP_BASE_URL` is used to construct invitation activation links. SMTP configuration is required to deliver invitation emails.

## 8. Database Setup

Start the local database:

```bash
docker compose up -d
docker compose ps
```

The local development configuration currently uses the `weather_postgres` container and maps PostgreSQL to host port `5435`. Confirm the actual values in `docker-compose.yml` and `.env` before running database commands.

The repository contains SQL schema files and SQL migrations, as well as an Alembic migrations directory. Follow the database setup instructions for the current branch and avoid applying the same schema changes twice.

For the base SQL schema, the existing setup has used:

```bash
docker exec -i weather_postgres psql \
  -U weather_admin \
  -d weather_analytics < sql/schema.sql
```

Authentication schema setup has used:

```bash
docker exec -i weather_postgres psql \
  -U weather_admin \
  -d weather_analytics < sql/auth_schema.sql
```

Apply incremental migrations in their intended order. Do not rerun a migration that has already been applied unless it is explicitly designed to be repeatable.

## 9. Run the Pipeline

Run the pipeline entry point:

```bash
python -m src.main
```

The pipeline is responsible for orchestrating extraction, transformation, validation and loading. The exact API variables, supported date ranges and failure behaviour are defined in the corresponding source modules.

## 10. Historical Backfill

Historical backfilling is used to populate the database with observations from earlier dates. Consult the current backfill implementation and its command-line options before executing it. Avoid assuming that a backfill is idempotent unless the loading logic and database constraints guarantee that behaviour.

## 11. Scheduler

Run the scheduler:

```bash
python -m src.scheduler
```

The configured default schedule is daily at 06:00 in the `Africa/Johannesburg` timezone. The actual execution time is controlled by the scheduler configuration and environment variables.

## 12. Streamlit Dashboard

Start the dashboard:

```bash
python -m streamlit run dashboard/app.py
```

Implemented dashboard functionality includes weather summary metrics, time-series visualisations, city comparisons, daily trends, precipitation analysis, data-quality information, ingestion status, paginated measurements, filters and CSV exports. Aggregated views support configured time intervals.

Feature availability is also controlled by the authenticated user's role and city assignments.

## 13. Authentication and Authorization

The application uses authenticated user records and role-based permissions. The permission definitions are maintained in `src/auth/permissions.py`.

### Roles

| Role | Purpose |
|---|---|
| `super_admin` | Full administrative authority, including elevated role management |
| `admin` | Operational user administration within assigned city scope |
| `analyst` | Weather analysis and report export |
| `viewer` | Read-only weather dashboard access |

### Permission summary

| Capability | Super Admin | Admin | Analyst | Viewer |
|---|:---:|:---:|:---:|:---:|
| View dashboard and analytics | Yes | Yes | Yes | Yes |
| Apply dashboard filters | Yes | Yes | Yes | Yes |
| Export reports | Yes | Yes | Yes | No |
| View data quality | Yes | Yes | Yes | Yes |
| View ingestion status | Yes | Yes | Yes | Yes |
| View users | Yes | Yes | No | No |
| Create/invite users | Yes | Yes | No | No |
| Edit user accounts | Yes | Yes | No | No |
| Activate/deactivate users | Yes | Yes | No | No |
| Assign analyst/viewer roles | Yes | Yes | No | No |
| Assign administrator roles | Yes | No | No | No |
| Manage Super Admin roles | Yes | No | No | No |
| View audit logs | Yes | Yes | No | No |
| Manage system settings | Yes | No | No | No |

The table is a summary of the role permission configuration. Individual operations must also enforce target-user and city-scope restrictions.

### City-level access

Weather data access is restricted by assigned city IDs:

- Super Admin users can access all configured cities.
- Admin, Analyst and Viewer users can access only their assigned cities.
- A user with no assigned cities receives no weather records.
- A selected dashboard city further narrows the user's permitted city scope.
- Query functions apply the scope in SQL; dashboard filtering alone is not the security boundary.
- Cache keys include user/access scope to prevent one user's cached results from being served to another user.

The city assignment relationship is stored in `user_city_access`. The invitation record also stores the initial `city_id` to be assigned when the invitee activates the account.

### User invitations and activation

The invitation service supports an administrator-driven account creation workflow:

1. An authorized administrator supplies the invitee's email, role and initial city.
2. The service validates the role and city.
3. An administrator may invite users only into cities assigned to that administrator.
4. A Super Admin may select any existing city.
5. The application generates a high-entropy invitation token and a six-digit OTP.
6. The database stores hashes of the token and OTP rather than their plain values.
7. The invitee receives an email containing the activation link and OTP.
8. The invitee verifies the OTP and creates their own password.
9. Account activation creates the user and initial city assignment in the database.

Current expiry settings are 24 hours for the invitation and 10 minutes for the OTP. The OTP verification process is configured for a maximum of five attempts.

If email delivery fails, the service attempts to revoke the newly created invitation. The administrator-facing invitation workflow and end-to-end SMTP delivery should be verified in the running application before treating the entire workflow as production-ready.

### Password and account security

The activation service enforces a minimum password length of 12 characters and a maximum of 72 UTF-8 bytes to remain compatible with the configured password hashing approach. Passwords are hashed before storage. Invitation tokens and OTPs are hashed before persistence.

Do not grant privileges based solely on user-submitted form values. Authorization must be checked in service functions and protected data queries.

## 14. Initial Administrator Provisioning

A first Super Admin account must be provisioned through a controlled, trusted process. Do not rely on a public signup form to create privileged users.

The former example identifier `admin@example.com` is not a guaranteed pre-created account. Do not assume that a default account or password exists in a newly created database.

Never hard-code initial administrator credentials or commit them to source control.

## 15. Testing

Run unit tests:

```bash
python -m pytest -v tests/unit/
```

Run integration tests:

```bash
python -m pytest -v tests/integration/
```

Run the full suite:

```bash
python -m pytest -v
```

Compile the application modules:

```bash
python -m compileall -q src dashboard
```

Relevant access-control tests should cover at least:

- Super Admin access to all cities.
- Admin, Analyst and Viewer access to assigned cities only.
- No weather access when a user has no city assignments.
- City filters cannot expand a user's permitted scope.
- Exports use the same city scope as dashboard queries.
- Cache entries are isolated by user/access scope.
- Administrators cannot assign cities outside their own scope.
- OTP verification is required before invitation activation.
- Activation assigns the invitation's initial city.

Integration tests require a configured test database. Do not run destructive tests against production data.

## 16. Data Quality

The pipeline's validation and data-quality reporting address measurement integrity, including missing timestamps, missing city information, invalid temperature or humidity values, negative wind or precipitation measurements, and duplicate city/timestamp observations.

The precise validation rules are implemented in `src/validation/` and the SQL checks. Keep documentation aligned with those implementations when validation thresholds change.

## 17. Logging and Monitoring

Python logging is used for application and pipeline diagnostics. The project also persists ingestion execution information in PostgreSQL. Confirm the configured log path and database table names from the active configuration/schema rather than assuming that local and deployed environments use identical paths.

Do not log passwords, invitation tokens, OTP values, SMTP credentials or database secrets.

## 18. Data Sources

- Forecast API: https://api.open-meteo.com/v1/forecast
- Historical archive API: https://archive-api.open-meteo.com/v1/archive
- Provider documentation: https://open-meteo.com/

Observe the provider's applicable API usage requirements and data terms.

## 19. Project Status

This is an actively developed project. The weather ETL pipeline, PostgreSQL integration, dashboard query layer, role permissions, city-level query scoping, user city assignments and invitation/OTP service have been developed incrementally.

The following should be treated as verification or follow-up work unless confirmed complete in the current branch:

- Full end-to-end invitation UI and SMTP verification.
- First-run Super Admin provisioning procedure.
- Complete audit-log implementation and review interface.
- Production-grade session hardening and login rate limiting.
- Production deployment, cloud infrastructure and operational monitoring.
- Final verification of all documentation against the deployed configuration.

See `CHANGELOG.md` for the development history and planned work.
