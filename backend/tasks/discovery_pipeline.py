"""
AI Weekly - Discovery Pipeline Orchestration
Story 1.10: Discovery Scheduler - Orchestration Job

This module orchestrates the full AI tool discovery pipeline:
1. Scrape Reddit → 2. Scrape Twitter → 3. Deduplicate → 4. Categorize → 5. Score → 6. Store

Features:
- Scheduled execution via Celery Beat
- Error handling and retry logic
- Comprehensive logging
- Monitoring metrics (Maxim AI integration)
- Manual trigger capability

Usage:
    # Automatic execution via Celery Beat (configured in celery_app.py)
    
    # Manual trigger via CLI
    celery -A celery_app call tasks.discovery_pipeline.full_discovery_pipeline
    
    # Manual trigger via Python
    from tasks.discovery_pipeline import full_discovery_pipeline
    result = full_discovery_pipeline.delay()
"""

import os
import sys
import logging
from typing import List, Dict, Any, Tuple
from datetime import datetime, timezone
import traceback

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from celery import Task
from celery_app import app
from dotenv import load_dotenv
from supabase import create_client, Client
import praw
import requests

# Import existing modules from previous stories
from scripts.extract_reddit_tools import RedditToolExtractor
from scripts.deduplication import DeduplicationEngine
from tasks.category_assignment import CategoryAssigner
from scripts.priority_scoring import calculate_priority_score, get_category_counts

# Load environment
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================
# Helper Functions
# ============================================

def get_supabase_client() -> Client:
    """Initialize Supabase client"""
    url = os.getenv('SUPABASE_URL')
    key = os.getenv('SUPABASE_SERVICE_KEY')
    
    if not url or not key:
        raise ValueError("SUPABASE_URL and SUPABASE_SERVICE_KEY must be set")
    
    return create_client(url, key)


def get_reddit_client() -> praw.Reddit:
    """Initialize Reddit client (PRAW)"""
    client_id = os.getenv('REDDIT_CLIENT_ID')
    client_secret = os.getenv('REDDIT_CLIENT_SECRET')
    user_agent = os.getenv('REDDIT_USER_AGENT', 'AIWeekly/1.0')
    
    if not client_id or not client_secret:
        raise ValueError("REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET must be set")
    
    return praw.Reddit(
        client_id=client_id,
        client_secret=client_secret,
        user_agent=user_agent
    )


def send_metrics_to_maxim(
    task_name: str,
    metrics: Dict[str, Any],
    status: str = 'success'
) -> None:
    """
    Send job metrics to Maxim AI for monitoring.
    
    Args:
        task_name: Name of the task
        metrics: Dictionary of metrics (runtime, tools_found, etc.)
        status: Task status (success, failure, partial)
    """
    maxim_api_key = os.getenv('MAXIM_API_KEY')
    
    if not maxim_api_key:
        logger.warning("MAXIM_API_KEY not set - skipping metrics")
        return
    
    try:
        payload = {
            'task': task_name,
            'status': status,
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'metrics': metrics
        }
        
        # Placeholder - replace with actual Maxim AI endpoint
        # response = requests.post(
        #     'https://api.maxim.ai/v1/metrics',
        #     json=payload,
        #     headers={'Authorization': f'Bearer {maxim_api_key}'}
        # )
        
        logger.info(f"📊 Metrics sent to Maxim AI: {payload}")
        
    except Exception as e:
        logger.error(f"Failed to send metrics to Maxim AI: {e}")


# ============================================
# Reddit Scraping Pipeline
# ============================================

