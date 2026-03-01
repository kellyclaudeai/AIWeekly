#!/bin/bash
# AI Weekly - Start Testing Celery Worker
# Story 2.10: Testing Agent Orchestration
#
# Usage: ./scripts/start_testing_worker.sh
#
# This worker handles testing orchestration tasks with concurrency limit of 3
# (max 3 Docker containers running in parallel)

set -e

echo "Starting Celery testing worker..."
echo "Concurrency: 3 (max 3 Docker containers in parallel)"
echo "Queue: testing"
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

# Start Celery worker
# -c 3: concurrency of 3 workers (max 3 Docker containers)
# -Q testing: only process tasks from 'testing' queue
# --loglevel=info: log level
celery -A celery_app worker \
    -c 3 \
    -Q testing \
    --loglevel=info \
    --time-limit=900 \
    --soft-time-limit=840 \
    -n testing-worker@%h
