#!/usr/bin/env python3
"""
AI Weekly - Priority Scoring Unit Tests
Story 1.9: Priority Scoring Logic - Test Coverage

Tests all scoring factors:
1. Reddit upvotes extraction and weighting
2. Twitter engagement extraction and weighting
3. Category diversity bonus
4. Manual submission bonus
5. Score normalization
6. Edge cases (missing data, new tools)
7. Time-based priority fallback
8. Integration with database schema
"""

import pytest
import sys
import os
from datetime import datetime, timedelta, timezone
from typing import Dict, Any

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from scripts.priority_scoring import (
    calculate_priority_score,
    extract_reddit_upvotes,
    extract_twitter_engagement,
    calculate_category_diversity_bonus,
    calculate_manual_submission_bonus,
    calculate_time_based_priority,
    get_category_counts,
    REDDIT_WEIGHT,
    TWITTER_WEIGHT,
    CATEGORY_DIVERSITY_BONUS,
    MANUAL_SUBMISSION_BONUS,
    DEFAULT_TWITTER_ENGAGEMENT
)


class TestRedditUpvotesExtraction:
    """Test Reddit upvotes extraction from various metadata structures"""
    
    def test_extract_reddit_upvotes_from_metadata(self):
        """Test extraction from metadata.reddit_upvotes"""
        tool = {
            'name': 'TestTool',
            'metadata': {
                'reddit_upvotes': 250
            }
        }
        assert extract_reddit_upvotes(tool) == 250
    
    def test_extract_reddit_upvotes_from_source_score(self):
        """Test extraction from metadata.source.score (Story 1.4 structure)"""
        tool = {
            'name': 'TestTool',
            'metadata': {
                'source': {
                    'score': 342,
                    'platform': 'reddit'
                }
            }
        }
        assert extract_reddit_upvotes(tool) == 342
    
    def test_extract_reddit_upvotes_from_top_level_source(self):
        """Test extraction from top-level source object"""
        tool = {
            'name': 'TestTool',
            'source': {
                'score': 500,
                'platform': 'reddit'
            }
        }
        assert extract_reddit_upvotes(tool) == 500
    
    def test_extract_reddit_upvotes_missing_data(self):
        """Test extraction when no Reddit data is present"""
        tool = {
            'name': 'TestTool',
            'metadata': {}
        }
        assert extract_reddit_upvotes(tool) == 0


class TestTwitterEngagementExtraction:
    """Test Twitter engagement (likes + retweets) extraction"""
    
    def test_extract_twitter_engagement_from_metadata(self):
        """Test extraction from metadata.twitter_likes and metadata.twitter_retweets"""
        tool = {
            'name': 'TestTool',
            'metadata': {
                'twitter_likes': 150,
                'twitter_retweets': 45
            }
        }
        assert extract_twitter_engagement(tool) == 195  # 150 + 45
    
    def test_extract_twitter_engagement_from_nested_engagement(self):
        """Test extraction from metadata.engagement object (Story 1.5 structure)"""
        tool = {
            'name': 'TestTool',
            'metadata': {
                'engagement': {
                    'likes': 320,
                    'retweets': 89
                }
            }
        }
        assert extract_twitter_engagement(tool) == 409  # 320 + 89
    
    def test_extract_twitter_engagement_from_source(self):
        """Test extraction from source.engagement object"""
        tool = {
            'name': 'TestTool',
            'source': {
                'engagement': {
                    'likes': 100,
                    'retweets': 25
                },
                'platform': 'twitter'
            }
        }
        assert extract_twitter_engagement(tool) == 125
    
    def test_extract_twitter_engagement_default_fallback(self):
        """Test fallback to DEFAULT_TWITTER_ENGAGEMENT for Twitter tools without data"""
        tool = {
            'name': 'TestTool',
            'metadata': {
                'source': {
                    'platform': 'twitter'
                }
            }
        }
        assert extract_twitter_engagement(tool) == DEFAULT_TWITTER_ENGAGEMENT
    
    def test_extract_twitter_engagement_missing_data(self):
        """Test extraction when no Twitter data is present"""
        tool = {
            'name': 'TestTool',
            'metadata': {}
        }
        assert extract_twitter_engagement(tool) == 0


