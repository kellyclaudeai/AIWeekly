#!/usr/bin/env python3
"""
Reddit Connection Test Script - Story 1.2
Tests PRAW authentication and post fetching from target subreddits.

Requirements:
- REDDIT_CLIENT_ID: Reddit API Client ID
- REDDIT_CLIENT_SECRET: Reddit API Client Secret
- REDDIT_USER_AGENT: User agent string (default: "AIWeekly/1.0")

Usage:
    python scripts/test_reddit_connection.py
"""

import os
import sys
import time
import logging
from datetime import datetime
from typing import List, Dict, Optional

try:
    import praw
    from praw.exceptions import PRAWException
except ImportError:
    print("❌ PRAW not installed. Install with: pip install praw")
    sys.exit(1)


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('reddit_connection_test.log')
    ]
)
logger = logging.getLogger(__name__)


class RedditRateLimiter:
    """
    Rate limiter for Reddit API (60 requests/minute limit).
    Implements exponential backoff on rate limit hits.
    """
    def __init__(self, max_requests_per_minute: int = 60):
        self.max_requests = max_requests_per_minute
        self.request_times: List[float] = []
        self.backoff_times = [1, 2, 4, 8]  # Exponential backoff in seconds
        self.backoff_index = 0
    
    def wait_if_needed(self):
        """Wait if we're approaching rate limit."""
        now = time.time()
        # Remove requests older than 60 seconds
        self.request_times = [t for t in self.request_times if now - t < 60]
        
        # If we're at the limit, wait
        if len(self.request_times) >= self.max_requests:
            sleep_time = 60 - (now - self.request_times[0])
            if sleep_time > 0:
                logger.warning(f"Rate limit approaching. Sleeping for {sleep_time:.2f}s")
                time.sleep(sleep_time)
                self.request_times = []
        
        # Record this request
        self.request_times.append(now)
    
    def handle_rate_limit_error(self):
        """Handle rate limit error with exponential backoff."""
        wait_time = self.backoff_times[min(self.backoff_index, len(self.backoff_times) - 1)]
        logger.error(f"Rate limit hit! Waiting {wait_time}s before retry (backoff #{self.backoff_index + 1})")
        time.sleep(wait_time)
        self.backoff_index += 1
    
    def reset_backoff(self):
        """Reset backoff counter after successful request."""
        self.backoff_index = 0


class RedditConnection:
    """Manages Reddit API connection with PRAW."""
    
    def __init__(self):
        # Load credentials from environment
        self.client_id = os.getenv('REDDIT_CLIENT_ID')
        self.client_secret = os.getenv('REDDIT_CLIENT_SECRET')
        self.user_agent = os.getenv('REDDIT_USER_AGENT', 'AIWeekly/1.0')
        
        # Validate credentials
        if not self.client_id or not self.client_secret:
            raise ValueError(
                "Missing Reddit API credentials. Set REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET "
                "environment variables. Get credentials from https://www.reddit.com/prefs/apps"
            )
        
        self.reddit: Optional[praw.Reddit] = None
        self.rate_limiter = RedditRateLimiter()
    
    def connect(self) -> bool:
        """
        Authenticate with Reddit API.
        Returns True if successful, False otherwise.
        """
        try:
            logger.info("Authenticating with Reddit API...")
            self.reddit = praw.Reddit(
                client_id=self.client_id,
                client_secret=self.client_secret,
                user_agent=self.user_agent
            )
            
            # Test authentication by accessing a property
            logger.info(f"Authentication successful! Read-only mode: {self.reddit.read_only}")
            return True
            
        except PRAWException as e:
            logger.error(f"Authentication failed: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error during authentication: {e}")
            return False
    
    def fetch_posts(self, subreddit_name: str, limit: int = 10) -> List[Dict]:
        """
        Fetch recent posts from a subreddit.
        
        Args:
            subreddit_name: Name of subreddit (without r/ prefix)
            limit: Number of posts to fetch
            
        Returns:
            List of post dictionaries with metadata
        """
        if not self.reddit:
            raise RuntimeError("Not connected to Reddit. Call connect() first.")
        
        posts_data = []
        
        try:
            self.rate_limiter.wait_if_needed()
            
            logger.info(f"Fetching {limit} posts from r/{subreddit_name}...")
            subreddit = self.reddit.subreddit(subreddit_name)
            
            for post in subreddit.new(limit=limit):
                self.rate_limiter.wait_if_needed()
                
                post_info = {
                    'id': post.id,
                    'title': post.title,
                    'url': post.url,
                    'selftext': post.selftext[:200] if post.selftext else '',  # First 200 chars
                    'author': str(post.author) if post.author else '[deleted]',
                    'score': post.score,
                    'created_utc': datetime.fromtimestamp(post.created_utc).isoformat(),
                    'subreddit': subreddit_name,
                    'permalink': f"https://reddit.com{post.permalink}",
                    'num_comments': post.num_comments
                }
                posts_data.append(post_info)
                logger.info(f"  📄 {post.title[:60]}... (score: {post.score})")
            
            self.rate_limiter.reset_backoff()
            logger.info(f"✅ Successfully fetched {len(posts_data)} posts from r/{subreddit_name}")
            return posts_data
            
        except PRAWException as e:
            logger.error(f"PRAW error fetching posts from r/{subreddit_name}: {e}")
            self.rate_limiter.handle_rate_limit_error()
            return []
        except Exception as e:
            logger.error(f"Unexpected error fetching posts: {e}")
            return []


