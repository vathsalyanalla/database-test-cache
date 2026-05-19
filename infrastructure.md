# Collaborative Platform PostgreSQL Schema

This project provisions the core database schema for a collaborative platform using PostgreSQL. It works with managed PostgreSQL providers such as Neon, Supabase, or Azure Database for PostgreSQL Flexible Server.

Recommended beginner path: use Neon or Supabase free tier because they provide hosted PostgreSQL quickly and usually require less networking setup than Azure.

## Project Structure

```text
.
├── schema.sql
├── test_connection.py
├── insert_test_data.py
├── query_test_data.py
├── requirements.txt
├── .env
└── infrastructure.md
```

## Files

- `schema.sql`: Creates tables, constraints, triggers, indexes, sample rows, and verification queries.
- `test_connection.py`: Checks whether Python can connect to PostgreSQL.
- `insert_test_data.py`: Runs `schema.sql` and inserts additional test data.
- `query_test_data.py`: Fetches and displays joined records.
- `requirements.txt`: Python dependencies.
- `.env.example`: Template for database connection settings.

## Database Tables

The schema creates:

- `users`
- `workspaces`
- `repositories`
- `files`
- `ai_suggestions`

Each table includes:

- UUID primary keys
- Foreign keys for relationships
- `NOT NULL` constraints
- Unique constraints for natural duplicate prevention
- `created_at` and `updated_at` timestamps
- Indexes for common lookup and join patterns

## Masked PostgreSQL Connection String

Use this shape for a connection string. Replace the masked values with your real provider values:

You can put this into `.env` as:

```text
DATABASE_URL=postgresql://postgresql:OSCOWL@123@postgresqldatabasevathsalya.postgres.database.azure.com:5432/postgres

```

Or use separate values:

```text
PGHOST=postgresqldatabasevathsalya.postgres.database.azure.com
PGPORT=5432
PGDATABASE=postgres
PGUSER=postgresql
PGPASSWORD=OSCOWL@123
PGSSLMODE=require
```

## Managed PostgreSQL Setup Options

### Option A: Neon Free Tier

1. Create a free Neon account.
2. Create a new project.
3. Copy the PostgreSQL connection string from the Neon dashboard.
4. Make sure the connection string includes `sslmode=require`.
5. Put the connection string in your `.env` file as `DATABASE_URL`.

Neon generally allows secure external access with SSL by default, so you usually do not need to configure a separate firewall rule.

### Option B: Supabase Free Tier

1. Create a free Supabase account.
2. Create a new project.
3. Go to Project Settings, then Database.
4. Copy the connection string for PostgreSQL.
5. Replace the password placeholder with your database password.
6. Add `sslmode=require` if your copied string does not already include it.
7. Put the connection string in your `.env` file as `DATABASE_URL`.

Supabase projects are externally reachable with the right credentials and SSL settings. Keep your database password private.

### Option C: Azure Database for PostgreSQL Flexible Server

1. Create an Azure Database for PostgreSQL Flexible Server.
2. Choose PostgreSQL version 15 or newer if available.
3. Create a database named `collab_platform`.
4. In Networking, allow access from your client IP address.
5. Enable public access only if appropriate for your use case.
6. Use SSL by setting `PGSSLMODE=require` or appending `?sslmode=require`.

Azure firewall note: add your current public IP address under the server networking firewall rules. For production, avoid broad ranges such as `0.0.0.0/0`.

## Local Setup

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Create your real environment file:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and add your managed PostgreSQL credentials.

## Run the Scripts

Test the connection:

```powershell
python test_connection.py
```

Expected output:

```text
Connection successful.
PostgreSQL version: PostgreSQL 16.x ...
```

Create schema and insert sample data:

```powershell
python insert_test_data.py
```

Expected output:

```text
Schema created and test data inserted.
users: 2 row(s)
workspaces: 1 row(s)
repositories: 2 row(s)
files: 2 row(s)
ai_suggestions: 2 row(s)
```

Query test data:

```powershell
python query_test_data.py
```

Expected output:

