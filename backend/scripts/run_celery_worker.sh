#!/bin/bash
# AI Weekly - Celery Worker Launcher
# Story 1.10: Discovery Scheduler
#
# This script starts the Celery worker that processes discovery tasks.
#
# Usage:
#   ./run_celery_worker.sh [--loglevel=info]

set -e

# Change to backend directory
cd "$(dirname "$0")/.."

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    echo "📦 Activating virtual environment..."
    source venv/bin/activate
fi

# Load environment variables
if [ -f ".env" ]; then
    echo "🔐 Loading environment variables..."
    export $(cat .env | grep -v '^#' | xargs)
fi

# Check required environment variables
if [ -z "$REDIS_URL" ]; then
    echo "❌ Error: REDIS_URL not set in .env"
    exit 1
fi

# Start Celery worker
echo "="
echo "🚀 Starting Celery worker..."
echo "   Queue: discovery"
echo "   Log level: ${1:-info}"
echo "="

celery -A celery_app worker \
    --loglevel="${1:-info}" \
    --queues=discovery \
    --concurrency=2 \
    --max-tasks-per-child=50 \
    --task-events

echo "✅ Celery worker stopped"
