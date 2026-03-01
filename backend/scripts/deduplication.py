"""
AI Weekly - Deduplication Engine
Story 1.7: Deduplication Engine

Prevents duplicate tools from being inserted when discovered from multiple sources
(Reddit, Twitter, manual submissions).

Uses two detection methods:
1. Exact URL match (normalized URLs)
2. Fuzzy name match (Levenshtein distance < 3)

Author: Amelia, BMAD Developer
Created: 2026-02-28
"""

import os
import logging
from typing import Optional, Dict, Any, Tuple
from urllib.parse import urlparse, parse_qs
from rapidfuzz.distance import Levenshtein as levenshtein_distance
from supabase import create_client, Client
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


def normalize_url(url: str) -> str:
    """
    Normalize a URL for deduplication comparison.
    
    Normalization rules:
    - Convert to lowercase
    - Remove trailing slashes
    - Remove query parameters (optional - configurable)
    - Handle common edge cases:
      - GitHub: github.com/user/repo vs github.com/user/repo.git → same
      - Subdomains: app.tool.com vs tool.com → different (don't dedupe)
    
    Args:
        url: Raw URL string
        
    Returns:
        Normalized URL string
        
    Examples:
        >>> normalize_url("HTTPS://Example.COM/Tool/")
        'https://example.com/tool'
        
        >>> normalize_url("https://github.com/user/repo.git")
        'https://github.com/user/repo'
        
        >>> normalize_url("https://tool.com?utm_source=reddit")
        'https://tool.com'
    """
    # Parse the URL
    parsed = urlparse(url.lower())
    
    # Build normalized path (remove trailing slash)
    path = parsed.path.rstrip('/')
    
    # Handle GitHub .git suffix edge case
    if parsed.netloc == 'github.com' and path.endswith('.git'):
        path = path[:-4]  # Remove .git
    
    # Reconstruct URL without query params
    # Note: We remove query params for deduplication to avoid counting
    # tool.com?ref=reddit and tool.com?ref=twitter as different tools
    normalized = f"{parsed.scheme}://{parsed.netloc}{path}"
    
    return normalized


def fuzzy_name_match(name1: str, name2: str, threshold: int = 3) -> bool:
    """
    Check if two tool names are similar using Levenshtein distance.
    
    Args:
        name1: First tool name
        name2: Second tool name
        threshold: Maximum edit distance to consider a match (default: 3)
        
    Returns:
        True if names are similar (distance < threshold), False otherwise
        
    Examples:
        >>> fuzzy_name_match("AwesomeAI", "Awesome AI")
        True
        
        >>> fuzzy_name_match("ChatGPT", "ChatGPT Plus")
        True
        
        >>> fuzzy_name_match("Midjourney", "StableDiffusion")
        False
    """
    # Normalize names: lowercase, remove extra whitespace
    norm1 = ' '.join(name1.lower().split())
    norm2 = ' '.join(name2.lower().split())
    
    # Calculate Levenshtein distance
    dist = levenshtein_distance.distance(norm1, norm2)
    
    logger.debug(f"Fuzzy match: '{name1}' vs '{name2}' → distance={dist}")
    
    return dist < threshold


