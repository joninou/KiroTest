# Database Setup Guide

This document describes how to configure and use the Team Mood Management system with persistent database storage.

## Overview

The system supports two storage backends:

1. **In-Memory Storage** (Default): Data is stored in memory and lost when the application restarts. Useful for development and testing.
2. **PostgreSQL Storage**: Data is persisted to a PostgreSQL database. Recommended for production.

## Quick Start

### Using In-Memory Storage (Default)

No configuration needed. The application uses in-memory storage by default:

```bash
python src/server.py
```

### Using PostgreSQL Storage

#### 1. Install PostgreSQL

**macOS (using Homebrew):**
```bash
brew install postgresql
brew services start postgresql
```

**Ubuntu/Debian:**
```bash
sudo apt-get install postgresql postgresql-contrib
sudo systemctl start postgresql
```

**Windows:**
Download and install from https://www.postgresql.org/download/windows/

#### 2. Create Database and User

```bash
# Connect to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE team_mood_management;

# Create user
CREATE USER team_mood WITH PASSWORD 'your_secure_password';

# Grant privileges
ALTER ROLE team_mood SET client_encoding TO 'utf8';
ALTER ROLE team_mood SET default_transaction_isolation TO 'read committed';
ALTER ROLE team_mood SET default_transaction_deferrable TO on;
ALTER ROLE team_mood SET default_transaction_read_only TO off;
GRANT ALL PRIVILEGES ON DATABASE team_mood_management TO team_mood;

# Exit psql
\q
```

#### 3. Configure Environment Variables

Create a `.env` file in the project root:

```bash
# Storage Configuration
STORAGE_TYPE=postgres

# Database Configuration
DB_TYPE=postgresql
DB_HOST=localhost
DB_PORT=5432
DB_NAME=team_mood_management
DB_USER=team_mood
DB_PASSWORD=your_secure_password
DB_POOL_SIZE=10
DB_MAX_OVERFLOW=20
DB_ECHO=false
```

Or copy from the template:
```bash
cp .env.example .env
# Edit .env with your database credentials
```

#### 4. Initialize Database Schema

```bash
python -c "from src.storage.init_db import initialize_database; initialize_database()"
```

This creates all required tables in the database.

#### 5. Start the Application

```bash
python src/server.py
```

## Configuration Options

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `STORAGE_TYPE` | `memory` | Storage backend: `memory` or `postgres` |
| `DB_TYPE` | `postgresql` | Database type: `postgresql`, `mysql`, or `sqlite` |
| `DB_HOST` | `localhost` | Database host |
| `DB_PORT` | `5432` | Database port |
| `DB_NAME` | `team_mood_management` | Database name |
| `DB_USER` | `postgres` | Database user |
| `DB_PASSWORD` | `` | Database password |
| `DB_POOL_SIZE` | `10` | Connection pool size |
| `DB_MAX_OVERFLOW` | `20` | Maximum overflow connections |
| `DB_ECHO` | `false` | Enable SQL query logging |
| `DB_PATH` | `team_mood_management.db` | SQLite database file path |

### Connection Pooling

The system uses SQLAlchemy connection pooling for efficient database access:

- **Pool Size**: Number of connections to keep in the pool (default: 10)
- **Max Overflow**: Additional connections allowed beyond pool size (default: 20)
- **Pool Pre-ping**: Verifies connections before using them (enabled by default)

For production, adjust these based on your expected concurrent users:

```bash
# For high-traffic applications
DB_POOL_SIZE=20
DB_MAX_OVERFLOW=40
```

## Database Schema

The system creates three main tables:

### mood_checkins
Stores daily mood submissions from team members.

```sql
CREATE TABLE mood_checkins (
    id VARCHAR(36) PRIMARY KEY,
    team_id VARCHAR(36) NOT NULL,
    team_member_id VARCHAR(36) NOT NULL,
    emoji VARCHAR(10) NOT NULL,
    numeric_value INTEGER NOT NULL,
    timestamp DATETIME NOT NULL,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    INDEX idx_team_member_date (team_member_id, timestamp),
    INDEX idx_team_date (team_id, timestamp)
);
```

### team_members
Stores team member information.

```sql
CREATE TABLE team_members (
    id VARCHAR(36) PRIMARY KEY,
    team_id VARCHAR(36) NOT NULL,
    user_id VARCHAR(36) NOT NULL,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    joined_at DATETIME NOT NULL,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    INDEX idx_team_active (team_id, is_active)
);
```

### alerts
Stores team mood alerts.

