#!/bin/bash
# AI Weekly - Celery Beat Launcher
# Story 1.10: Discovery Scheduler
#
# This script starts Celery Beat (the scheduler) for periodic tasks.
#
# Usage:
#   ./run_celery_beat.sh [--loglevel=info]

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

# Start Celery Beat
echo "="
echo "⏰ Starting Celery Beat (scheduler)..."
echo "   Schedule:"
echo "     - Reddit scraping: Every 6 hours (00:00, 06:00, 12:00, 18:00 UTC)"
echo "     - Twitter scraping: Every 2 hours"
echo "     - Full pipeline: Daily at midnight UTC"
echo "     - Priority updates: Every 6 hours (at :30)"
echo "   Log level: ${1:-info}"
echo "="

celery -A celery_app beat \
    --loglevel="${1:-info}"

echo "✅ Celery Beat stopped"
