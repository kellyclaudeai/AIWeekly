#!/usr/bin/env python3
"""
AI Weekly - Priority Scoring Logic
Story 1.9: Priority Scoring for Tool Discovery

This module implements priority scoring to rank discovered tools for testing order,
balancing community interest (Reddit upvotes, Twitter engagement) with category 
diversity and manual submissions.

Usage:
    from scripts.priority_scoring import calculate_priority_score, update_tool_priorities
    
    # Score a single tool
    score = calculate_priority_score(tool, category_counts)
    
    # Update all pending tools
    update_tool_priorities(db_client)

Scoring Formula:
    raw_score = (
        (reddit_upvotes * 0.4) +
        (twitter_engagement * 0.3) +  # likes + retweets
        (category_diversity_bonus * 0.2) +
        (manual_submission_flag * 0.1)
    )
    normalized_score = min(100, raw_score / max_score_seen * 100)
"""

import os
import sys
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timezone
from collections import defaultdict

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Configuration constants
REDDIT_WEIGHT = 0.4
TWITTER_WEIGHT = 0.3
CATEGORY_DIVERSITY_WEIGHT = 0.2
MANUAL_SUBMISSION_WEIGHT = 0.1

CATEGORY_DIVERSITY_BONUS = 10
MANUAL_SUBMISSION_BONUS = 5

DEFAULT_TWITTER_ENGAGEMENT = 10  # Median fallback for missing Twitter data


def extract_reddit_upvotes(tool: Dict[str, Any]) -> int:
    """
    Extract Reddit upvotes from tool metadata.
    
    Args:
        tool: Tool dictionary with metadata field
    
    Returns:
        Reddit upvotes (0 if not available)
    """
    metadata = tool.get('metadata', {})
    
    # Check multiple possible locations for Reddit upvotes
    # (to handle different data structures from Story 1.4)
    if isinstance(metadata, dict):
        # Direct metadata field
        if 'reddit_upvotes' in metadata:
            return int(metadata['reddit_upvotes'])
        
        # Nested in source object
        source = metadata.get('source', {})
        if isinstance(source, dict) and 'score' in source:
            return int(source['score'])
    
    # Check top-level source field (alternative structure)
    source = tool.get('source', {})
    if isinstance(source, str):
        # If source is just "reddit", check metadata
        if source == 'reddit' and 'metadata' in tool:
            meta = tool['metadata']
            if isinstance(meta, dict) and 'score' in meta:
                return int(meta['score'])
    elif isinstance(source, dict):
        # Source is an object with nested data
        if 'score' in source:
            return int(source['score'])
    
    return 0


def extract_twitter_engagement(tool: Dict[str, Any]) -> int:
    """
    Extract Twitter engagement (likes + retweets) from tool metadata.
    
    Args:
        tool: Tool dictionary with metadata field
    
    Returns:
        Twitter engagement score (likes + retweets, or DEFAULT_TWITTER_ENGAGEMENT if not available)
    """
    metadata = tool.get('metadata', {})
    
    if isinstance(metadata, dict):
        # Check for direct twitter_likes and twitter_retweets fields
        likes = metadata.get('twitter_likes', 0)
        retweets = metadata.get('twitter_retweets', 0)
        
        if likes > 0 or retweets > 0:
            return int(likes) + int(retweets)
        
        # Check nested engagement object
        engagement = metadata.get('engagement', {})
        if isinstance(engagement, dict):
            likes = engagement.get('likes', 0)
            retweets = engagement.get('retweets', 0)
            if likes > 0 or retweets > 0:
                return int(likes) + int(retweets)
        
        # Check nested source object
        source = metadata.get('source', {})
        if isinstance(source, dict):
            engagement = source.get('engagement', {})
            if isinstance(engagement, dict):
                likes = engagement.get('likes', 0)
                retweets = engagement.get('retweets', 0)
                if likes > 0 or retweets > 0:
                    return int(likes) + int(retweets)
    
    # Check top-level source field (alternative structure)
    source = tool.get('source', {})
    if isinstance(source, dict):
        engagement = source.get('engagement', {})
        if isinstance(engagement, dict):
            likes = engagement.get('likes', 0)
            retweets = engagement.get('retweets', 0)
            if likes > 0 or retweets > 0:
                return int(likes) + int(retweets)
    
    # Check if this is a Twitter tool with no engagement data yet
    source_platform = None
    if isinstance(metadata, dict):
        source_obj = metadata.get('source', {})
        if isinstance(source_obj, dict):
            source_platform = source_obj.get('platform')
    
    if source_platform == 'twitter':
        # Twitter tool without engagement data - use default median
        return DEFAULT_TWITTER_ENGAGEMENT
    
    return 0