```sql
CREATE TABLE alerts (
    id VARCHAR(36) PRIMARY KEY,
    team_id VARCHAR(36) NOT NULL,
    triggered_at DATETIME NOT NULL,
    current_average FLOAT NOT NULL,
    below_threshold_count INTEGER NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    cleared_at DATETIME,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    INDEX idx_team_status (team_id, status)
);
```

## Switching Storage Backends

### From In-Memory to PostgreSQL

1. Set up PostgreSQL (see steps above)
2. Update `.env` file with `STORAGE_TYPE=postgres`
3. Run database initialization: `python -c "from src.storage.init_db import initialize_database; initialize_database()"`
4. Restart the application

### From PostgreSQL to In-Memory

1. Update `.env` file with `STORAGE_TYPE=memory`
2. Restart the application

**Note**: Switching from PostgreSQL to in-memory will lose all data in the database.

## Backup and Restore

### PostgreSQL Backup

```bash
# Full database backup
pg_dump -U team_mood -h localhost team_mood_management > backup.sql

# Compressed backup
pg_dump -U team_mood -h localhost team_mood_management | gzip > backup.sql.gz
```

### PostgreSQL Restore

```bash
# Restore from backup
psql -U team_mood -h localhost team_mood_management < backup.sql

# Restore from compressed backup
gunzip -c backup.sql.gz | psql -U team_mood -h localhost team_mood_management
```

## Troubleshooting

### Connection Refused

**Error**: `psycopg2.OperationalError: could not connect to server`

**Solution**:
1. Verify PostgreSQL is running: `pg_isready -h localhost -p 5432`
2. Check database credentials in `.env`
3. Verify database exists: `psql -U postgres -l`

### Authentication Failed

**Error**: `psycopg2.OperationalError: FATAL: password authentication failed`

**Solution**:
1. Verify password in `.env` matches database user password
2. Reset password: `ALTER USER team_mood WITH PASSWORD 'new_password';`

### Database Does Not Exist

**Error**: `psycopg2.OperationalError: database "team_mood_management" does not exist`

**Solution**:
1. Create database: `createdb -U postgres team_mood_management`
2. Or use the setup steps above

### Tables Not Created

**Error**: `psycopg2.ProgrammingError: relation "mood_checkins" does not exist`

**Solution**:
1. Run database initialization: `python -c "from src.storage.init_db import initialize_database; initialize_database()"`
2. Verify tables exist: `psql -U team_mood -d team_mood_management -c "\dt"`

## Performance Tuning

### Indexes

The system automatically creates indexes on frequently queried columns:

- `mood_checkins`: Indexed by (team_member_id, timestamp) and (team_id, timestamp)
- `team_members`: Indexed by (team_id, is_active)
- `alerts`: Indexed by (team_id, status)

### Query Optimization

For large datasets, consider:

1. **Archiving old data**: Move mood check-ins older than 1 year to an archive table
2. **Partitioning**: Partition mood_checkins table by date for faster queries
3. **Materialized views**: Create views for common dashboard queries

### Connection Pool Tuning

Monitor connection usage and adjust pool size:

```bash
# Check active connections
psql -U postgres -c "SELECT count(*) FROM pg_stat_activity WHERE datname = 'team_mood_management';"
```

## Testing with Database

### Running Tests with PostgreSQL

```bash
# Set environment to use PostgreSQL
export STORAGE_TYPE=postgres
export DB_NAME=team_mood_management_test

# Run tests
pytest tests/
```

### Running Tests with In-Memory Storage

```bash
# Set environment to use in-memory storage
export STORAGE_TYPE=memory

# Run tests
pytest tests/
```

## Production Deployment

For production deployment:

1. **Use PostgreSQL**: Never use in-memory storage in production
2. **Enable SSL**: Configure PostgreSQL to use SSL connections
3. **Set up backups**: Implement automated daily backups
4. **Monitor connections**: Set up alerts for connection pool exhaustion
5. **Use connection pooling**: PgBouncer or similar for connection management
6. **Enable query logging**: Monitor slow queries and optimize as needed

Example production `.env`:

```bash
STORAGE_TYPE=postgres
DB_TYPE=postgresql
DB_HOST=prod-db.example.com
DB_PORT=5432
DB_NAME=team_mood_management
DB_USER=team_mood_prod
DB_PASSWORD=<secure_password>
DB_POOL_SIZE=20
DB_MAX_OVERFLOW=40
DB_ECHO=false
```

## Additional Resources

- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Connection Pooling Best Practices](https://wiki.postgresql.org/wiki/Number_Of_Database_Connections)