class TestCategoryDiversityBonus:
    """Test category diversity bonus calculation"""
    
    def test_category_diversity_bonus_underrepresented(self):
        """Test bonus for under-represented category"""
        tool = {'category': 'research'}
        category_counts = {
            'code_generation': 10,
            'image_video': 8,
            'chatbots': 7,
            'research': 2  # Below median (7)
        }
        bonus = calculate_category_diversity_bonus(tool, category_counts)
        assert bonus == CATEGORY_DIVERSITY_BONUS
    
    def test_category_diversity_bonus_overrepresented(self):
        """Test no bonus for well-represented category"""
        tool = {'category': 'code_generation'}
        category_counts = {
            'code_generation': 10,  # Above median (7)
            'image_video': 8,
            'chatbots': 7,
            'research': 2
        }
        bonus = calculate_category_diversity_bonus(tool, category_counts)
        assert bonus == 0
    
    def test_category_diversity_bonus_no_counts(self):
        """Test fallback when no category counts provided"""
        tool = {'category': 'research'}
        bonus = calculate_category_diversity_bonus(tool, {})
        assert bonus == 0


class TestManualSubmissionBonus:
    """Test manual submission bonus"""
    
    def test_manual_submission_bonus_string_source(self):
        """Test bonus when source is 'manual_submission' string"""
        tool = {'source': 'manual_submission'}
        bonus = calculate_manual_submission_bonus(tool)
        assert bonus == MANUAL_SUBMISSION_BONUS
    
    def test_manual_submission_bonus_object_source(self):
        """Test bonus when source.platform is 'manual_submission'"""
        tool = {
            'source': {
                'platform': 'manual_submission'
            }
        }
        bonus = calculate_manual_submission_bonus(tool)
        assert bonus == MANUAL_SUBMISSION_BONUS
    
    def test_manual_submission_no_bonus(self):
        """Test no bonus for automated sources"""
        tool = {'source': 'reddit'}
        bonus = calculate_manual_submission_bonus(tool)
        assert bonus == 0


class TestTimeBasedPriority:
    """Test time-based priority fallback for tools without engagement"""
    
    def test_time_based_priority_new_tool(self):
        """Test high priority for newly discovered tool"""
        now = datetime.now(timezone.utc)
        tool = {
            'discovered_at': now.isoformat()
        }
        score = calculate_time_based_priority(tool)
        assert 95 <= score <= 100  # Very new tool gets high score
    
    def test_time_based_priority_old_tool(self):
        """Test decreasing priority for older tools"""
        one_week_ago = datetime.now(timezone.utc) - timedelta(days=7)
        tool = {
            'discovered_at': one_week_ago.isoformat()
        }
        score = calculate_time_based_priority(tool)
        # 7 days * 3.33 = ~23 points deducted
        assert 70 <= score <= 80
    
    def test_time_based_priority_very_old_tool(self):
        """Test minimum priority for very old tools"""
        thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)
        tool = {
            'discovered_at': thirty_days_ago.isoformat()
        }
        score = calculate_time_based_priority(tool)
        assert 0 <= score <= 10  # Old tools get low score
    
    def test_time_based_priority_missing_timestamp(self):
        """Test default priority when timestamp is missing"""
        tool = {}
        score = calculate_time_based_priority(tool)
        assert score == 50  # Default mid-priority


class TestPriorityScoreCalculation:
    """Test complete priority score calculation"""
    
    def test_high_reddit_engagement(self):
        """Test scoring for high Reddit engagement (500+ upvotes)"""
        tool = {
            'name': 'HighEngagement',
            'category': 'code_generation',
            'source': 'reddit',
            'metadata': {
                'reddit_upvotes': 500
            }
        }
        category_counts = {'code_generation': 5}
        score = calculate_priority_score(tool, category_counts)
        
        # 500 * 0.4 = 200 (before normalization)
        # Should be high priority
        assert score > 50
    
    def test_combined_reddit_twitter_engagement(self):
        """Test scoring with both Reddit and Twitter engagement"""
        tool = {
            'name': 'MultiPlatform',
            'category': 'image_video',
            'source': 'aggregator',
            'metadata': {
                'reddit_upvotes': 300,
                'twitter_likes': 150,
                'twitter_retweets': 50
            }
        }
        category_counts = {'image_video': 5}
        score = calculate_priority_score(tool, category_counts)
        
        # Reddit: 300 * 0.4 = 120
        # Twitter: (150 + 50) * 0.3 = 60
        # Total raw: 180 (before bonuses and normalization)
        assert score > 0
    
    def test_category_diversity_and_manual_bonus(self):
        """Test scoring with category diversity and manual submission bonuses"""
        tool = {
            'name': 'ManualSubmission',
            'category': 'research',
            'source': 'manual_submission',
            'metadata': {}
        }
        category_counts = {
            'code_generation': 10,
            'research': 2  # Under-represented
        }
        score = calculate_priority_score(tool, category_counts)
        
        # No engagement, so time-based fallback applies
        # But bonuses should still be added:
        # Category diversity: 10 * 0.2 = 2
        # Manual submission: 5 * 0.1 = 0.5
        # Total bonus: 2.5 added to time score
        assert score > 0
    
    def test_edge_case_zero_engagement(self):
        """Test edge case: tool with no engagement data (new Reddit post)"""
        now = datetime.now(timezone.utc)
        tool = {
            'name': 'NewTool',
            'category': 'productivity',
            'source': 'reddit',
            'discovered_at': now.isoformat(),
            'metadata': {
                'reddit_upvotes': 0  # Brand new post
            }
        }
        category_counts = {'productivity': 5}
        score = calculate_priority_score(tool, category_counts)
        
        # Should fall back to time-based priority
        assert 50 <= score <= 100  # New tools get decent priority
    
    def test_score_normalization(self):
        """Test score normalization to 0-100 scale"""
        tool = {
            'name': 'HighScorer',
            'category': 'chatbots',
            'source': 'reddit',
            'metadata': {
                'reddit_upvotes': 1000
            }
        }
        category_counts = {'chatbots': 5}
        
        # Calculate with max_score provided
        max_score = 500.0  # Arbitrary max
        score = calculate_priority_score(tool, category_counts, max_score_seen=max_score)
        
        # Score should be normalized to 0-100 range
        assert 0 <= score <= 100
    
    def test_score_capped_at_100(self):
        """Test that scores are capped at 100"""
        tool = {
            'name': 'ViralTool',
            'category': 'other',
            'source': 'manual_submission',
            'metadata': {
                'reddit_upvotes': 10000,
                'twitter_likes': 5000,
                'twitter_retweets': 2000
            }
        }
        category_counts = {'other': 1}  # Under-represented
        
        # Calculate with very low max_score to force capping
        max_score = 10.0
        score = calculate_priority_score(tool, category_counts, max_score_seen=max_score)
        
        # Should be capped at 100
        assert score == 100


