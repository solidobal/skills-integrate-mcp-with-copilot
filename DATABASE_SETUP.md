# Database Setup Guide

## Overview

The Mergington High School Activities API now uses SQLite for persistent data storage instead of in-memory storage.

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Database (Optional)

By default, the app uses SQLite. To use a different database:

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env to configure your database
nano .env
```

### 3. Run the Application

```bash
cd src
python -m uvicorn app:app --reload
```

The database will be automatically initialized on first run with:
- All 9 initial activities
- Initial participant enrollments
- Database tables (activities and enrollments)

## Database Features

### Models

#### Activity
- `id`: Unique activity identifier
- `name`: Activity name (unique)
- `description`: Activity description
- `schedule`: When the activity meets
- `max_participants`: Maximum number of students
- `created_at`: Creation timestamp
- `updated_at`: Last update timestamp
- `deleted_at`: Soft delete timestamp (NULL if active)

#### Enrollment
- `id`: Unique enrollment identifier
- `activity_id`: Foreign key to Activity
- `student_email`: Student's email address
- `enrolled_at`: When student enrolled
- `deleted_at`: Soft delete timestamp (NULL if active)

### Soft Deletes

The API implements soft deletes using the `deleted_at` field:
- Records are never actually deleted from the database
- `deleted_at` is set to the deletion timestamp
- Deleted records are excluded from queries
- Maintains audit trail of all changes

## Database File

By default, SQLite creates a `mergington_activities.db` file in the `src/` directory.

```bash
# View database contents (requires sqlite3)
sqlite3 src/mergington_activities.db

# Example queries
.tables
SELECT * FROM activities;
SELECT * FROM enrollments;
```

## Supported Databases

The app supports any SQLAlchemy-compatible database:

### SQLite (Default)
```
DATABASE_URL=sqlite:///./mergington_activities.db
```

### PostgreSQL
```
# Install: pip install psycopg2-binary
DATABASE_URL=postgresql://user:password@localhost:5432/mergington_activities
```

### MySQL
```
# Install: pip install mysqlclient
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/mergington_activities
```

## Data Persistence

### Before (In-Memory)
- All data was stored in Python dictionaries
- Data was lost when server restarted
- Could only handle development/testing

### After (Database)
- All data is persisted to disk
- Data survives server restarts
- Can handle production use
- Audit trail of all changes via soft deletes

## API Changes

The API endpoints remain the same, but now backed by database:

```
GET  /activities                        - Get all activities
POST /activities/{activity_name}/signup - Sign up for activity
DELETE /activities/{activity_name}/unregister - Unregister from activity
```

## Troubleshooting

### Database Lock Issues
If you get a "database is locked" error with SQLite:
- Close other processes accessing the database
- Try using PostgreSQL for production use

### Missing Import
If you get an import error for `schemas`:
- Ensure you're running from the `src/` directory
- Or add the `src/` directory to PYTHONPATH

## Migration Path

For future schema changes, consider using Alembic:

```bash
# Initialize Alembic
alembic init alembic

# Create a migration
alembic revision --autogenerate -m "Add new field"

# Apply migrations
alembic upgrade head
```