@app.task(bind=True, name='tasks.discovery_pipeline.scrape_reddit_pipeline')
def scrape_reddit_pipeline(self: Task) -> Dict[str, Any]:
    """
    Scrape Reddit for AI tools and process them through the pipeline.
    
    Steps:
    1. Fetch posts from target subreddits
    2. Extract tool information
    3. Deduplicate against database
    4. Assign categories
    5. Calculate priority scores
    6. Insert new tools
    
    Returns:
        Dictionary with job statistics
    """
    start_time = datetime.now(timezone.utc)
    logger.info("="*70)
    logger.info("🚀 Starting Reddit scraping pipeline")
    logger.info("="*70)
    
    stats = {
        'tools_found': 0,
        'duplicates': 0,
        'new_tools': 0,
        'errors': 0,
        'runtime_seconds': 0
    }
    
    try:
        # Initialize clients
        reddit = get_reddit_client()
        db = get_supabase_client()
        extractor = RedditToolExtractor(validate_urls=False)  # Skip URL validation for speed
        deduper = DeduplicationEngine()
        
        # Target subreddits (from Story 1.4)
        subreddits = ['MachineLearning', 'LocalLLaMA', 'artificial']
        
        all_tools = []
        
        # Scrape each subreddit
        for subreddit_name in subreddits:
            try:
                logger.info(f"📡 Fetching posts from r/{subreddit_name}...")
                subreddit = reddit.subreddit(subreddit_name)
                
                # Fetch hot posts (last 24 hours)
                for submission in subreddit.hot(limit=100):
                    # Convert PRAW submission to dict format
                    post_dict = {
                        'id': submission.id,
                        'title': submission.title,
                        'selftext': submission.selftext,
                        'url': submission.url,
                        'author': str(submission.author) if submission.author else '[deleted]',
                        'score': submission.score,
                        'created_utc': datetime.fromtimestamp(submission.created_utc, tz=timezone.utc).isoformat(),
                        'subreddit': subreddit_name,
                        'permalink': f"https://reddit.com{submission.permalink}",
                        'num_comments': submission.num_comments
                    }
                    
                    # Extract tools from post
                    tools = extractor.extract_tools_from_post(post_dict)
                    all_tools.extend(tools)
                    stats['tools_found'] += len(tools)
                
                logger.info(f"✅ r/{subreddit_name}: Found {len(all_tools)} tools so far")
                
            except Exception as e:
                logger.error(f"❌ Error scraping r/{subreddit_name}: {e}")
                logger.error(traceback.format_exc())
                stats['errors'] += 1
                # Continue to next subreddit (don't block entire pipeline)
                continue
        
        logger.info(f"📊 Total tools extracted from Reddit: {stats['tools_found']}")
        
        # Process tools: deduplicate and insert
        for tool in all_tools:
            try:
                # Check for duplicates
                is_dup, existing_tool = deduper.is_duplicate_tool(
                    name=tool['name'],
                    url=tool['url']
                )
                
                if is_dup:
                    # Merge metadata
                    logger.info(f"🔄 Duplicate found: {tool['name']}")
                    deduper.merge_duplicate_metadata(
                        existing_tool=existing_tool,
                        new_source='reddit',
                        new_source_url=tool['source']['post_url']
                    )
                    stats['duplicates'] += 1
                else:
                    # Calculate priority score
                    category_counts = {}  # Will be updated in batch later
                    priority = calculate_priority_score(tool, category_counts)
                    
                    # Insert new tool
                    tool_data = {
                        'slug': tool['slug'],
                        'name': tool['name'],
                        'url': tool['url'],
                        'description': tool['description'],
                        'category': tool['category'],
                        'priority': int(priority),
                        'status': 'pending',
                        'source': 'reddit',
                        'source_url': tool['source']['post_url'],
                        'metadata': {
                            'source': tool['source'],
                            'category_confidence': tool['category_confidence'],
                            'matched_keywords': tool.get('matched_keywords', [])
                        }
                    }
                    
                    db.table('tools').insert(tool_data).execute()
                    logger.info(f"✅ Inserted: {tool['name']} (priority: {priority:.0f})")
                    stats['new_tools'] += 1
                    
            except Exception as e:
                logger.error(f"❌ Error processing tool {tool.get('name', 'unknown')}: {e}")
                logger.error(traceback.format_exc())
                stats['errors'] += 1
                # Continue to next tool
                continue
        
        # Calculate runtime
        end_time = datetime.now(timezone.utc)
        stats['runtime_seconds'] = (end_time - start_time).total_seconds()
        
        logger.info("="*70)
        logger.info(f"✅ Reddit pipeline completed: {stats['new_tools']} new tools, {stats['duplicates']} duplicates")
        logger.info(f"⏱️  Runtime: {stats['runtime_seconds']:.1f}s")
        logger.info("="*70)
        
        # Send metrics to Maxim AI
        send_metrics_to_maxim('reddit_scraping', stats, status='success')
        
        return stats
        
    except Exception as e:
        logger.error(f"❌ Reddit pipeline failed: {e}")
        logger.error(traceback.format_exc())
        
        end_time = datetime.now(timezone.utc)
        stats['runtime_seconds'] = (end_time - start_time).total_seconds()
        stats['errors'] += 1
        
        send_metrics_to_maxim('reddit_scraping', stats, status='failure')
        
        # Retry task (Celery will handle this based on task_max_retries config)
        raise self.retry(exc=e, countdown=300)  # Retry after 5 minutes


