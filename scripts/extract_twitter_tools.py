#!/usr/bin/env python3
"""
AI Weekly - Twitter Tool Extraction Logic
Story 1.5: Tool Extraction Logic - Twitter Parser

This module extracts AI tool information from tweets, handling short-form content,
links, and engagement metrics. It identifies tool-related tweets and extracts
structured data for the AI Weekly discovery pipeline.

Requirements:
- Python 3.7+
- re (standard library)

Usage:
    from extract_twitter_tools import extract_tool_from_tweet
    
    tool_data = extract_tool_from_tweet(tweet)
    if tool_data:
        print(f"Found tool: {tool_data['name']}")
"""

import re
import logging
from typing import Dict, List, Optional, Any
from urllib.parse import urlparse
import sys
import os

# Add backend to path for category assignment
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

try:
    from tasks.category_assignment import CategoryAssigner
except ImportError:
    logging.warning("CategoryAssigner not available - category inference will be disabled")
    CategoryAssigner = None

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ToolExtractionConfig:
    """Configuration for tool extraction from tweets"""
    
    # Keywords that indicate a tool-related tweet
    TOOL_KEYWORDS = [
        "launch", "launching", "launched",
        "releasing", "released", "release",
        "built", "building", "build",
        "check out", "checkout",
        "new tool", "introducing", "announce", "announcing",
        "try", "available", "now live",
        "ship", "shipping", "shipped"
    ]
    
    # Minimum engagement threshold (optional, reduces noise)
    MIN_ENGAGEMENT = 50  # likes + retweets + replies
    
    # URL prioritization keywords (prefer these over blog posts)
    PRIORITY_DOMAINS = ["github.com", "github.io", "huggingface.co", "app.", "try.", "demo."]
    BLOG_DOMAINS = ["medium.com", "substack.com", "dev.to", "hashnode.com"]
    
    # Maximum description length
    MAX_DESCRIPTION_LENGTH = 280


