# Changelog

All notable project changes are recorded here. This project follows the general structure of [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added
- Role-based permission definitions for Super Admin, Admin, Analyst and Viewer roles.
- City-level access assignments through the `user_city_access` relationship.
- SQL-level city scoping across dashboard query functions.
- User invitation service with generated invitation tokens and six-digit OTPs.
- OTP hashing, expiry and attempt-limit handling.
- Account activation that requires OTP verification and assigns the invitation's initial city.
- Email delivery workflow for account invitations, with invitation revocation attempted when delivery fails.
- Unit and integration coverage for invitation and city-assignment behaviour.

### Changed
- Dashboard query functions accept explicit city access scope.
- Dashboard cache keys include user and access-scope information.
- User administration distinguishes ordinary user roles from elevated administrative roles.
- Invitation authorization validates city existence and restricts administrators to their assigned cities.

### Security
- Invitation tokens and OTPs are stored as hashes.
- Account passwords are hashed before persistence.
- Users with no city assignments do not receive unrestricted weather access.
- City restrictions are enforced in service/query layers rather than relying only on UI controls.

### Pending verification / planned
- Complete and verify the administrator invitation UI.
- Verify SMTP delivery and the full invite-to-activation flow in the running application.
- Finalise first-run Super Admin provisioning documentation and procedure.
- Complete audit-log implementation and review interface.
- Complete production session hardening, deployment and monitoring.

## [0.1.0] - 2026-12-02

### Added
- Open-Meteo API integration.
- Weather extraction for five South African cities.
- Pandas-based data transformation.
- Weather data quality validation.
- PostgreSQL database integration.
- City and weather measurement persistence.
- Ingestion execution tracking.
- Application logging.
- HTTP retry handling.
- Pipeline execution failure reporting.
- APScheduler daily execution.
- Environment-based configuration.
- `.env.example` configuration template.
- Project and system architecture documentation.
- Unit and integration tests.
- GitHub Actions continuous integration.
- Initial Alembic migration setup.

### Infrastructure
- Docker Compose PostgreSQL environment.
- PostgreSQL database schema.
- SQL data-quality checks.