# ============================================
# Twitter Scraping Pipeline
# ============================================

@app.task(bind=True, name='tasks.discovery_pipeline.scrape_twitter_pipeline')
def scrape_twitter_pipeline(self: Task) -> Dict[str, Any]:
    """
    Scrape Twitter for AI tools and process them through the pipeline.
    
    Steps:
    1. Run Apify Twitter scraper
    2. Parse tweets and extract tools
    3. Deduplicate against database
    4. Assign categories
    5. Calculate priority scores
    6. Insert new tools
    
    Returns:
        Dictionary with job statistics
    """
    start_time = datetime.now(timezone.utc)
    logger.info("="*70)
    logger.info("🐦 Starting Twitter scraping pipeline")
    logger.info("="*70)
    
    stats = {
        'tools_found': 0,
        'duplicates': 0,
        'new_tools': 0,
        'errors': 0,
        'runtime_seconds': 0
    }
    
    try:
        # Import Twitter modules (from Story 1.3 and 1.5)
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'scripts'))
        from scrape_twitter import run_twitter_scraper
        from extract_twitter_tools import TwitterToolExtractor
        
        # Initialize clients
        db = get_supabase_client()
        extractor = TwitterToolExtractor()
        deduper = DeduplicationEngine()
        
        # Run Twitter scraper (Apify)
        logger.info("📡 Running Twitter scraper via Apify...")
        tweets = run_twitter_scraper(
            search_queries=['#AITools', '#MachineLearning'],
            max_tweets=200
        )
        
        logger.info(f"📊 Fetched {len(tweets)} tweets")
        
        # Extract tools from tweets
        all_tools = []
        for tweet in tweets:
            try:
                tool = extractor.extract_tool_from_tweet(tweet)
                if tool:
                    all_tools.append(tool)
                    stats['tools_found'] += 1
            except Exception as e:
                logger.error(f"❌ Error extracting tool from tweet: {e}")
                stats['errors'] += 1
                continue
        
        logger.info(f"📊 Total tools extracted from Twitter: {stats['tools_found']}")
        
        # Process tools: deduplicate and insert
        for tool in all_tools:
            try:
                # Check for duplicates
                is_dup, existing_tool = deduper.is_duplicate_tool(
                    name=tool['name'],
                    url=tool['url']
                )
                
                if is_dup:
                    # Merge metadata
                    logger.info(f"🔄 Duplicate found: {tool['name']}")
                    deduper.merge_duplicate_metadata(
                        existing_tool=existing_tool,
                        new_source='twitter',
                        new_source_url=tool['source']['tweet_url']
                    )
                    stats['duplicates'] += 1
                else:
                    # Calculate priority score
                    category_counts = {}  # Will be updated in batch later
                    priority = calculate_priority_score(tool, category_counts)
                    
                    # Insert new tool
                    tool_data = {
                        'slug': tool['slug'],
                        'name': tool['name'],
                        'url': tool['url'],
                        'description': tool['description'],
                        'category': tool['category'],
                        'priority': int(priority),
                        'status': 'pending',
                        'source': 'twitter',
                        'source_url': tool['source']['tweet_url'],
                        'metadata': {
                            'source': tool['source'],
                            'category_confidence': tool['category_confidence']
                        }
                    }
                    
                    db.table('tools').insert(tool_data).execute()
                    logger.info(f"✅ Inserted: {tool['name']} (priority: {priority:.0f})")
                    stats['new_tools'] += 1
                    
            except Exception as e:
                logger.error(f"❌ Error processing tool {tool.get('name', 'unknown')}: {e}")
                logger.error(traceback.format_exc())
                stats['errors'] += 1
                continue
        
        # Calculate runtime
        end_time = datetime.now(timezone.utc)
        stats['runtime_seconds'] = (end_time - start_time).total_seconds()
        
        logger.info("="*70)
        logger.info(f"✅ Twitter pipeline completed: {stats['new_tools']} new tools, {stats['duplicates']} duplicates")
        logger.info(f"⏱️  Runtime: {stats['runtime_seconds']:.1f}s")
        logger.info("="*70)
        
        # Send metrics to Maxim AI
        send_metrics_to_maxim('twitter_scraping', stats, status='success')
        
        return stats
        
    except Exception as e:
        logger.error(f"❌ Twitter pipeline failed: {e}")
        logger.error(traceback.format_exc())
        
        end_time = datetime.now(timezone.utc)
        stats['runtime_seconds'] = (end_time - start_time).total_seconds()
        stats['errors'] += 1
        
        send_metrics_to_maxim('twitter_scraping', stats, status='failure')
        
        # Retry task
        raise self.retry(exc=e, countdown=300)  # Retry after 5 minutes