```text
Workspace Repository Files
--------------------------
owner_email: ada@example.com
workspace_name: Research Lab
repository_name: collab-platform
default_branch: main
file_path: src/app.py
language: python

AI Suggestions
--------------
file_path: README.md
suggestion_text: Add a quickstart section for new contributors.
status: pending
suggested_by_email: grace@example.com
```

## Run SQL Manually

If you use `psql`, run:

```powershell
psql "postgresql://your_user:your_password@your-host.example.com:5432/collab_platform?sslmode=require" -f schema.sql
```

## Important Schema Details

Primary keys:

```sql
id UUID PRIMARY KEY DEFAULT gen_random_uuid()
```

Foreign keys:

```sql
owner_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE
workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE
repository_id UUID NOT NULL REFERENCES repositories(id) ON DELETE CASCADE
file_id UUID NOT NULL REFERENCES files(id) ON DELETE CASCADE
```

Unique constraints:

```sql
users.email UNIQUE
workspaces.slug UNIQUE
UNIQUE (owner_id, name)
UNIQUE (workspace_id, name)
UNIQUE (repository_id, path)
```

Indexes:

```sql
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_workspaces_owner_id ON workspaces(owner_id);
CREATE INDEX IF NOT EXISTS idx_workspaces_slug ON workspaces(slug);
CREATE INDEX IF NOT EXISTS idx_repositories_workspace_id ON repositories(workspace_id);
CREATE INDEX IF NOT EXISTS idx_files_repository_id ON files(repository_id);
CREATE INDEX IF NOT EXISTS idx_files_created_by ON files(created_by);
CREATE INDEX IF NOT EXISTS idx_files_path ON files(path);
CREATE INDEX IF NOT EXISTS idx_ai_suggestions_file_id ON ai_suggestions(file_id);
CREATE INDEX IF NOT EXISTS idx_ai_suggestions_suggested_by ON ai_suggestions(suggested_by);
CREATE INDEX IF NOT EXISTS idx_ai_suggestions_status ON ai_suggestions(status);
```

## Verification Queries

Check relationships:

```sql
SELECT
  u.email AS owner_email,
  w.name AS workspace_name,
  r.name AS repository_name,
  f.path AS file_path,
  f.language
FROM users u
JOIN workspaces w ON w.owner_id = u.id
JOIN repositories r ON r.workspace_id = w.id
JOIN files f ON f.repository_id = r.id
ORDER BY w.created_at DESC;
```

Check constraints:

```sql
SELECT
  conrelid::regclass AS table_name,
  conname AS constraint_name,
  contype AS constraint_type
FROM pg_constraint
WHERE conrelid::regclass::text IN (
  'users',
  'workspaces',
  'repositories',
  'files',
  'ai_suggestions'
)
ORDER BY table_name, constraint_name;
```

Check indexes:

```sql
SELECT
  tablename,
  indexname,
  indexdef
FROM pg_indexes
WHERE schemaname = 'public'
  AND tablename IN ('users', 'workspaces', 'repositories', 'files', 'ai_suggestions')
ORDER BY tablename, indexname;
```

## Firewall and Access Rules

- Neon: usually no client IP firewall rule is needed for normal hosted access; require SSL and strong credentials.
- Supabase: usually no client IP firewall rule is needed for normal hosted access; require SSL and keep credentials private.
- Azure Flexible Server: add your current public IP address in Networking firewall rules. Keep the rule as narrow as possible.
- Production guidance: avoid opening the database to every IP address. Prefer private networking, restricted IP ranges, rotating passwords, and least-privilege database users.

## Troubleshooting

If connection fails:

- Confirm `.env` exists and contains the right values.
- Confirm the database host and port are correct.
- Confirm your provider requires `sslmode=require`.
- Confirm your IP address is allowed if using Azure.
- Confirm your database password is copied exactly.

If schema creation fails:

- Make sure your database user has permission to create tables and extensions.
- `pgcrypto` is needed for UUID generation with `gen_random_uuid()`.
- Managed providers such as Neon, Supabase, and Azure commonly support `pgcrypto`.
