#!/usr/bin/env python3
"""
Reddit Tool Extraction Module - Story 1.4
Extracts AI tool information from Reddit posts using keyword matching and URL detection.

Requirements:
- Keywords configuration: config/keywords.json
- Category assignment module: tasks/category_assignment.py

Usage:
    from scripts.extract_reddit_tools import extract_tool_from_reddit_post
    
    tools = extract_tool_from_reddit_post(reddit_post)
    for tool in tools:
        print(f"Found tool: {tool['name']} - {tool['url']}")
"""

import os
import sys
import json
import re
import logging
import requests
from typing import List, Dict, Optional
from datetime import datetime
from urllib.parse import urlparse

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from tasks.category_assignment import CategoryAssigner


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def slugify(text: str) -> str:
    """
    Convert text to URL-friendly slug.
    
    Args:
        text: Text to slugify
        
    Returns:
        Lowercase slug with hyphens
    """
    # Convert to lowercase
    text = text.lower()
    # Remove special characters and replace spaces with hyphens
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[-\s]+', '-', text)
    # Remove leading/trailing hyphens
    text = text.strip('-')
    return text


class RedditToolExtractor:
    """Extracts AI tool information from Reddit posts."""
    
    def __init__(self, keywords_path: str = None, validate_urls: bool = True):
        """
        Initialize the extractor with keyword configuration.
        
        Args:
            keywords_path: Path to keywords.json config file. If None, uses default location.
            validate_urls: Whether to validate URL accessibility (default: True)
        """
        if keywords_path is None:
            # Default to config/keywords.json relative to this file
            current_dir = os.path.dirname(os.path.abspath(__file__))
            keywords_path = os.path.join(current_dir, '..', 'config', 'keywords.json')
        
        with open(keywords_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
            self.positive_keywords = config['tool_indicators']['positive']
            self.negative_keywords = config['tool_indicators']['negative']
            self.url_patterns = config['url_patterns']
        
        # Initialize category assigner
        self.category_assigner = CategoryAssigner()
        
        # URL validation settings
        self.validate_urls = validate_urls
        self._url_cache: Dict[str, bool] = {}
    
    def _is_tool_related(self, title: str, body: str) -> bool:
        """
        Determine if a post is tool-related based on keywords.
        Uses word boundary matching to avoid false positives.
        
        Args:
            title: Post title
            body: Post body/selftext
            
        Returns:
            True if post appears to be about an AI tool, False otherwise
        """
        combined_text = f"{title} {body}".lower()
        
        # Check for negative keywords (filters out research papers, questions, etc.)
        # Use word boundaries to avoid false positives (e.g., "help" matching "helps")
        for negative in self.negative_keywords:
            # Create a pattern that matches the keyword as a whole word or phrase
            pattern = r'\b' + re.escape(negative.lower()) + r'\b'
            if re.search(pattern, combined_text):
                logger.debug(f"Post filtered out by negative keyword: {negative}")
                return False
        
        # Check for positive keywords
        for positive in self.positive_keywords:
            # For multi-word phrases, match as-is; for single words, use word boundaries
            if ' ' in positive:
                # Multi-word phrase - match as substring
                if positive.lower() in combined_text:
                    logger.debug(f"Post matched positive keyword: {positive}")
                    return True
            else:
                # Single word - use word boundary
                pattern = r'\b' + re.escape(positive.lower()) + r'\b'
                if re.search(pattern, combined_text):
                    logger.debug(f"Post matched positive keyword: {positive}")
                    return True
        
        return False
    
    def _extract_urls(self, text: str) -> List[str]:
        """
        Extract URLs from text using regex patterns.
        
        Args:
            text: Text to extract URLs from
            
        Returns:
            List of unique URLs found
        """
        urls = []
        
        # Extract all HTTP/HTTPS URLs
        general_pattern = self.url_patterns['general']
        matches = re.findall(general_pattern, text)
        
        for match in matches:
            # Clean up URL (remove trailing punctuation)
            url = match.rstrip('.,;:!?)')
            if url and url not in urls:
                urls.append(url)
        
        return urls
    
    def _validate_url(self, url: str, timeout: int = 5) -> bool:
        """
        Check if URL is accessible (returns HTTP 200).
        Uses caching to avoid redundant checks.
        
        Args:
            url: URL to validate
            timeout: Request timeout in seconds
            
        Returns:
            True if URL is accessible, False otherwise
        """
        # Check cache first
        if url in self._url_cache:
            return self._url_cache[url]
        
        try:
            response = requests.head(url, timeout=timeout, allow_redirects=True)
            is_valid = response.status_code == 200
            
            # If HEAD fails, try GET (some servers don't support HEAD)
            if not is_valid:
                response = requests.get(url, timeout=timeout, stream=True)
                is_valid = response.status_code == 200
            
            self._url_cache[url] = is_valid
            return is_valid
            
        except requests.RequestException as e:
            logger.debug(f"URL validation failed for {url}: {e}")
            self._url_cache[url] = False
            return False
    
    def _extract_tool_name(self, title: str) -> str:
        """
        Extract tool name from post title.
        Uses first 5 words or everything before first colon/dash.
        
        Args:
            title: Post title
            
        Returns:
            Extracted tool name
        """
        original_title = title
        
        # Step 1: Remove common prefixes
        prefixes_to_remove = [
            'Show HN:',
            'Show HN',
            '[P]',
            '[Project]',
            '[D]',
            '[Discussion]',
            '[R]',
            '[Research]',
        ]
        
        for prefix in prefixes_to_remove:
            if title.startswith(prefix):
                title = title[len(prefix):].strip()
        
        # Step 2: Remove action words/phrases (with or without colon)
        action_patterns = [
            'Introducing:',
            'Introducing ',
            'Announcing:',
            'Announcing ',
            'Released:',
            'Released ',
            'Launched:',
            'Launched ',
            'I built ',
            'I created ',
            'I made ',
        ]
        
        for action in action_patterns:
            if title.lower().startswith(action.lower()):
                title = title[len(action):].strip()
                break  # Only remove one action word
        
        # Step 3: Extract name using delimiters
        # Priority: colon > dash > pipe > first 5 words
        
        # If there's a colon, take everything before it
        if ':' in title:
            name = title.split(':')[0].strip()
        # If there's a dash preceded by space, take everything before it
        elif ' - ' in title:
            name = title.split(' - ')[0].strip()
        # If there's a pipe, take everything before it
        elif ' | ' in title:
            name = title.split(' | ')[0].strip()
        else:
            # Take first 4 words (reduced from 5 to avoid "for", "with", etc.)
            words = title.split()
            name = ' '.join(words[:4])
        
        # Step 4: Final cleanup - remove trailing prepositions
        trailing_words_to_remove = [' for', ' with', ' by', ' from']
        for trailing in trailing_words_to_remove:
            if name.endswith(trailing):
                name = name[:-len(trailing)].strip()
        
        # If name is empty after cleaning, fallback to original logic
        if not name:
            words = original_title.split()
            name = ' '.join(words[:4])
        
        return name.strip()
    
    def _extract_description(self, body: str) -> str:
        """
        Extract description from post body (first 200 characters).
        
        Args:
            body: Post body/selftext
            
        Returns:
            First 200 characters of body
        """
        if not body:
            return ""
        
        # Remove markdown links and formatting
        clean_body = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', body)
        clean_body = re.sub(r'[*_~`]', '', clean_body)
        
        # Take first 200 characters
        description = clean_body[:200].strip()
        
        # If we cut off mid-word, truncate to last complete word
        if len(clean_body) > 200:
            last_space = description.rfind(' ')
            if last_space > 0:
                description = description[:last_space] + '...'
        
        return description
    
    def extract_tools_from_post(self, post: Dict) -> List[Dict]:
        """
        Extract AI tool information from a Reddit post.
        
        Args:
            post: Reddit post dictionary with keys:
                - id: Post ID
                - title: Post title
                - selftext: Post body
                - url: Post URL (may be external link or reddit permalink)
                - author: Post author
                - score: Post score (upvotes)
                - created_utc: Creation timestamp (ISO format)
                - subreddit: Subreddit name
                - permalink: Reddit permalink
                - num_comments: Number of comments
        
        Returns:
            List of tool dictionaries (one per URL found), each containing:
                - name: Tool name
                - url: Tool URL
                - description: Tool description
                - slug: URL-friendly slug
                - category: Assigned category
                - category_confidence: Category confidence score
                - source: Dictionary with metadata:
                    - platform: "reddit"
                    - subreddit: Subreddit name
                    - post_url: Reddit permalink
                    - author: Post author
                    - score: Post score
                    - timestamp: Creation timestamp
        """
        title = post.get('title', '')
        body = post.get('selftext', '')
        
        # Step 1: Check if post is tool-related
        if not self._is_tool_related(title, body):
            logger.debug(f"Post '{title[:50]}...' is not tool-related")
            return []
        
        # Step 2: Extract URLs from title, body, and post URL
        combined_text = f"{title} {body} {post.get('url', '')}"
        urls = self._extract_urls(combined_text)
        
        # Filter out Reddit URLs (we want external links)
        external_urls = [url for url in urls if 'reddit.com' not in url.lower()]
        
        if not external_urls:
            logger.debug(f"No external URLs found in post '{title[:50]}...'")
            return []
        
        # Step 3: Extract tool information for each URL
        tools = []
        tool_name = self._extract_tool_name(title)
        description = self._extract_description(body)
        
        for url in external_urls:
            # Validate URL accessibility (if enabled)
            if self.validate_urls and not self._validate_url(url):
                logger.debug(f"URL {url} is not accessible, skipping")
                continue
            
            # Generate slug
            slug = slugify(tool_name)
            
            # Assign category
            category_result = self.category_assigner.assign_category(
                name=tool_name,
                description=description,
                url=url
            )
            
            # Build tool dictionary
            tool = {
                'name': tool_name,
                'url': url,
                'description': description,
                'slug': slug,
                'category': category_result['category'],
                'category_confidence': category_result['confidence'],
                'matched_keywords': category_result['matched_keywords'],
                'source': {
                    'platform': 'reddit',
                    'subreddit': post.get('subreddit', ''),
                    'post_url': post.get('permalink', ''),
                    'author': post.get('author', ''),
                    'score': post.get('score', 0),
                    'timestamp': post.get('created_utc', ''),
                    'post_id': post.get('id', '')
                }
            }
            
            tools.append(tool)
            logger.info(f"✅ Extracted tool: {tool_name} ({url}) - Category: {category_result['category']}")
        
        return tools


def extract_tool_from_reddit_post(post: Dict) -> List[Dict]:
    """
    Convenience function to extract tools from a Reddit post.
    
    Args:
        post: Reddit post dictionary
        
    Returns:
        List of extracted tool dictionaries
    """
    extractor = RedditToolExtractor()
    return extractor.extract_tools_from_post(post)


# Example usage and testing
if __name__ == "__main__":
    # Test with sample Reddit post
    sample_post = {
        'id': 'test123',
        'title': 'Show HN: I built an AI coding assistant that runs locally',
        'selftext': 'After months of development, I\'m excited to release CodeBuddy, '
                    'a privacy-focused AI coding assistant that runs entirely on your machine. '
                    'No cloud dependencies, no data collection. Check it out on GitHub!',
        'url': 'https://github.com/example/codebuddy',
        'author': 'developer123',
        'score': 342,
        'created_utc': datetime.now().isoformat(),
        'subreddit': 'MachineLearning',
        'permalink': 'https://reddit.com/r/MachineLearning/comments/test123',
        'num_comments': 45
    }
    
    print("=" * 70)
    print("Reddit Tool Extraction Test")
    print("=" * 70)
    
    tools = extract_tool_from_reddit_post(sample_post)
    
    if tools:
        print(f"\n✅ Extracted {len(tools)} tool(s):\n")
        for i, tool in enumerate(tools, 1):
            print(f"Tool #{i}:")
            print(f"  Name: {tool['name']}")
            print(f"  URL: {tool['url']}")
            print(f"  Slug: {tool['slug']}")
            print(f"  Description: {tool['description'][:100]}...")
            print(f"  Category: {tool['category']} (confidence: {tool['category_confidence']})")
            print(f"  Source: r/{tool['source']['subreddit']} by u/{tool['source']['author']}")
            print(f"  Score: {tool['source']['score']}")
            print()
    else:
        print("\n❌ No tools extracted")
    
    print("=" * 70)