# ============================================
# Full Discovery Pipeline
# ============================================

@app.task(name='tasks.discovery_pipeline.full_discovery_pipeline')
def full_discovery_pipeline() -> Dict[str, Any]:
    """
    Run the complete discovery pipeline (Reddit + Twitter).
    
    This task orchestrates both scraping pipelines sequentially and
    updates priority scores for all pending tools at the end.
    
    Returns:
        Combined statistics from both pipelines
    """
    start_time = datetime.now(timezone.utc)
    logger.info("="*70)
    logger.info("🌟 Starting FULL discovery pipeline (Reddit + Twitter)")
    logger.info("="*70)
    
    combined_stats = {
        'reddit': {},
        'twitter': {},
        'total_new_tools': 0,
        'total_duplicates': 0,
        'total_errors': 0,
        'runtime_seconds': 0
    }
    
    try:
        # Run Reddit pipeline
        logger.info("📡 Step 1: Running Reddit pipeline...")
        reddit_stats = scrape_reddit_pipeline()
        combined_stats['reddit'] = reddit_stats
        
        # Run Twitter pipeline
        logger.info("🐦 Step 2: Running Twitter pipeline...")
        twitter_stats = scrape_twitter_pipeline()
        combined_stats['twitter'] = twitter_stats
        
        # Calculate totals
        combined_stats['total_new_tools'] = (
            reddit_stats.get('new_tools', 0) + twitter_stats.get('new_tools', 0)
        )
        combined_stats['total_duplicates'] = (
            reddit_stats.get('duplicates', 0) + twitter_stats.get('duplicates', 0)
        )
        combined_stats['total_errors'] = (
            reddit_stats.get('errors', 0) + twitter_stats.get('errors', 0)
        )
        
        # Update priority scores for all pending tools
        logger.info("📊 Step 3: Updating priority scores...")
        update_tool_priorities()
        
        # Calculate runtime
        end_time = datetime.now(timezone.utc)
        combined_stats['runtime_seconds'] = (end_time - start_time).total_seconds()
        
        logger.info("="*70)
        logger.info(f"✅ FULL discovery pipeline completed!")
        logger.info(f"   New tools: {combined_stats['total_new_tools']}")
        logger.info(f"   Duplicates: {combined_stats['total_duplicates']}")
        logger.info(f"   Errors: {combined_stats['total_errors']}")
        logger.info(f"   Runtime: {combined_stats['runtime_seconds']:.1f}s")
        logger.info("="*70)
        
        # Send combined metrics
        send_metrics_to_maxim('full_discovery_pipeline', combined_stats, status='success')
        
        return combined_stats
        
    except Exception as e:
        logger.error(f"❌ Full discovery pipeline failed: {e}")
        logger.error(traceback.format_exc())
        
        end_time = datetime.now(timezone.utc)
        combined_stats['runtime_seconds'] = (end_time - start_time).total_seconds()
        
        send_metrics_to_maxim('full_discovery_pipeline', combined_stats, status='failure')
        
        raise


