#!/bin/sh

echo "Waiting for PostgreSQL..."

until alembic upgrade head
do
    echo "Database not ready. Retrying in 2 seconds..."
    sleep 2
done

echo "Database ready."

exec uvicorn app.main:app --host 0.0.0.0 --port 8000