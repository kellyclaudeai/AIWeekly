#!/usr/bin/env python3
"""
AI Weekly - Twitter Scraper with Apify Integration
Story 1.3: Twitter Scraper - Apify Integration

This script uses the Apify Twitter Scraper Actor to monitor Twitter for AI tool
announcements via hashtags (#AITools, #MachineLearning, #OpenAI) and key influencer accounts.

Requirements:
- apify-client library: pip install apify-client
- APIFY_TOKEN environment variable

Usage:
    python scripts/scrape_twitter.py [--test] [--max-tweets N] [--days N]
"""

import os
import sys
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import time

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

try:
    from apify_client import ApifyClient
except ImportError:
    logger.error("apify-client not installed. Run: pip install apify-client")
    sys.exit(1)


class TwitterScraperConfig:
    """Configuration for Twitter scraping with Apify"""
    
    # Default hashtags to monitor
    DEFAULT_HASHTAGS = ["#AITools", "#MachineLearning", "#OpenAI"]
    
    # Key influencer accounts to monitor (configurable)
    KEY_ACCOUNTS = ["@sama", "@karpathy", "@DrJimFan"]
    
    # Apify Twitter Scraper Actor ID
    ACTOR_ID = "apify/twitter-scraper"
    
    # Rate limits (100K tweets/month = ~3,333 tweets/day)
    MONTHLY_LIMIT = 100000
    DAILY_LIMIT = 3333
    
    # Default parameters
    DEFAULT_MAX_TWEETS = 100
    DEFAULT_LOOKBACK_DAYS = 1
    
    # Retry configuration
    MAX_RETRIES = 3
    RETRY_DELAY_BASE = 5  # seconds


