#!/bin/sh
set -e

echo "=> Starting backend container..."

# Cloud Run injects PORT=8080; map it to SERVER_PORT so the app picks it up
export SERVER_PORT="${PORT:-${SERVER_PORT:-3000}}"

echo "=> Running database migrations..."
uv run alembic upgrade head
echo "✓ Migrations applied"

echo "=> Starting application on port $SERVER_PORT..."
exec uv run src/main.py