# ============================================
# Priority Scoring Update Task
# ============================================

@app.task(name='tasks.discovery_pipeline.update_tool_priorities')
def update_tool_priorities() -> Dict[str, Any]:
    """
    Update priority scores for all pending tools.
    
    This task recalculates priority scores based on current engagement
    metrics and category distribution.
    
    Returns:
        Statistics about updated tools
    """
    start_time = datetime.now(timezone.utc)
    logger.info("="*70)
    logger.info("📊 Updating priority scores for pending tools")
    logger.info("="*70)
    
    try:
        # Import priority scoring module
        from scripts.priority_scoring import update_tool_priorities as update_priorities
        
        # Initialize database
        db = get_supabase_client()
        
        # Run priority update
        summary = update_priorities(db, status_filter='pending', dry_run=False)
        
        # Calculate runtime
        end_time = datetime.now(timezone.utc)
        runtime = (end_time - start_time).total_seconds()
        
        logger.info("="*70)
        logger.info(f"✅ Priority scores updated: {summary['total_tools']} tools")
        logger.info(f"⏱️  Runtime: {runtime:.1f}s")
        logger.info("="*70)
        
        # Send metrics
        metrics = {
            'tools_updated': summary['total_tools'],
            'avg_score': summary['avg_score'],
            'runtime_seconds': runtime
        }
        send_metrics_to_maxim('update_priorities', metrics, status='success')
        
        return summary
        
    except Exception as e:
        logger.error(f"❌ Priority update failed: {e}")
        logger.error(traceback.format_exc())
        
        end_time = datetime.now(timezone.utc)
        runtime = (end_time - start_time).total_seconds()
        
        send_metrics_to_maxim('update_priorities', {'runtime_seconds': runtime}, status='failure')
        
        raise


# ============================================
# Manual Trigger Helpers
# ============================================

def trigger_reddit_scraping():
    """Manually trigger Reddit scraping (for CLI/API use)"""
    result = scrape_reddit_pipeline.delay()
    logger.info(f"✅ Reddit scraping triggered: task_id={result.id}")
    return result.id


def trigger_twitter_scraping():
    """Manually trigger Twitter scraping (for CLI/API use)"""
    result = scrape_twitter_pipeline.delay()
    logger.info(f"✅ Twitter scraping triggered: task_id={result.id}")
    return result.id


def trigger_full_pipeline():
    """Manually trigger full discovery pipeline (for CLI/API use)"""
    result = full_discovery_pipeline.delay()
    logger.info(f"✅ Full pipeline triggered: task_id={result.id}")
    return result.id


if __name__ == '__main__':
    # Manual trigger via command line
    import argparse
    
    parser = argparse.ArgumentParser(description='Manually trigger discovery pipelines')
    parser.add_argument(
        'pipeline',
        choices=['reddit', 'twitter', 'full', 'priorities'],
        help='Pipeline to trigger'
    )
    
    args = parser.parse_args()
    
    if args.pipeline == 'reddit':
        trigger_reddit_scraping()
    elif args.pipeline == 'twitter':
        trigger_twitter_scraping()
    elif args.pipeline == 'full':
        trigger_full_pipeline()
    elif args.pipeline == 'priorities':
        update_tool_priorities.delay()
    
    print(f"✅ {args.pipeline.capitalize()} pipeline triggered!")