class TwitterScraper:
    """Twitter scraper using Apify Twitter Scraper Actor"""
    
    def __init__(self, api_token: Optional[str] = None):
        """
        Initialize Twitter scraper with Apify client
        
        Args:
            api_token: Apify API token (defaults to APIFY_TOKEN env var)
        """
        self.api_token = api_token or os.getenv("APIFY_TOKEN")
        
        if not self.api_token:
            raise ValueError(
                "APIFY_TOKEN environment variable not set. "
                "Please set it with your Apify API token."
            )
        
        self.client = ApifyClient(self.api_token)
        self.usage_tracker = UsageTracker()
        logger.info("Twitter scraper initialized with Apify client")
    
    def scrape_tweets(
        self,
        search_terms: Optional[List[str]] = None,
        accounts: Optional[List[str]] = None,
        max_tweets: int = TwitterScraperConfig.DEFAULT_MAX_TWEETS,
        lookback_days: int = TwitterScraperConfig.DEFAULT_LOOKBACK_DAYS
    ) -> List[Dict[str, Any]]:
        """
        Scrape tweets from Twitter using Apify Actor
        
        Args:
            search_terms: List of hashtags/keywords to search (default: #AITools, #MachineLearning, #OpenAI)
            accounts: List of Twitter accounts to monitor (default: KEY_ACCOUNTS)
            max_tweets: Maximum number of tweets to fetch (default: 100)
            lookback_days: Number of days to look back (default: 1)
        
        Returns:
            List of tweet dictionaries with extracted data
        """
        # Use defaults if not provided
        search_terms = search_terms or TwitterScraperConfig.DEFAULT_HASHTAGS
        accounts = accounts or TwitterScraperConfig.KEY_ACCOUNTS
        
        # Check rate limits before proceeding
        if not self.usage_tracker.can_scrape(max_tweets):
            logger.warning(
                f"Rate limit approaching: {self.usage_tracker.get_usage()} tweets used this month. "
                f"Limit: {TwitterScraperConfig.MONTHLY_LIMIT}"
            )
            # Continue anyway, but log warning
        
        # Calculate date range
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=lookback_days)
        
        # Build Apify Actor input
        run_input = {
            "searchTerms": search_terms,
            "maxTweets": max_tweets,
            "startDate": start_date.strftime("%Y-%m-%d"),
            "endDate": end_date.strftime("%Y-%m-%d"),
            "includeSearchTerms": True,
            "onlyVerifiedUsers": False,  # Don't restrict to verified users
            "onlyImage": False,
            "onlyVideo": False,
            "onlyQuote": False,
            "language": "en"  # English tweets only
        }
        
        logger.info(f"Starting Twitter scrape with parameters: {json.dumps(run_input, indent=2)}")
        
        # Run Apify Actor with retry logic
        tweets = self._run_actor_with_retry(run_input)
        
        # Track usage
        self.usage_tracker.record_usage(len(tweets))
        
        logger.info(f"Successfully scraped {len(tweets)} tweets")
        return tweets
    
    def _run_actor_with_retry(self, run_input: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Run Apify Actor with exponential backoff retry logic
        
        Args:
            run_input: Input parameters for Apify Actor
        
        Returns:
            List of tweet dictionaries
        
        Raises:
            Exception: If all retries fail
        """
        for attempt in range(1, TwitterScraperConfig.MAX_RETRIES + 1):
            try:
                logger.info(f"Apify Actor run attempt {attempt}/{TwitterScraperConfig.MAX_RETRIES}")
                
                # Run the Apify Actor
                run = self.client.actor(TwitterScraperConfig.ACTOR_ID).call(run_input=run_input)
                
                # Fetch results from dataset
                tweets = []
                for item in self.client.dataset(run["defaultDatasetId"]).iterate_items():
                    tweet_data = self._extract_tweet_data(item)
                    if tweet_data:
                        tweets.append(tweet_data)
                
                return tweets
            
            except Exception as e:
                logger.error(f"Apify Actor run failed (attempt {attempt}/{TwitterScraperConfig.MAX_RETRIES}): {e}")
                
                if attempt == TwitterScraperConfig.MAX_RETRIES:
                    logger.error("All retry attempts failed")
                    raise
                
                # Exponential backoff: 5s, 10s, 20s
                delay = TwitterScraperConfig.RETRY_DELAY_BASE * (2 ** (attempt - 1))
                logger.info(f"Retrying in {delay} seconds...")
                time.sleep(delay)
        
        return []
    
    def _extract_tweet_data(self, item: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Extract relevant data from Apify tweet item
        
        Args:
            item: Raw tweet data from Apify
        
        Returns:
            Extracted tweet data dictionary or None if invalid
        """
        try:
            # Extract URL (handle both t.co and expanded URLs)
            tweet_url = None
            if "url" in item:
                tweet_url = item["url"]
            elif "id" in item and "user" in item:
                # Construct URL from tweet ID and username
                tweet_url = f"https://twitter.com/{item['user'].get('username', 'unknown')}/status/{item['id']}"
            
            # Extract any URLs mentioned in the tweet
            mentioned_urls = []
            if "entities" in item and "urls" in item.get("entities", {}):
                for url_entity in item["entities"]["urls"]:
                    expanded_url = url_entity.get("expanded_url") or url_entity.get("url")
                    if expanded_url:
                        mentioned_urls.append(expanded_url)
            
            # Extract engagement metrics
            likes = item.get("likeCount", 0) or item.get("favoriteCount", 0) or 0
            retweets = item.get("retweetCount", 0) or 0
            replies = item.get("replyCount", 0) or 0
            
            return {
                "tweet_text": item.get("text", ""),
                "author": item.get("user", {}).get("username", "unknown"),
                "author_name": item.get("user", {}).get("name", ""),
                "tweet_url": tweet_url,
                "mentioned_urls": mentioned_urls,
                "timestamp": item.get("createdAt", ""),
                "likes": likes,
                "retweets": retweets,
                "replies": replies,
                "engagement_total": likes + retweets + replies,
                "is_retweet": item.get("isRetweet", False),
                "is_reply": item.get("isReply", False),
                "hashtags": item.get("hashtags", []),
                "raw_data": item  # Store raw data for debugging
            }
        
        except Exception as e:
            logger.warning(f"Failed to extract tweet data: {e}")
            return None


class UsageTracker:
    """Track Apify API usage to avoid exceeding rate limits"""
    
    def __init__(self, usage_file: str = ".apify_usage.json"):
        """
        Initialize usage tracker
        
        Args:
            usage_file: Path to file storing usage data
        """
        self.usage_file = usage_file
        self.usage_data = self._load_usage()
    
    def _load_usage(self) -> Dict[str, Any]:
        """Load usage data from file"""
        if os.path.exists(self.usage_file):
            try:
                with open(self.usage_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Failed to load usage data: {e}")
        
        # Initialize empty usage data
        return {
            "monthly_usage": 0,
            "last_reset": datetime.utcnow().replace(day=1).isoformat(),
            "daily_usage": {}
        }
    
    def _save_usage(self):
        """Save usage data to file"""
        try:
            with open(self.usage_file, 'w') as f:
                json.dump(self.usage_data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save usage data: {e}")
    
    def record_usage(self, tweet_count: int):
        """
        Record API usage
        
        Args:
            tweet_count: Number of tweets fetched
        """
        # Check if we need to reset monthly usage
        current_month = datetime.utcnow().replace(day=1).isoformat()
        if self.usage_data["last_reset"] != current_month:
            logger.info("Resetting monthly usage counter")
            self.usage_data["monthly_usage"] = 0
            self.usage_data["last_reset"] = current_month
            self.usage_data["daily_usage"] = {}
        
        # Update usage
        self.usage_data["monthly_usage"] += tweet_count
        
        # Track daily usage
        today = datetime.utcnow().strftime("%Y-%m-%d")
        self.usage_data["daily_usage"][today] = self.usage_data["daily_usage"].get(today, 0) + tweet_count
        
        self._save_usage()
        
        logger.info(
            f"Usage tracked: {tweet_count} tweets. "
            f"Monthly total: {self.usage_data['monthly_usage']}/{TwitterScraperConfig.MONTHLY_LIMIT}"
        )
    
    def get_usage(self) -> int:
        """Get current monthly usage"""
        return self.usage_data.get("monthly_usage", 0)
    
    def can_scrape(self, requested_tweets: int) -> bool:
        """
        Check if we can scrape the requested number of tweets
        
        Args:
            requested_tweets: Number of tweets to scrape
        
        Returns:
            True if within rate limits, False otherwise
        """
        current_usage = self.get_usage()
        return (current_usage + requested_tweets) <= TwitterScraperConfig.MONTHLY_LIMIT


def main():
    """Main entry point for Twitter scraper"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Scrape Twitter for AI tool announcements using Apify")
    parser.add_argument(
        "--test",
        action="store_true",
        help="Run in test mode with minimal tweets"
    )
    parser.add_argument(
        "--max-tweets",
        type=int,
        default=TwitterScraperConfig.DEFAULT_MAX_TWEETS,
        help=f"Maximum tweets to fetch (default: {TwitterScraperConfig.DEFAULT_MAX_TWEETS})"
    )
    parser.add_argument(
        "--days",
        type=int,
        default=TwitterScraperConfig.DEFAULT_LOOKBACK_DAYS,
        help=f"Days to look back (default: {TwitterScraperConfig.DEFAULT_LOOKBACK_DAYS})"
    )
    parser.add_argument(
        "--hashtags",
        nargs="+",
        help="Custom hashtags to search (space-separated)"
    )
    parser.add_argument(
        "--output",
        type=str,
        help="Output file path (JSON format)"
    )
    
    args = parser.parse_args()
    
    # Test mode: fetch fewer tweets
    if args.test:
        logger.info("Running in TEST mode - fetching only 20 tweets")
        args.max_tweets = 20
    
    try:
        # Initialize scraper
        scraper = TwitterScraper()
        
        # Build search terms
        search_terms = args.hashtags if args.hashtags else None
        
        # Scrape tweets
        tweets = scraper.scrape_tweets(
            search_terms=search_terms,
            max_tweets=args.max_tweets,
            lookback_days=args.days
        )
        
        # Display results
        logger.info(f"\n{'='*60}")
        logger.info(f"Twitter Scraping Results")
        logger.info(f"{'='*60}")
        logger.info(f"Tweets found: {len(tweets)}")
        
        if tweets:
            logger.info(f"\nSample tweets:")
            for i, tweet in enumerate(tweets[:5], 1):
                logger.info(f"\n{i}. @{tweet['author']}: {tweet['tweet_text'][:100]}...")
                logger.info(f"   URL: {tweet['tweet_url']}")
                logger.info(f"   Engagement: {tweet['engagement_total']} (👍 {tweet['likes']}, 🔁 {tweet['retweets']})")
                if tweet['mentioned_urls']:
                    logger.info(f"   Links: {', '.join(tweet['mentioned_urls'])}")
        
        # Save to file if requested
        if args.output:
            with open(args.output, 'w') as f:
                json.dump(tweets, f, indent=2)
            logger.info(f"\nResults saved to: {args.output}")
        
        # Show usage stats
        usage = scraper.usage_tracker.get_usage()
        logger.info(f"\nApify Usage: {usage}/{TwitterScraperConfig.MONTHLY_LIMIT} tweets this month")
        
        return 0
    
    except Exception as e:
        logger.error(f"Scraping failed: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
