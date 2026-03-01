#!/bin/bash
# AI Weekly - Celery Development Mode
# Story 1.10: Discovery Scheduler
#
# This script starts both worker and beat in a single process for development.
# NOT RECOMMENDED FOR PRODUCTION - use separate worker and beat processes.
#
# Usage:
#   ./run_celery_dev.sh [--loglevel=debug]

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

# Start Celery with both worker and beat
echo "="
echo "🚀 Starting Celery (worker + beat) in DEVELOPMENT mode..."
echo "   ⚠️  Not recommended for production!"
echo "   Log level: ${1:-debug}"
echo "="

celery -A celery_app worker \
    --beat \
    --loglevel="${1:-debug}" \
    --queues=discovery \
    --concurrency=1

echo "✅ Celery stopped"
