#!/bin/bash
set -e  # Exit immediately if a command exits with a non-zero status

echo "Checking Django configuration..."
python manage.py check

echo "Checking database migration status..."
python manage.py showmigrations

# ✅ Apply database migrations
echo "Applying database migrations..."
python manage.py migrate --noinput

# ✅ Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput

# ✅ Start Celery Worker in the background
echo "Starting Celery worker..."
celery -A Pixel worker \
  --loglevel=info \
  --pool=solo \
  --max-tasks-per-child=5 \
  --max-memory-per-child=100000 &

# Start Daphne on the port provided by the host.
echo "Starting Daphne (ASGI - WebSocket + HTTP)..."
exec daphne -b 0.0.0.0 -p "${PORT:-8000}" Pixel.asgi:application
