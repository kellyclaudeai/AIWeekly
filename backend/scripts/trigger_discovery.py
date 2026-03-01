#!/usr/bin/env python3
"""
AI Weekly - Manual Discovery Trigger CLI
Story 1.10: Discovery Scheduler

Manually trigger discovery pipelines for testing or on-demand execution.

Usage:
    # Trigger Reddit scraping
    python trigger_discovery.py reddit
    
    # Trigger Twitter scraping
    python trigger_discovery.py twitter
    
    # Trigger full pipeline (Reddit + Twitter)
    python trigger_discovery.py full
    
    # Update priority scores
    python trigger_discovery.py priorities
    
    # Check task status
    python trigger_discovery.py status <task_id>
"""

import sys
import os
import argparse
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from celery_app import app
from tasks.discovery_pipeline import (
    scrape_reddit_pipeline,
    scrape_twitter_pipeline,
    full_discovery_pipeline,
    update_tool_priorities
)


def trigger_pipeline(pipeline_name: str) -> str:
    """
    Trigger a discovery pipeline.
    
    Args:
        pipeline_name: One of 'reddit', 'twitter', 'full', 'priorities'
    
    Returns:
        Task ID
    """
    print("="*70)
    print(f"🚀 Triggering {pipeline_name} pipeline...")
    print(f"   Time: {datetime.now().isoformat()}")
    print("="*70)
    
    if pipeline_name == 'reddit':
        result = scrape_reddit_pipeline.delay()
    elif pipeline_name == 'twitter':
        result = scrape_twitter_pipeline.delay()
    elif pipeline_name == 'full':
        result = full_discovery_pipeline.delay()
    elif pipeline_name == 'priorities':
        result = update_tool_priorities.delay()
    else:
        raise ValueError(f"Unknown pipeline: {pipeline_name}")
    
    print(f"✅ Task submitted!")
    print(f"   Task ID: {result.id}")
    print(f"   Status: {result.status}")
    print()
    print("💡 Check status with:")
    print(f"   python trigger_discovery.py status {result.id}")
    print("="*70)
    
    return result.id


def check_task_status(task_id: str):
    """
    Check the status of a Celery task.
    
    Args:
        task_id: Celery task ID
    """
    from celery.result import AsyncResult
    
    result = AsyncResult(task_id, app=app)
    
    print("="*70)
    print(f"📊 Task Status: {task_id}")
    print("="*70)
    print(f"   State: {result.state}")
    print(f"   Ready: {result.ready()}")
    print(f"   Successful: {result.successful() if result.ready() else 'N/A'}")
    
    if result.ready():
        if result.successful():
            print(f"   Result: {result.result}")
        else:
            print(f"   Error: {result.info}")
    else:
        print(f"   Info: {result.info}")
    
    print("="*70)


def list_scheduled_tasks():
    """List all scheduled tasks from Celery Beat"""
    print("="*70)
    print("⏰ Scheduled Tasks (Celery Beat)")
    print("="*70)
    
    schedule = app.conf.beat_schedule
    
    for task_name, config in schedule.items():
        print(f"\n📅 {task_name}")
        print(f"   Task: {config['task']}")
        print(f"   Schedule: {config['schedule']}")
    
    print("\n" + "="*70)


def main():
    parser = argparse.ArgumentParser(
        description='Manually trigger AI Weekly discovery pipelines',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python trigger_discovery.py reddit          # Trigger Reddit scraping
  python trigger_discovery.py twitter         # Trigger Twitter scraping
  python trigger_discovery.py full            # Trigger full pipeline
  python trigger_discovery.py priorities      # Update priority scores
  python trigger_discovery.py status <id>     # Check task status
  python trigger_discovery.py schedule        # List scheduled tasks
        """
    )
    
    parser.add_argument(
        'action',
        choices=['reddit', 'twitter', 'full', 'priorities', 'status', 'schedule'],
        help='Action to perform'
    )
    
    parser.add_argument(
        'task_id',
        nargs='?',
        help='Task ID (required for status check)'
    )
    
    args = parser.parse_args()
    
    try:
        if args.action == 'status':
            if not args.task_id:
                print("❌ Error: task_id required for status check")
                print("Usage: python trigger_discovery.py status <task_id>")
                return 1
            check_task_status(args.task_id)
        
        elif args.action == 'schedule':
            list_scheduled_tasks()
        
        else:
            trigger_pipeline(args.action)
        
        return 0
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