class TwitterToolExtractor:
    """Extract AI tool information from tweets"""
    
    def __init__(self, category_assigner: Optional[CategoryAssigner] = None):
        """
        Initialize the extractor
        
        Args:
            category_assigner: CategoryAssigner instance for category inference.
                             If None, creates a new instance (or skips if unavailable).
        """
        if category_assigner is None and CategoryAssigner is not None:
            try:
                self.category_assigner = CategoryAssigner()
            except Exception as e:
                logger.warning(f"Failed to initialize CategoryAssigner: {e}")
                self.category_assigner = None
        else:
            self.category_assigner = category_assigner
    
    def is_tool_tweet(self, tweet: Dict[str, Any]) -> bool:
        """
        Detect if a tweet is tool-related using keyword matching
        
        Args:
            tweet: Tweet dictionary from scraper (expects 'tweet_text', 'is_retweet', 
                   'engagement_total', 'mentioned_urls')
        
        Returns:
            True if tweet appears to be about a tool, False otherwise
        """
        # Extract tweet text
        text = tweet.get("tweet_text", "").lower()
        
        # Filter out retweets without added context
        # (Apify's is_retweet field indicates pure retweets)
        if tweet.get("is_retweet", False):
            logger.debug("Filtered out: pure retweet")
            return False
        
        # Filter out low-engagement tweets (reduces noise)
        engagement = tweet.get("engagement_total", 0)
        if engagement < ToolExtractionConfig.MIN_ENGAGEMENT:
            logger.debug(f"Filtered out: low engagement ({engagement} < {ToolExtractionConfig.MIN_ENGAGEMENT})")
            return False
        
        # Filter out tweets without URLs (likely just commentary)
        mentioned_urls = tweet.get("mentioned_urls", [])
        if not mentioned_urls:
            logger.debug("Filtered out: no URL in tweet")
            return False
        
        # Check for tool-related keywords
        for keyword in ToolExtractionConfig.TOOL_KEYWORDS:
            if keyword in text:
                logger.debug(f"Matched keyword: '{keyword}'")
                return True
        
        # Additional heuristic: Check for common patterns like "I built X" or "Check out X"
        # This catches tools even without exact keyword matches
        patterns = [
            r'\bi built\b',
            r'\bwe built\b',
            r'\bcheck out\b',
            r'\bintroducing\b',
            r'\bannouncing\b',
            r'\bnew tool\b',
            r'\bjust launched\b',
            r'\bfinally shipped\b'
        ]
        
        for pattern in patterns:
            if re.search(pattern, text, re.IGNORECASE):
                logger.debug(f"Matched pattern: {pattern}")
                return True
        
        return False
    
    def extract_tool_name(self, tweet: Dict[str, Any]) -> Optional[str]:
        """
        Extract tool name from tweet text
        
        Strategy:
        1. Look for @ mentions (often the tool's Twitter handle)
        2. Look for quoted phrases (e.g., "Tool Name")
        3. Look for capitalized phrases after keywords
        4. Extract first noun phrase
        
        Args:
            tweet: Tweet dictionary
        
        Returns:
            Extracted tool name or None
        """
        text = tweet.get("tweet_text", "")
        
        # Strategy 1: Look for @ mentions (excluding the author)
        mentions = re.findall(r'@(\w+)', text)
        author = tweet.get("author", "")
        
        # Filter out the author's own handle and common accounts
        filtered_mentions = [
            m for m in mentions 
            if m.lower() != author.lower() and m.lower() not in ['openai', 'anthropic', 'google']
        ]
        
        if filtered_mentions:
            # Use first mention as tool name (capitalize properly)
            return filtered_mentions[0].replace('_', ' ').title()
        
        # Strategy 2: Look for quoted phrases
        quoted = re.findall(r'"([^"]+)"', text)
        if quoted:
            # Use first quoted phrase
            return quoted[0][:50]  # Limit to 50 chars
        
        # Strategy 3: Look for capitalized phrases after keywords
        # E.g., "Introducing ToolName" or "Check out MyTool"
        for keyword in ["introducing", "check out", "launched", "built", "releasing"]:
            pattern = rf'{keyword}\s+([A-Z][A-Za-z0-9\s]+?)(?:\s*[:\-,\.]|$)'
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                name = match.group(1).strip()
                # Extract up to first punctuation or short phrase
                name = re.split(r'[:\-,\.]', name)[0].strip()
                if len(name) > 2 and len(name) < 50:
                    return name
        
        # Strategy 4: Extract first capitalized multi-word phrase
        # Look for sequences of capitalized words (likely proper nouns)
        cap_phrases = re.findall(r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\b', text)
        if cap_phrases:
            return cap_phrases[0]
        
        # Strategy 5: Fallback - extract from URL
        mentioned_urls = tweet.get("mentioned_urls", [])
        if mentioned_urls:
            url = mentioned_urls[0]
            domain = urlparse(url).netloc
            # Remove common prefixes/suffixes
            name = domain.replace('www.', '').replace('.com', '').replace('.ai', '').replace('.io', '')
            if name:
                return name.replace('-', ' ').replace('_', ' ').title()
        
        # Could not extract tool name
        logger.warning("Failed to extract tool name from tweet")
        return None
    
    def select_best_url(self, urls: List[str]) -> Optional[str]:
        """
        Select the best URL from a list of URLs in a tweet
        
        Prioritization:
        1. GitHub/product pages over blog posts
        2. Subdomains like app., try., demo. (likely the tool itself)
        3. First URL as fallback
        
        Args:
            urls: List of URLs from tweet
        
        Returns:
            Selected URL or None
        """
        if not urls:
            return None
        
        if len(urls) == 1:
            return urls[0]
        
        # Score each URL
        url_scores = []
        for url in urls:
            score = 0
            domain = urlparse(url).netloc.lower()
            
            # Prioritize GitHub and similar
            if any(priority in domain for priority in ToolExtractionConfig.PRIORITY_DOMAINS):
                score += 10
            
            # Deprioritize blog posts
            if any(blog in domain for blog in ToolExtractionConfig.BLOG_DOMAINS):
                score -= 5
            
            # Prioritize HTTPS
            if url.startswith('https://'):
                score += 1
            
            url_scores.append((url, score))
        
        # Sort by score and return highest
        url_scores.sort(key=lambda x: x[1], reverse=True)
        return url_scores[0][0]
    
    def slugify(self, text: str) -> str:
        """
        Convert text to URL-friendly slug
        
        Args:
            text: Text to slugify
        
        Returns:
            Slugified text (lowercase, hyphens, alphanumeric only)
        """
        if not text:
            return ""
        
        # Convert to lowercase
        slug = text.lower()
        
        # Replace spaces and underscores with hyphens
        slug = re.sub(r'[\s_]+', '-', slug)
        
        # Remove non-alphanumeric characters (except hyphens)
        slug = re.sub(r'[^a-z0-9\-]', '', slug)
        
        # Remove multiple consecutive hyphens
        slug = re.sub(r'-+', '-', slug)
        
        # Strip leading/trailing hyphens
        slug = slug.strip('-')
        
        return slug
    
    def extract_tool_from_tweet(self, tweet: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Extract AI tool information from a tweet
        
        Args:
            tweet: Tweet dictionary from scraper with fields:
                - tweet_text: str
                - author: str
                - tweet_url: str
                - mentioned_urls: List[str]
                - timestamp: str
                - likes: int
                - retweets: int
                - replies: int
                - engagement_total: int
                - is_retweet: bool
                - is_reply: bool
        
        Returns:
            Dictionary with extracted tool data:
                - name: str (tool name)
                - url: str (tool URL)
                - description: str (tweet text, up to 280 chars)
                - slug: str (URL-friendly identifier)
                - category: str (inferred category)
                - category_confidence: float (confidence in category)
                - source: dict (metadata about the tweet)
            Returns None if tweet is not tool-related or extraction fails
        """
        # Check if this is a tool-related tweet
        if not self.is_tool_tweet(tweet):
            return None
        
        # Extract tool name
        tool_name = self.extract_tool_name(tweet)
        if not tool_name:
            logger.info("Skipping tweet - could not extract tool name")
            return None
        
        # Select best URL
        mentioned_urls = tweet.get("mentioned_urls", [])
        tool_url = self.select_best_url(mentioned_urls)
        if not tool_url:
            logger.info(f"Skipping tweet - no valid URL for tool '{tool_name}'")
            return None
        
        # Extract description (full tweet text, up to 280 chars)
        description = tweet.get("tweet_text", "")[:ToolExtractionConfig.MAX_DESCRIPTION_LENGTH]
        
        # Generate slug
        slug = self.slugify(tool_name)
        if not slug:
            # Fallback: use domain name as slug
            slug = self.slugify(urlparse(tool_url).netloc.replace('www.', ''))
        
        # Infer category using CategoryAssigner
        category = "other"
        category_confidence = 0.0
        
        if self.category_assigner:
            try:
                category_result = self.category_assigner.assign_category(
                    name=tool_name,
                    description=description,
                    url=tool_url
                )
                category = category_result.get("category", "other")
                category_confidence = category_result.get("confidence", 0.0)
            except Exception as e:
                logger.warning(f"Category assignment failed: {e}")
        
        # Build source metadata
        source_metadata = {
            "platform": "twitter",
            "tweet_url": tweet.get("tweet_url", ""),
            "author": tweet.get("author", ""),
            "author_name": tweet.get("author_name", ""),
            "timestamp": tweet.get("timestamp", ""),
            "engagement": {
                "likes": tweet.get("likes", 0),
                "retweets": tweet.get("retweets", 0),
                "replies": tweet.get("replies", 0),
                "total": tweet.get("engagement_total", 0)
            }
        }
        
        return {
            "name": tool_name,
            "url": tool_url,
            "description": description,
            "slug": slug,
            "category": category,
            "category_confidence": category_confidence,
            "source": source_metadata
        }


# Convenience function for single-call usage
def extract_tool_from_tweet(tweet: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """
    Convenience function to extract tool data from a tweet without creating an extractor instance
    
    Args:
        tweet: Tweet dictionary from scraper
    
    Returns:
        Extracted tool data or None
    """
    extractor = TwitterToolExtractor()
    return extractor.extract_tool_from_tweet(tweet)


def main():
    """Demo/test entry point"""
    import json
    
    # Sample test tweets
    test_tweets = [
        {
            "tweet_text": "Just launched CodeAI - an AI-powered code completion tool! Check it out at https://codeai.com",
            "author": "johndoe",
            "author_name": "John Doe",
            "tweet_url": "https://twitter.com/johndoe/status/123456789",
            "mentioned_urls": ["https://codeai.com"],
            "timestamp": "2024-01-15T10:30:00Z",
            "likes": 150,
            "retweets": 45,
            "replies": 12,
            "engagement_total": 207,
            "is_retweet": False,
            "is_reply": False
        },
        {
            "tweet_text": "Excited to release ImageGen Pro - create stunning AI art in seconds! https://imagegen.ai",
            "author": "aiartist",
            "author_name": "AI Artist",
            "tweet_url": "https://twitter.com/aiartist/status/123456790",
            "mentioned_urls": ["https://imagegen.ai"],
            "timestamp": "2024-01-15T11:00:00Z",
            "likes": 320,
            "retweets": 89,
            "replies": 23,
            "engagement_total": 432,
            "is_retweet": False,
            "is_reply": False
        },
        {
            "tweet_text": "RT @someone: Check out this cool tool!",
            "author": "retweeter",
            "author_name": "Retweeter",
            "tweet_url": "https://twitter.com/retweeter/status/123456791",
            "mentioned_urls": [],
            "timestamp": "2024-01-15T12:00:00Z",
            "likes": 5,
            "retweets": 0,
            "replies": 0,
            "engagement_total": 5,
            "is_retweet": True,
            "is_reply": False
        }
    ]
    
    print("="*60)
    print("Twitter Tool Extraction Demo")
    print("="*60)
    
    extractor = TwitterToolExtractor()
    
    for i, tweet in enumerate(test_tweets, 1):
        print(f"\n--- Test Tweet {i} ---")
        print(f"Text: {tweet['tweet_text']}")
        print(f"Author: @{tweet['author']}")
        print(f"Engagement: {tweet['engagement_total']}")
        
        result = extractor.extract_tool_from_tweet(tweet)
        
        if result:
            print(f"\n✅ EXTRACTED:")
            print(f"  Name: {result['name']}")
            print(f"  URL: {result['url']}")
            print(f"  Slug: {result['slug']}")
            print(f"  Category: {result['category']} (confidence: {result['category_confidence']:.2f})")
            print(f"  Description: {result['description'][:80]}...")
        else:
            print(f"\n❌ NOT A TOOL TWEET (filtered out)")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
