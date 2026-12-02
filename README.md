
## Environment Configuration

1. Clone the repository.
2. Create a local environment file:

   ```bash
   cp .env.example .env
   ```

3. Update the database credentials and other configuration values in `.env`.
4. Start PostgreSQL using Docker Compose.
5. Run the pipeline:

   ```bash
   python -m src.main
   ```

The `.env` file contains local configuration and must never be committed to version control.
