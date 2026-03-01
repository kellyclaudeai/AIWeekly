#!/usr/bin/env python3
"""
Test Apify API connection and Twitter Scraper Actor availability

This script validates that:
1. APIFY_TOKEN is set and valid
2. Apify API is accessible
3. Twitter Scraper Actor is available
4. Test scrape can be performed

Usage:
    python scripts/test_apify_connection.py
"""

import os
import sys
import logging
from datetime import datetime, timedelta

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

try:
    from apify_client import ApifyClient
except ImportError:
    logger.error("apify-client not installed. Run: pip install apify-client")
    sys.exit(1)


def test_api_token():
    """Test if APIFY_TOKEN is set"""
    logger.info("Step 1: Checking APIFY_TOKEN environment variable...")
    
    api_token = os.getenv("APIFY_TOKEN")
    if not api_token:
        logger.error("❌ APIFY_TOKEN not set")
        logger.info("\nTo set it:")
        logger.info("  export APIFY_TOKEN='your_token_here'")
        logger.info("\nGet your token from: https://console.apify.com/account/integrations")
        return False
    
    logger.info(f"✅ APIFY_TOKEN is set (length: {len(api_token)})")
    return api_token


def test_client_connection(api_token):
    """Test Apify client connection"""
    logger.info("\nStep 2: Testing Apify API connection...")
    
    try:
        client = ApifyClient(api_token)
        
        # Try to access user info
        user = client.user().get()
        logger.info(f"✅ Connected to Apify API")
        logger.info(f"   User: {user.get('username', 'N/A')}")
        logger.info(f"   Plan: {user.get('plan', 'N/A')}")
        
        return client
    
    except Exception as e:
        logger.error(f"❌ Failed to connect to Apify API: {e}")
        return None


def test_actor_availability(client):
    """Test if Twitter Scraper Actor is available"""
    logger.info("\nStep 3: Checking Twitter Scraper Actor availability...")
    
    try:
        actor_id = "apify/twitter-scraper"
        actor = client.actor(actor_id).get()
        
        logger.info(f"✅ Twitter Scraper Actor found")
        logger.info(f"   Name: {actor.get('name', 'N/A')}")
        logger.info(f"   Version: {actor.get('taggedBuilds', {}).get('latest', 'N/A')}")
        logger.info(f"   Author: {actor.get('username', 'N/A')}")
        
        return True
    
    except Exception as e:
        logger.error(f"❌ Failed to access Twitter Scraper Actor: {e}")
        logger.info("\nNote: You may need to subscribe to the actor or check permissions")
        return False


def test_minimal_scrape(client):
    """Perform a minimal test scrape"""
    logger.info("\nStep 4: Performing minimal test scrape (5 tweets)...")
    
    try:
        # Test with a simple search for #AI
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=1)
        
        run_input = {
            "searchTerms": ["#AI"],
            "maxTweets": 5,
            "startDate": start_date.strftime("%Y-%m-%d"),
            "endDate": end_date.strftime("%Y-%m-%d"),
            "language": "en"
        }
        
        logger.info(f"   Searching for: #AI")
        logger.info(f"   Date range: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
        logger.info(f"   Max tweets: 5")
        logger.info("\n   Running Actor... (this may take 30-60 seconds)")
        
        # Run the Actor
        run = client.actor("apify/twitter-scraper").call(run_input=run_input)
        
        # Fetch results
        tweets = []
        for item in client.dataset(run["defaultDatasetId"]).iterate_items():
            tweets.append(item)
        
        logger.info(f"\n✅ Test scrape successful!")
        logger.info(f"   Tweets fetched: {len(tweets)}")
        
        if tweets:
            logger.info(f"\n   Sample tweet:")
            tweet = tweets[0]
            logger.info(f"   Author: @{tweet.get('user', {}).get('username', 'unknown')}")
            logger.info(f"   Text: {tweet.get('text', '')[:100]}...")
            logger.info(f"   Likes: {tweet.get('likeCount', 0)}")
        
        return True
    
    except Exception as e:
        logger.error(f"❌ Test scrape failed: {e}")
        logger.info("\nPossible issues:")
        logger.info("  - Rate limit exceeded")
        logger.info("  - Insufficient API credits")
        logger.info("  - Actor not subscribed")
        return False


def main():
    """Run all connection tests"""
    logger.info("="*60)
    logger.info("Apify Connection Test - Twitter Scraper")
    logger.info("="*60)
    
    # Test 1: API token
    api_token = test_api_token()
    if not api_token:
        return 1
    
    # Test 2: Client connection
    client = test_client_connection(api_token)
    if not client:
        return 1
    
    # Test 3: Actor availability
    if not test_actor_availability(client):
        return 1
    
    # Test 4: Minimal scrape
    if not test_minimal_scrape(client):
        return 1
    
    logger.info("\n" + "="*60)
    logger.info("✅ All tests passed!")
    logger.info("="*60)
    logger.info("\nYou're ready to use the Twitter scraper.")
    logger.info("Run: python scripts/scrape_twitter.py --test")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
