#!/bin/bash
# AI Weekly - Start Celery Flower Monitoring Dashboard
# Story 2.10: Testing Agent Orchestration
#
# Usage: ./scripts/start_flower.sh
#
# Flower will be accessible at http://localhost:5555
# In production, configure nginx to proxy /admin/tasks to Flower

set -e

echo "Starting Celery Flower monitoring dashboard..."
echo "Dashboard will be accessible at: http://localhost:5555"
echo ""

# Change to backend directory
cd "$(dirname "$0")/.."

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Load environment variables
if [ -f ".env" ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

# Start Flower
# --url_prefix=/admin/tasks for production deployment behind nginx
celery -A celery_app flower \
    --port=5555 \
    --url_prefix=/admin/tasks \
    --basic_auth="${FLOWER_USER:-admin}:${FLOWER_PASSWORD:-changeme}" \
    --max_tasks=10000 \
    --purge_offline_workers=60