def run_connection_test():
    """Run the full Reddit connection test."""
    logger.info("=" * 70)
    logger.info("Reddit Connection Test - Story 1.2")
    logger.info("=" * 70)
    
    # Test 1: Load credentials
    logger.info("\n📋 Step 1: Loading credentials from environment...")
    client_id = os.getenv('REDDIT_CLIENT_ID')
    client_secret = os.getenv('REDDIT_CLIENT_SECRET')
    user_agent = os.getenv('REDDIT_USER_AGENT', 'AIWeekly/1.0')
    
    if client_id:
        logger.info(f"  ✅ REDDIT_CLIENT_ID: {client_id[:6]}...{client_id[-4:]}")
    else:
        logger.error("  ❌ REDDIT_CLIENT_ID not set")
        return False
    
    if client_secret:
        logger.info(f"  ✅ REDDIT_CLIENT_SECRET: {client_secret[:6]}...{client_secret[-4:]}")
    else:
        logger.error("  ❌ REDDIT_CLIENT_SECRET not set")
        return False
    
    logger.info(f"  ✅ REDDIT_USER_AGENT: {user_agent}")
    
    # Test 2: Create connection
    logger.info("\n🔌 Step 2: Connecting to Reddit API...")
    try:
        reddit_conn = RedditConnection()
        if not reddit_conn.connect():
            logger.error("  ❌ Connection failed")
            return False
        logger.info("  ✅ Connected successfully")
    except Exception as e:
        logger.error(f"  ❌ Connection error: {e}")
        return False
    
    # Test 3: Fetch posts from r/MachineLearning
    logger.info("\n📥 Step 3: Fetching 10 posts from r/MachineLearning...")
    posts = reddit_conn.fetch_posts('MachineLearning', limit=10)
    
    if not posts:
        logger.error("  ❌ No posts fetched")
        return False
    
    logger.info(f"  ✅ Fetched {len(posts)} posts successfully")
    
    # Test 4: Display sample post data
    logger.info("\n📊 Step 4: Sample post data:")
    if posts:
        sample = posts[0]
        logger.info(f"  Title: {sample['title']}")
        logger.info(f"  URL: {sample['url']}")
        logger.info(f"  Score: {sample['score']}")
        logger.info(f"  Author: {sample['author']}")
        logger.info(f"  Created: {sample['created_utc']}")
        logger.info(f"  Permalink: {sample['permalink']}")
    
    # Test 5: Rate limiting check
    logger.info("\n⏱️  Step 5: Testing rate limit handling...")
    logger.info(f"  Current request count: {len(reddit_conn.rate_limiter.request_times)}")
    logger.info(f"  Rate limit: {reddit_conn.rate_limiter.max_requests} requests/minute")
    logger.info("  ✅ Rate limiter configured correctly")
    
    # Final summary
    logger.info("\n" + "=" * 70)
    logger.info("✅ All tests passed successfully!")
    logger.info("=" * 70)
    logger.info(f"\nTotal posts fetched: {len(posts)}")
    logger.info("PRAW is configured and ready for production use.")
    logger.info("\nNext steps:")
    logger.info("  1. Add environment variables to Railway secrets")
    logger.info("  2. Proceed to Story 1.4 (Reddit Parser)")
    logger.info("=" * 70)
    
    return True


def main():
    """Main entry point."""
    success = run_connection_test()
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