def calculate_category_diversity_bonus(
    tool: Dict[str, Any],
    category_counts: Dict[str, int]
) -> float:
    """
    Calculate category diversity bonus for underrepresented categories.
    
    Tools in categories with fewer pending items get a +10 point bonus.
    
    Args:
        tool: Tool dictionary with category field
        category_counts: Dictionary mapping category -> count of pending tools
    
    Returns:
        Diversity bonus (0 or CATEGORY_DIVERSITY_BONUS)
    """
    category = tool.get('category', 'other')
    
    if not category_counts:
        # No category data available - no bonus
        return 0
    
    # Find the median category count
    counts = list(category_counts.values())
    if not counts:
        return 0
    
    counts.sort()
    median_count = counts[len(counts) // 2]
    
    # Tools in categories with below-median representation get the bonus
    tool_category_count = category_counts.get(category, 0)
    
    if tool_category_count < median_count:
        logger.debug(
            f"Category diversity bonus applied: {category} "
            f"({tool_category_count} tools < {median_count} median)"
        )
        return CATEGORY_DIVERSITY_BONUS
    
    return 0


def calculate_manual_submission_bonus(tool: Dict[str, Any]) -> float:
    """
    Calculate bonus for manual submissions.
    
    Manual submissions get a +5 point bonus to reward user requests.
    
    Args:
        tool: Tool dictionary with source field
    
    Returns:
        Manual submission bonus (0 or MANUAL_SUBMISSION_BONUS)
    """
    # Check source field (can be string or object)
    source = tool.get('source', '')
    
    if isinstance(source, str):
        if source == 'manual_submission':
            return MANUAL_SUBMISSION_BONUS
    elif isinstance(source, dict):
        # Check platform field in source object
        if source.get('platform') == 'manual_submission':
            return MANUAL_SUBMISSION_BONUS
    
    return 0


def calculate_time_based_priority(tool: Dict[str, Any]) -> int:
    """
    Calculate time-based priority for tools with no engagement data.
    
    Older tools get higher priority (inverse of days since discovery).
    
    Args:
        tool: Tool dictionary with discovered_at timestamp
    
    Returns:
        Time-based priority score (0-100)
    """
    discovered_at = tool.get('discovered_at')
    
    if not discovered_at:
        return 50  # Default mid-priority
    
    try:
        # Parse timestamp
        if isinstance(discovered_at, str):
            discovered_dt = datetime.fromisoformat(discovered_at.replace('Z', '+00:00'))
        elif isinstance(discovered_at, datetime):
            discovered_dt = discovered_at
        else:
            return 50
        
        # Calculate days since discovery
        now = datetime.now(timezone.utc)
        days_old = (now - discovered_dt).days
        
        # Older tools get higher scores (decay over 30 days)
        # Day 0: 100, Day 30+: 0
        score = max(0, min(100, 100 - (days_old * 3.33)))
        
        return int(score)
        
    except (ValueError, TypeError) as e:
        logger.warning(f"Error parsing discovered_at timestamp: {e}")
        return 50


def calculate_priority_score(
    tool: Dict[str, Any],
    category_counts: Optional[Dict[str, int]] = None,
    max_score_seen: Optional[float] = None
) -> float:
    """
    Calculate priority score for a tool.
    
    Scoring formula:
        score = (
            (reddit_upvotes * 0.4) +
            (twitter_engagement * 0.3) +
            (category_diversity_bonus * 0.2) +
            (manual_submission_flag * 0.1)
        )
    
    Normalized to 0-100 scale: min(100, score / max_score_seen * 100)
    
    Edge cases:
    - Tool with no engagement data: Falls back to time-based priority (older = higher)
    - Twitter tool without engagement: Uses DEFAULT_TWITTER_ENGAGEMENT (10)
    
    Args:
        tool: Tool dictionary from database
        category_counts: Optional dict mapping category -> count of pending tools
        max_score_seen: Optional maximum raw score for normalization
    
    Returns:
        Normalized priority score (0-100)
    """
    # Extract engagement metrics
    reddit_upvotes = extract_reddit_upvotes(tool)
    twitter_engagement = extract_twitter_engagement(tool)
    
    # Calculate bonuses
    if category_counts is None:
        category_counts = {}
    
    diversity_bonus = calculate_category_diversity_bonus(tool, category_counts)
    manual_bonus = calculate_manual_submission_bonus(tool)
    
    # Check if tool has any engagement data
    has_engagement = reddit_upvotes > 0 or twitter_engagement > 0
    
    if not has_engagement:
        # Fallback to time-based priority for new tools
        logger.debug(f"Tool '{tool.get('name')}' has no engagement data - using time-based priority")
        time_score = calculate_time_based_priority(tool)
        
        # Still apply bonuses
        bonus_score = (diversity_bonus * CATEGORY_DIVERSITY_WEIGHT) + (manual_bonus * MANUAL_SUBMISSION_WEIGHT)
        
        # Blend time score with bonuses
        return min(100, time_score + bonus_score)
    
    # Calculate raw score using weighted formula
    raw_score = (
        (reddit_upvotes * REDDIT_WEIGHT) +
        (twitter_engagement * TWITTER_WEIGHT) +
        (diversity_bonus * CATEGORY_DIVERSITY_WEIGHT) +
        (manual_bonus * MANUAL_SUBMISSION_WEIGHT)
    )
    
    # Normalize to 0-100 scale
    if max_score_seen and max_score_seen > 0:
        normalized_score = min(100, (raw_score / max_score_seen) * 100)
    else:
        # No max_score provided - use raw score directly (will be normalized in batch processing)
        normalized_score = min(100, raw_score)
    
    logger.debug(
        f"Tool '{tool.get('name')}': "
        f"reddit={reddit_upvotes}, twitter={twitter_engagement}, "
        f"diversity={diversity_bonus}, manual={manual_bonus} "
        f"→ raw={raw_score:.2f}, normalized={normalized_score:.2f}"
    )
    
    return normalized_score


def get_category_counts(tools: List[Dict[str, Any]]) -> Dict[str, int]:
    """
    Count tools by category to calculate diversity bonuses.
    
    Args:
        tools: List of tool dictionaries
    
    Returns:
        Dictionary mapping category -> count
    """
    counts: Dict[str, int] = defaultdict(int)
    
    for tool in tools:
        category = tool.get('category', 'other')
        counts[category] += 1
    
    return dict(counts)


def update_tool_priorities(
    db_client,
    status_filter: str = 'pending',
    dry_run: bool = False
) -> Dict[str, Any]:
    """
    Update priority scores for all tools with given status.
    
    This function:
    1. Fetches all pending tools from database
    2. Calculates category counts for diversity bonuses
    3. Calculates raw scores for all tools
    4. Normalizes scores to 0-100 scale
    5. Updates priority field in database
    
    Args:
        db_client: Database client with .table() method (Supabase client)
        status_filter: Status to filter tools (default: 'pending')
        dry_run: If True, calculate scores but don't update database
    
    Returns:
        Dictionary with summary statistics:
            - total_tools: Number of tools processed
            - max_score: Maximum raw score seen
            - avg_score: Average normalized score
            - updated_tools: List of updated tool IDs
    """
    logger.info(f"Fetching tools with status='{status_filter}'...")
    
    # Fetch all pending tools
    try:
        response = db_client.table('tools').select('*').eq('status', status_filter).execute()
        tools = response.data
    except Exception as e:
        logger.error(f"Failed to fetch tools: {e}")
        raise
    
    if not tools:
        logger.warning(f"No tools found with status='{status_filter}'")
        return {
            'total_tools': 0,
            'max_score': 0,
            'avg_score': 0,
            'updated_tools': []
        }
    
    logger.info(f"Found {len(tools)} tools to score")
    
    # Calculate category counts for diversity bonuses
    category_counts = get_category_counts(tools)
    logger.info(f"Category distribution: {dict(category_counts)}")
    
    # First pass: Calculate raw scores to find max
    raw_scores = []
    for tool in tools:
        # Calculate score without normalization
        score = calculate_priority_score(tool, category_counts, max_score_seen=None)
        raw_scores.append(score)
    
    # Find max score for normalization
    max_score = max(raw_scores) if raw_scores else 1.0
    logger.info(f"Max raw score: {max_score:.2f}")
    
    # Second pass: Normalize scores and update database
    updated_tools = []
    total_score = 0
    
    for i, tool in enumerate(tools):
        # Calculate normalized score
        normalized_score = calculate_priority_score(tool, category_counts, max_score_seen=max_score)
        total_score += normalized_score
        
        # Round to integer for storage
        priority_score = int(round(normalized_score))
        
        logger.info(
            f"Tool: {tool['name'][:40]:40s} | "
            f"Category: {tool['category']:20s} | "
            f"Score: {priority_score:3d}"
        )
        
        if not dry_run:
            try:
                # Update priority field in database
                db_client.table('tools').update({
                    'priority': priority_score
                }).eq('id', tool['id']).execute()
                
                updated_tools.append(tool['id'])
                
            except Exception as e:
                logger.error(f"Failed to update tool {tool['id']}: {e}")
    
    avg_score = total_score / len(tools) if tools else 0
    
    summary = {
        'total_tools': len(tools),
        'max_score': max_score,
        'avg_score': avg_score,
        'updated_tools': updated_tools
    }
    
    if dry_run:
        logger.info("DRY RUN - No database updates performed")
    else:
        logger.info(f"Updated {len(updated_tools)} tools successfully")
    
    return summary


def main():
    """Command-line entry point for priority scoring"""
    import argparse
    from dotenv import load_dotenv
    from supabase import create_client
    
    # Load environment variables
    load_dotenv()
    
    parser = argparse.ArgumentParser(
        description='Calculate priority scores for AI Weekly tools'
    )
    parser.add_argument(
        '--status',
        default='pending',
        help='Status filter for tools (default: pending)'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Calculate scores without updating database'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose debug logging'
    )
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Initialize database connection
    supabase_url = os.getenv('SUPABASE_URL')
    supabase_key = os.getenv('SUPABASE_SERVICE_KEY')
    
    if not supabase_url or not supabase_key:
        logger.error("SUPABASE_URL and SUPABASE_SERVICE_KEY must be set in environment")
        return 1
    
    db_client = create_client(supabase_url, supabase_key)
    
    # Run priority scoring
    try:
        summary = update_tool_priorities(
            db_client,
            status_filter=args.status,
            dry_run=args.dry_run
        )
        
        print("\n" + "="*70)
        print("Priority Scoring Summary")
        print("="*70)
        print(f"Total tools processed: {summary['total_tools']}")
        print(f"Max raw score: {summary['max_score']:.2f}")
        print(f"Average normalized score: {summary['avg_score']:.2f}")
        print(f"Tools updated: {len(summary['updated_tools'])}")
        print("="*70)
        
        return 0
        
    except Exception as e:
        logger.error(f"Priority scoring failed: {e}")
        return 1


if __name__ == '__main__':
    sys.exit(main())
