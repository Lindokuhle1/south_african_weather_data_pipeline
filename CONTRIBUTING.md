# Contributing

## Development Setup

1. Clone the repository.
2. Create and activate a Python virtual environment.
3. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Create a local `.env` file using `.env.example` as a template.
5. Start PostgreSQL:

   ```bash
   docker compose up -d
   ```

6. Initialise the database using the project's database migration instructions.

## Development Standards

- Follow PEP 8 conventions.
- Use meaningful variable and function names.
- Keep extraction, transformation, validation, and loading responsibilities separate.
- Use parameterised SQL queries.
- Keep credentials and secrets out of source control.
- Add tests for new functionality.

## Testing

Run the unit tests:

```bash
python -m pytest -v tests/unit/
```

Run the integration tests:

```bash
python -m pytest -v tests/integration/
```

Run the complete test suite:

```bash
python -m pytest -v
```

## Pull Requests

Before submitting changes:

1. Run the relevant tests.
2. Confirm that no credentials or local environment files are included.
3. Update documentation when behaviour or configuration changes.
4. Provide a clear description of the change.