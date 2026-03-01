"""
AI Weekly - Celery Application Configuration
Story 1.10: Discovery Scheduler - Orchestration Job

This module configures Celery for background task scheduling and processing.

Features:
- Redis backend (Upstash)
- Scheduled tasks via Celery Beat
- Task monitoring and logging
- Error handling and retries

Usage:
    # Start Celery worker
    celery -A celery_app worker --loglevel=info
    
    # Start Celery beat (scheduler)
    celery -A celery_app beat --loglevel=info
    
    # Combined worker + beat (development only)
    celery -A celery_app worker --beat --loglevel=info
"""

import os
from celery import Celery
from celery.schedules import crontab
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Celery app
app = Celery('aiweekly')

# Configure broker and backend (Upstash Redis)
redis_url = os.getenv('REDIS_URL', 'redis://localhost:6379/0')

app.conf.update(
    # Broker settings
    broker_url=redis_url,
    result_backend=redis_url,
    
    # Task settings
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    
    # Task execution settings
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes max per task
    task_soft_time_limit=25 * 60,  # Soft limit at 25 minutes
    task_acks_late=True,  # Acknowledge task after completion (allows retries)
    worker_prefetch_multiplier=1,  # Process one task at a time
    
    # Result backend settings
    result_expires=3600,  # Results expire after 1 hour
    
    # Retry settings
    task_default_retry_delay=300,  # 5 minutes
    task_max_retries=3,
    
    # Beat schedule (periodic tasks)
    beat_schedule={
        # Reddit scraping every 6 hours
        'scrape-reddit-every-6-hours': {
            'task': 'tasks.discovery_pipeline.scrape_reddit_pipeline',
            'schedule': crontab(minute=0, hour='*/6'),  # 00:00, 06:00, 12:00, 18:00 UTC
        },
        
        # Twitter scraping every 2 hours
        'scrape-twitter-every-2-hours': {
            'task': 'tasks.discovery_pipeline.scrape_twitter_pipeline',
            'schedule': crontab(minute=0, hour='*/2'),  # Every 2 hours
        },
        
        # Full discovery pipeline once daily (combines both sources)
        'full-discovery-daily': {
            'task': 'tasks.discovery_pipeline.full_discovery_pipeline',
            'schedule': crontab(minute=0, hour=0),  # Daily at midnight UTC
        },
        
        # Priority scoring update every 6 hours
        'update-priorities-every-6-hours': {
            'task': 'tasks.discovery_pipeline.update_tool_priorities',
            'schedule': crontab(minute=30, hour='*/6'),  # :30 past the hour, every 6h
        },
        
        # Testing orchestration - daily at 06:00 UTC (Story 2.10)
        'queue-daily-tests': {
            'task': 'tasks.testing_orchestration.queue_daily_tests',
            'schedule': crontab(minute=0, hour=6),  # Daily at 06:00 UTC
        },
    },
)

# Auto-discover tasks in the tasks module
app.autodiscover_tasks(['tasks'])

# Task routes (optional - direct specific tasks to specific queues)
app.conf.task_routes = {
    'tasks.discovery_pipeline.*': {'queue': 'discovery'},
    'tasks.testing_orchestration.*': {'queue': 'testing'},
}

# Worker concurrency settings (Story 2.10)
# For testing tasks: limit to 3 concurrent workers (3 Docker containers max)
app.conf.worker_concurrency = 3

# Logging configuration
app.conf.worker_hijack_root_logger = False  # Don't override root logger
app.conf.worker_log_format = '[%(asctime)s: %(levelname)s/%(processName)s] %(message)s'
app.conf.worker_task_log_format = (
    '[%(asctime)s: %(levelname)s/%(processName)s][%(task_name)s(%(task_id)s)] %(message)s'
)


if __name__ == '__main__':
    app.start()