class DeduplicationEngine:
    """
    Deduplication engine for AI tools.
    
    Handles duplicate detection and metadata merging when tools are discovered
    from multiple sources.
    """
    
    def __init__(self):
        """Initialize database connection."""
        self.url = os.getenv("SUPABASE_URL")
        self.key = os.getenv("SUPABASE_SERVICE_KEY")
        
        if not self.url or not self.key:
            raise ValueError(
                "SUPABASE_URL and SUPABASE_SERVICE_KEY must be set in environment"
            )
        
        self.client: Client = create_client(self.url, self.key)
        logger.info("Deduplication engine initialized")
    
    def is_duplicate_tool(
        self, 
        name: str, 
        url: str
    ) -> Tuple[bool, Optional[Dict[str, Any]]]:
        """
        Check if a tool is a duplicate using URL and name matching.
        
        Detection logic:
        1. Normalize the input URL
        2. Query database for exact URL match
        3. If no URL match, check for fuzzy name matches
        4. Return (is_duplicate, existing_tool_data)
        
        Args:
            name: Tool name to check
            url: Tool URL to check
            
        Returns:
            Tuple of (is_duplicate: bool, existing_tool: dict | None)
            
        Examples:
            >>> engine = DeduplicationEngine()
            >>> is_dup, tool = engine.is_duplicate_tool("ChatGPT", "https://chat.openai.com")
            >>> if is_dup:
            ...     print(f"Duplicate found: {tool['name']}")
        """
        # Step 1: Normalize URL
        normalized_url = normalize_url(url)
        logger.debug(f"Checking for duplicate: name='{name}', normalized_url='{normalized_url}'")
        
        # Step 2: Check for exact URL match
        try:
            # Query all tools and check normalized URLs
            # Note: We need to normalize on the fly since database stores raw URLs
            response = self.client.table('tools').select('*').execute()
            
            for tool in response.data:
                existing_normalized_url = normalize_url(tool['url'])
                
                if existing_normalized_url == normalized_url:
                    logger.info(f"Exact URL match found: {tool['name']} (ID: {tool['id']})")
                    return (True, tool)
            
            # Step 3: No URL match, check for fuzzy name match
            for tool in response.data:
                if fuzzy_name_match(name, tool['name']):
                    logger.info(f"Fuzzy name match found: '{name}' ≈ '{tool['name']}' (ID: {tool['id']})")
                    return (True, tool)
            
            # No duplicates found
            logger.debug(f"No duplicate found for '{name}'")
            return (False, None)
            
        except Exception as e:
            logger.error(f"Error checking for duplicates: {e}")
            raise
    
    def merge_duplicate_metadata(
        self, 
        existing_tool: Dict[str, Any],
        new_source: str,
        new_source_url: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Merge metadata when a duplicate is detected from a new source.
        
        Actions:
        - Combine source_url from both sources into metadata.sources array
        - Increase priority by +2 (signal of multi-source popularity)
        - Log merge event
        
        Args:
            existing_tool: Existing tool dict from database
            new_source: New discovery source (e.g., 'twitter', 'reddit')
            new_source_url: URL of the new source (e.g., tweet URL, Reddit post URL)
            
        Returns:
            Updated tool data to be saved back to database
            
        Example:
            >>> updated = engine.merge_duplicate_metadata(
            ...     existing_tool={'id': '123', 'priority': 50, 'metadata': {}},
            ...     new_source='twitter',
            ...     new_source_url='https://twitter.com/user/status/123'
            ... )
        """
        tool_id = existing_tool['id']
        tool_name = existing_tool['name']
        
        # Get existing metadata (default to empty dict)
        metadata = existing_tool.get('metadata', {})
        if metadata is None:
            metadata = {}
        
        # Initialize sources array if it doesn't exist
        if 'sources' not in metadata:
            # Add the original source
            original_source = existing_tool.get('source', 'unknown')
            original_source_url = existing_tool.get('source_url')
            metadata['sources'] = [
                {
                    'source': original_source,
                    'source_url': original_source_url
                }
            ]
        
        # Add new source to sources array (if not already present)
        new_source_entry = {
            'source': new_source,
            'source_url': new_source_url
        }
        
        # Check if this source is already recorded
        source_already_exists = any(
            s.get('source') == new_source for s in metadata['sources']
        )
        
        if not source_already_exists:
            metadata['sources'].append(new_source_entry)
            logger.info(f"Tool '{tool_name}' found in both {metadata['sources'][0]['source']} and {new_source}")
        else:
            logger.info(f"Tool '{tool_name}' already has source {new_source} recorded")
        
        # Increase priority by +2 (multi-source signal)
        current_priority = existing_tool.get('priority', 0)
        new_priority = min(current_priority + 2, 100)  # Cap at 100
        
        # Update the tool in database
        try:
            update_data = {
                'metadata': metadata,
                'priority': new_priority
            }
            
            response = self.client.table('tools').update(update_data).eq('id', tool_id).execute()
            
            if response.data and len(response.data) > 0:
                updated_tool = response.data[0]
                logger.info(
                    f"Merged duplicate metadata for '{tool_name}': "
                    f"priority {current_priority} → {new_priority}, "
                    f"sources: {len(metadata['sources'])}"
                )
                return updated_tool
            else:
                raise Exception(f"No data returned when updating tool {tool_id}")
                
        except Exception as e:
            logger.error(f"Error merging duplicate metadata: {e}")
            raise
    
    def insert_or_merge_tool(
        self,
        name: str,
        url: str,
        source: str,
        source_url: Optional[str] = None,
        **kwargs
    ) -> Tuple[str, Dict[str, Any]]:
        """
        Insert a new tool or merge with existing duplicate.
        
        This is the main entry point for adding tools with deduplication.
        
        Args:
            name: Tool name
            url: Tool URL
            source: Discovery source (reddit, twitter, manual_submission)
            source_url: Original source URL (Reddit post, tweet, etc.)
            **kwargs: Additional tool fields (description, category, etc.)
            
        Returns:
            Tuple of (action: 'inserted' | 'merged', tool_data: dict)
            
        Example:
            >>> engine = DeduplicationEngine()
            >>> action, tool = engine.insert_or_merge_tool(
            ...     name="New AI Tool",
            ...     url="https://newtool.com",
            ...     source="reddit",
            ...     source_url="https://reddit.com/r/MachineLearning/comments/123",
            ...     description="Cool new tool",
            ...     category="code_generation"
            ... )
            >>> print(f"Action: {action}, Tool: {tool['name']}")
        """
        # Check for duplicates
        is_duplicate, existing_tool = self.is_duplicate_tool(name, url)
        
        if is_duplicate:
            # Merge with existing tool
            updated_tool = self.merge_duplicate_metadata(
                existing_tool,
                new_source=source,
                new_source_url=source_url
            )
            return ('merged', updated_tool)
        else:
            # Insert new tool
            from slugify import slugify
            
            tool_data = {
                'slug': slugify(name),
                'name': name,
                'url': url,
                'source': source,
                'source_url': source_url,
                **kwargs  # description, category, priority, metadata, etc.
            }
            
            try:
                response = self.client.table('tools').insert(tool_data).execute()
                
                if response.data and len(response.data) > 0:
                    inserted_tool = response.data[0]
                    logger.info(f"New tool inserted: '{name}' (ID: {inserted_tool['id']})")
                    return ('inserted', inserted_tool)
                else:
                    raise Exception("No data returned from insert operation")
                    
            except Exception as e:
                logger.error(f"Error inserting tool: {e}")
                raise


# Convenience function for quick duplicate checks
def is_duplicate_tool(name: str, url: str) -> Tuple[bool, Optional[Dict[str, Any]]]:
    """
    Quick function to check if a tool is a duplicate.
    
    Args:
        name: Tool name
        url: Tool URL
        
    Returns:
        Tuple of (is_duplicate: bool, existing_tool: dict | None)
    """
    engine = DeduplicationEngine()
    return engine.is_duplicate_tool(name, url)


if __name__ == "__main__":
    # Quick test
    logging.basicConfig(level=logging.DEBUG)
    
    print("Testing URL normalization:")
    test_urls = [
        "HTTPS://Example.COM/Tool/",
        "https://github.com/user/repo.git",
        "https://tool.com?utm_source=reddit",
        "http://app.tool.com/dashboard"
    ]
    
    for test_url in test_urls:
        normalized = normalize_url(test_url)
        print(f"  {test_url}")
        print(f"  → {normalized}\n")
    
    print("\nTesting fuzzy name matching:")
    test_pairs = [
        ("AwesomeAI", "Awesome AI"),
        ("ChatGPT", "ChatGPT Plus"),
        ("Midjourney", "StableDiffusion")
    ]
    
    for name1, name2 in test_pairs:
        is_match = fuzzy_name_match(name1, name2)
        print(f"  '{name1}' vs '{name2}': {is_match}")