class TestCategoryCountsAggregation:
    """Test category counts calculation"""
    
    def test_get_category_counts(self):
        """Test category counting from tool list"""
        tools = [
            {'category': 'code_generation'},
            {'category': 'code_generation'},
            {'category': 'image_video'},
            {'category': 'research'},
            {'category': 'code_generation'},
        ]
        counts = get_category_counts(tools)
        
        assert counts['code_generation'] == 3
        assert counts['image_video'] == 1
        assert counts['research'] == 1
    
    def test_get_category_counts_empty(self):
        """Test category counting with empty list"""
        counts = get_category_counts([])
        assert counts == {}


class TestIntegrationScenarios:
    """Test realistic integration scenarios"""
    
    def test_typical_reddit_tool(self):
        """Test scoring for typical Reddit-discovered tool"""
        tool = {
            'id': '123',
            'name': 'CodeBuddy',
            'url': 'https://codebuddy.ai',
            'category': 'code_generation',
            'source': 'reddit',
            'discovered_at': (datetime.now(timezone.utc) - timedelta(days=1)).isoformat(),
            'metadata': {
                'source': {
                    'platform': 'reddit',
                    'score': 342,
                    'subreddit': 'MachineLearning'
                }
            }
        }
        category_counts = {'code_generation': 8, 'image_video': 5, 'chatbots': 3}
        score = calculate_priority_score(tool, category_counts)
        
        # Should have decent score from Reddit upvotes
        assert score > 30
    
    def test_typical_twitter_tool(self):
        """Test scoring for typical Twitter-discovered tool"""
        tool = {
            'id': '456',
            'name': 'ImageGen Pro',
            'url': 'https://imagegen.ai',
            'category': 'image_video',
            'source': {
                'platform': 'twitter',
                'engagement': {
                    'likes': 320,
                    'retweets': 89,
                    'replies': 23
                }
            },
            'discovered_at': (datetime.now(timezone.utc) - timedelta(hours=12)).isoformat(),
            'metadata': {}
        }
        category_counts = {'code_generation': 8, 'image_video': 5, 'chatbots': 3}
        score = calculate_priority_score(tool, category_counts)
        
        # Should have decent score from Twitter engagement
        assert score > 30
    
    def test_manual_submission_low_engagement(self):
        """Test scoring for manual submission without engagement data"""
        tool = {
            'id': '789',
            'name': 'UserSubmittedTool',
            'url': 'https://usertool.com',
            'category': 'research',
            'source': 'manual_submission',
            'discovered_at': datetime.now(timezone.utc).isoformat(),
            'metadata': {}
        }
        category_counts = {'code_generation': 8, 'research': 2, 'chatbots': 3}
        score = calculate_priority_score(tool, category_counts)
        
        # Should get bonuses for manual submission + diversity
        # Even without engagement data
        assert score > 40  # Time-based + bonuses


# Run tests with pytest
if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
