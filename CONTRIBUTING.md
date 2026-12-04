# Contributing

Thank you for contributing to the South African Weather Data Pipeline. Keep changes focused, testable and consistent with the existing architecture.

## Development setup

1. Clone the repository and enter the project directory.
2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Create a local environment file:

   ```bash
   cp .env.example .env
   ```

5. Configure the database and application settings locally.
6. Start the PostgreSQL service:

   ```bash
   docker compose up -d
   docker compose ps
   ```

7. Initialise or migrate the database using the instructions for the current branch. Review `migrations/README` and the SQL migration directory before applying changes.

Do not commit `.env`, database dumps containing real user data, credentials, invitation tokens or OTP values.

## Architecture and coding standards

- Follow PEP 8 and use descriptive names.
- Keep extraction, transformation, validation and loading responsibilities separate.
- Keep Streamlit presentation code separate from authentication, authorization and data-access logic.
- Put reusable business rules in service modules.
- Keep database access in repository/query modules.
- Use parameterised SQL; do not interpolate untrusted values into SQL strings.
- Use database transactions for operations that must succeed or fail as a unit.
- Avoid duplicating permission or city-scope checks in multiple inconsistent places.
- Treat the service and query layers as security boundaries. UI restrictions are not authorization.
- Do not log credentials, passwords, invitation tokens, OTP values or secrets.
- Update documentation when behaviour, schema, configuration or operational procedures change.

## Authorization requirements

Changes affecting user management or weather data access must preserve the current access model:

- Super Admin has the highest administrative privileges.
- Admin can manage ordinary users but cannot assign elevated administrator roles.
- Admins can invite or assign users only within their own city scope.
- Analysts and Viewers can access only their assigned cities.
- Users with no city assignments must not receive unrestricted access.
- Every dashboard query and export must enforce the authenticated user's city scope.
- Cache keys must not allow data to leak across users or access scopes.

Add tests for both allowed and denied operations. Test service-layer authorization directly; do not test only whether a UI control is visible.

## Invitation and activation requirements

Invitation changes must preserve these rules:

- Validate the email, role and selected city.
- Validate that the city exists.
- Enforce the inviter's role and city permissions in the service layer.
- Store token and OTP hashes, not plain credentials.
- Require successful OTP verification before account activation.
- Enforce invitation and OTP expiry.
- Apply the invitation's initial city assignment when activating the account.
- Revoke an invitation, where possible, if email delivery fails.
- Never expose an invitee's password to the administrator.

## Database changes

- Review existing SQL and Alembic migrations before adding a schema change.
- Prefer forward, explicit migrations.
- Avoid editing an already-applied migration in a way that would make existing databases inconsistent.
- Include foreign keys, uniqueness constraints and indexes where required by the data model.
- Test migration behaviour against a disposable development/test database.
- Document the correct migration order and any required backfill.

## Testing

Run relevant unit tests:

```bash
python -m pytest -v tests/unit/
```

Run integration tests:

```bash
python -m pytest -v tests/integration/
```

Run the complete suite:

```bash
python -m pytest -v
```

Compile Python modules:

```bash
python -m compileall -q src dashboard
```

For database-dependent tests, use the configured test database. Never run destructive integration tests against production data.

## Pull request checklist

Before submitting a change:

1. Explain the problem and the intended behaviour.
2. Keep the change focused and consistent with the existing architecture.
3. Add or update unit tests.
4. Add or update integration tests where database behaviour changes.
5. Run the relevant test suite and report the result.
6. Check that no secrets, local databases or generated files are included.
7. Update README, architecture documentation and changelog when applicable.
8. Identify any incomplete work or manual verification still required.

## Reporting issues

Include the relevant command, error output, expected behaviour and actual behaviour. Remove credentials, personal data, tokens and OTPs from logs before sharing them.
