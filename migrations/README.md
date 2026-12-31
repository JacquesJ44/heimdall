# Database migrations

Alembic manages schema changes separately from the Flask application. The
baseline was captured and tested against the development server's MariaDB
10.11 schema; it does not include data, database users, grants, or server
configuration. Compatibility with other server versions has not been verified.

Run commands from the repository root with the virtual environment active:

```powershell
python -m pip install -r requirements.txt
python -m alembic current
```

Alembic uses `DB_HOST`, `DB_USER`, `DB_PASSWORD`, and `DB_NAME`, just like the
application. Environment variables take precedence over the root `.env` file.
Use the SSH tunnel when the database is accessed through one. Never commit
credentials.

## Existing databases

Back up the database before making changes. Before marking an existing database
as being at the baseline:

1. Confirm the connection points to the intended server and database.
2. Compare its schema with `versions/af1a17775d45_initial_schema.py`, including
   tables, columns, defaults, indexes, foreign keys, charset, and collation.
   Check for additional tables, views, triggers, and routines as well. A
   schema-only dump or `SHOW CREATE TABLE` can help; do not commit a dump.
3. If anything differs, stop and resolve the differences before stamping. The
   development and production schemas have not been assumed to match.
4. Only after verification, mark the baseline revision:

   ```powershell
   python -m alembic stamp af1a17775d45
   ```

`stamp` records a revision; it does not check or modify the application schema.
Do not use `stamp head` on an existing database to bypass later migrations.
After stamping, review and apply any later revisions with:

```powershell
python -m alembic upgrade head
```

## New databases

Create an empty MariaDB database and configure its connection, then run:

```powershell
python -m alembic upgrade head
```

The baseline creates tables but no accounts or sample data. Its online upgrade
refuses a database containing existing tables or views, although Alembic may
create an empty `alembic_version` table before the check. The baseline cannot
be downgraded automatically.

## Future changes

Create a revision with `python -m alembic revision -m "describe change"`, then
write and review its `upgrade` and `downgrade` operations. The application uses
raw SQL, not SQLAlchemy models, so model-based autogeneration is not configured.
Test each migration on development before applying it to production. MariaDB
DDL can commit implicitly; a failed migration may leave partial schema changes,
so keep a restorable backup and inspect the database before retrying.

`python -m alembic upgrade head --sql` prints SQL without connecting; offline
SQL generation cannot check whether the target database is empty.
