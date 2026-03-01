#!/usr/bin/env python3
"""
Demo: Integration of Twitter Scraper + Tool Extraction
Story 1.3 + Story 1.5 Integration

This script demonstrates how to:
1. Scrape tweets using scrape_twitter.py (Story 1.3)
2. Extract tool information using extract_twitter_tools.py (Story 1.5)
3. Output structured tool data ready for database insertion

Usage:
    python demo_twitter_extraction.py [--test] [--max-tweets N]
"""

import sys
import json
import logging
from typing import List, Dict, Any

from scrape_twitter import TwitterScraper, TwitterScraperConfig
from extract_twitter_tools import TwitterToolExtractor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def extract_tools_from_tweets(tweets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Extract tool information from a list of tweets
    
    Args:
        tweets: List of tweet dictionaries from scraper
    
    Returns:
        List of extracted tool data dictionaries
    """
    extractor = TwitterToolExtractor()
    tools = []
    
    logger.info(f"Processing {len(tweets)} tweets for tool extraction...")
    
    for i, tweet in enumerate(tweets, 1):
        logger.debug(f"Processing tweet {i}/{len(tweets)}: @{tweet.get('author', 'unknown')}")
        
        tool_data = extractor.extract_tool_from_tweet(tweet)
        
        if tool_data:
            tools.append(tool_data)
            logger.info(
                f"✅ Extracted: {tool_data['name']} | "
                f"Category: {tool_data['category']} ({tool_data['category_confidence']:.2f}) | "
                f"URL: {tool_data['url']}"
            )
        else:
            logger.debug(f"❌ Skipped: Not a tool tweet")
    
    logger.info(f"\n{'='*60}")
    logger.info(f"Extraction complete: {len(tools)} tools found from {len(tweets)} tweets")
    logger.info(f"{'='*60}")
    
    return tools


def main():
    """Main entry point for demo"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Demo: Scrape Twitter and extract AI tool information"
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Run in test mode (20 tweets only)"
    )
    parser.add_argument(
        "--max-tweets",
        type=int,
        default=TwitterScraperConfig.DEFAULT_MAX_TWEETS,
        help=f"Maximum tweets to fetch (default: {TwitterScraperConfig.DEFAULT_MAX_TWEETS})"
    )
    parser.add_argument(
        "--output",
        type=str,
        help="Save extracted tools to JSON file"
    )
    parser.add_argument(
        "--from-file",
        type=str,
        help="Load tweets from JSON file instead of scraping (for testing)"
    )
    
    args = parser.parse_args()
    
    try:
        # Step 1: Get tweets (either scrape or load from file)
        if args.from_file:
            logger.info(f"Loading tweets from file: {args.from_file}")
            with open(args.from_file, 'r') as f:
                tweets = json.load(f)
            logger.info(f"Loaded {len(tweets)} tweets from file")
        else:
            logger.info("Scraping Twitter for AI tool announcements...")
            
            # Test mode: fetch fewer tweets
            max_tweets = 20 if args.test else args.max_tweets
            
            scraper = TwitterScraper()
            tweets = scraper.scrape_tweets(max_tweets=max_tweets)
            
            logger.info(f"Scraped {len(tweets)} tweets")
        
        if not tweets:
            logger.warning("No tweets found. Exiting.")
            return 0
        
        # Step 2: Extract tool information
        tools = extract_tools_from_tweets(tweets)
        
        if not tools:
            logger.warning("No tools extracted. Try different search terms or increase engagement threshold.")
            return 0
        
        # Step 3: Display results
        logger.info("\n" + "="*60)
        logger.info("Extracted Tools Summary")
        logger.info("="*60)
        
        # Group by category
        by_category = {}
        for tool in tools:
            category = tool['category']
            if category not in by_category:
                by_category[category] = []
            by_category[category].append(tool)
        
        for category, category_tools in sorted(by_category.items()):
            logger.info(f"\n{category.upper().replace('_', ' ')} ({len(category_tools)} tools):")
            for tool in category_tools:
                logger.info(f"  • {tool['name']}")
                logger.info(f"    URL: {tool['url']}")
                logger.info(f"    Source: @{tool['source']['author']} ({tool['source']['engagement']['total']} engagement)")
        
        # Step 4: Save to file if requested
        if args.output:
            with open(args.output, 'w') as f:
                json.dump(tools, f, indent=2)
            logger.info(f"\n✅ Tools saved to: {args.output}")
        
        # Show sample tool data structure
        if tools:
            logger.info("\n" + "="*60)
            logger.info("Sample Tool Data Structure")
            logger.info("="*60)
            logger.info(json.dumps(tools[0], indent=2))
        
        return 0
    
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
