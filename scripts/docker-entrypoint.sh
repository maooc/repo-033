#!/bin/bash

set -e

echo "Initializing PostgreSQL data directory with UTF-8 encoding..."
su - postgres -c "/usr/lib/postgresql/15/bin/initdb -D /var/lib/postgresql/15/main -E UTF8 --locale=C"

echo "Starting PostgreSQL..."
su - postgres -c "/usr/lib/postgresql/15/bin/postgres -D /var/lib/postgresql/15/main" &

echo "Waiting for PostgreSQL to be ready..."
until pg_isready -h 127.0.0.1 -p 5432 -U postgres >/dev/null 2>&1; do
    sleep 1
done

echo "PostgreSQL is ready."

echo "Creating database if not exists..."
su - postgres -c "psql -tAc \"SELECT 1 FROM pg_database WHERE datname = 'seal_system'\"" | grep -q 1 || su - postgres -c "createdb -E UTF8 seal_system"

echo "Running database migrations and seed data..."
python -m scripts.init_db

echo "Starting FastAPI server..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000