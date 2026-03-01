"""
AI Weekly - Deduplication Engine Unit Tests
Story 1.7: Deduplication Engine

Comprehensive test suite for URL normalization and duplicate detection.

Author: Amelia, BMAD Developer
Created: 2026-02-28
"""

import pytest
import os
from unittest.mock import Mock, patch, MagicMock
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from scripts.deduplication import (
    normalize_url,
    fuzzy_name_match,
    DeduplicationEngine,
    is_duplicate_tool
)


# ============================================================================
# URL Normalization Tests
# ============================================================================

class TestURLNormalization:
    """Test suite for URL normalization function."""
    
    def test_lowercase_conversion(self):
        """Test that URLs are converted to lowercase."""
        url = "HTTPS://Example.COM/Tool"
        expected = "https://example.com/tool"
        assert normalize_url(url) == expected
    
    def test_trailing_slash_removal(self):
        """Test that trailing slashes are removed."""
        url = "https://example.com/tool/"
        expected = "https://example.com/tool"
        assert normalize_url(url) == expected
    
    def test_query_params_removal(self):
        """Test that query parameters are removed."""
        url = "https://tool.com?utm_source=reddit&ref=twitter"
        expected = "https://tool.com"
        assert normalize_url(url) == expected
    
    def test_http_vs_https(self):
        """Test that http and https are kept distinct (not normalized to same)."""
        url1 = "http://example.com/tool"
        url2 = "https://example.com/tool"
        # They should normalize differently (preserve scheme)
        assert normalize_url(url1) == "http://example.com/tool"
        assert normalize_url(url2) == "https://example.com/tool"
    
    def test_github_git_suffix(self):
        """Test that GitHub .git suffix is removed."""
        url = "https://github.com/user/repo.git"
        expected = "https://github.com/user/repo"
        assert normalize_url(url) == expected
    
    def test_subdomain_preserved(self):
        """Test that subdomains are preserved (app.tool.com != tool.com)."""
        url1 = "https://app.tool.com"
        url2 = "https://tool.com"
        assert normalize_url(url1) != normalize_url(url2)
    
    def test_complex_url_normalization(self):
        """Test complex URL with multiple features."""
        url = "HTTPS://GitHub.COM/User/Repo.git/?tab=readme"
        expected = "https://github.com/user/repo"
        assert normalize_url(url) == expected


# ============================================================================
# Fuzzy Name Matching Tests
# ============================================================================

class TestFuzzyNameMatching:
    """Test suite for fuzzy name matching using Levenshtein distance."""
    
    def test_exact_match(self):
        """Test that exact matches return True."""
        assert fuzzy_name_match("ChatGPT", "ChatGPT") is True
    
    def test_case_insensitive(self):
        """Test that matching is case-insensitive."""
        assert fuzzy_name_match("chatgpt", "ChatGPT") is True
    
    def test_space_difference(self):
        """Test that names with space differences match (distance < 3)."""
        # "AwesomeAI" vs "Awesome AI" → distance = 1 (adding space)
        assert fuzzy_name_match("AwesomeAI", "Awesome AI") is True
    
    def test_minor_typo(self):
        """Test that minor typos match (distance < 3)."""
        # "ChatGTP" vs "ChatGPT" → distance = 2 (swap P and T)
        assert fuzzy_name_match("ChatGTP", "ChatGPT") is True
    
    def test_small_addition(self):
        """Test that small additions match (distance < 3)."""
        # "AI Tool" vs "AI Tools" → distance = 1 (adding 's')
        assert fuzzy_name_match("AI Tool", "AI Tools") is True
    
    def test_different_tools_no_match(self):
        """Test that completely different names don't match."""
        # "Midjourney" vs "StableDiffusion" → distance > 3
        assert fuzzy_name_match("Midjourney", "StableDiffusion") is False
    
    def test_similar_but_different_tools(self):
        """Test that similar but distinct tools don't match."""
        # "ChatGPT" vs "ChatGPT Plus" → distance = 5 (adding " Plus")
        # Should NOT match (distance >= 3)
        assert fuzzy_name_match("ChatGPT", "ChatGPT Plus") is False
    
    def test_whitespace_normalization(self):
        """Test that extra whitespace is normalized."""
        assert fuzzy_name_match("AI   Tool", "AI Tool") is True


# ============================================================================
# Deduplication Engine Tests
# ============================================================================

class TestDeduplicationEngine:
    """Test suite for DeduplicationEngine class."""
    
    @pytest.fixture
    def mock_supabase_client(self):
        """Create a mock Supabase client for testing."""
        with patch('scripts.deduplication.create_client') as mock_create:
            mock_client = MagicMock()
            mock_create.return_value = mock_client
            
            # Set environment variables
            os.environ['SUPABASE_URL'] = 'https://test.supabase.co'
            os.environ['SUPABASE_SERVICE_KEY'] = 'test-key-123'
            
            yield mock_client
    
    def test_exact_url_match(self, mock_supabase_client):
        """Test that exact URL matches are detected."""
        # Mock database response
        existing_tool = {
            'id': '123',
            'name': 'ChatGPT',
            'url': 'https://chat.openai.com',
            'priority': 90
        }
        
        mock_response = Mock()
        mock_response.data = [existing_tool]
        mock_supabase_client.table.return_value.select.return_value.execute.return_value = mock_response
        
        engine = DeduplicationEngine()
        is_dup, tool = engine.is_duplicate_tool('ChatGPT', 'https://chat.openai.com/')
        
        assert is_dup is True
        assert tool['name'] == 'ChatGPT'
    
    def test_url_match_with_trailing_slash(self, mock_supabase_client):
        """Test that URLs match even with different trailing slashes."""
        existing_tool = {
            'id': '456',
            'name': 'GitHub Copilot',
            'url': 'https://github.com/features/copilot/',
            'priority': 85
        }
        
        mock_response = Mock()
        mock_response.data = [existing_tool]
        mock_supabase_client.table.return_value.select.return_value.execute.return_value = mock_response
        
        engine = DeduplicationEngine()
        is_dup, tool = engine.is_duplicate_tool('GitHub Copilot', 'https://github.com/features/copilot')
        
        assert is_dup is True
    
    def test_fuzzy_name_match_detection(self, mock_supabase_client):
        """Test that fuzzy name matches are detected when URLs differ."""
        existing_tool = {
            'id': '789',
            'name': 'AwesomeAI',
            'url': 'https://awesomeai.com',
            'priority': 70
        }
        
        mock_response = Mock()
        mock_response.data = [existing_tool]
        mock_supabase_client.table.return_value.select.return_value.execute.return_value = mock_response
        
        engine = DeduplicationEngine()
        # Different URL but similar name
        is_dup, tool = engine.is_duplicate_tool('Awesome AI', 'https://awesome-ai.io')
        
        assert is_dup is True
        assert tool['name'] == 'AwesomeAI'
    
    def test_no_duplicate_found(self, mock_supabase_client):
        """Test that non-duplicates are correctly identified."""
        existing_tool = {
            'id': '111',
            'name': 'ChatGPT',
            'url': 'https://chat.openai.com',
            'priority': 90
        }
        
        mock_response = Mock()
        mock_response.data = [existing_tool]
        mock_supabase_client.table.return_value.select.return_value.execute.return_value = mock_response
        
        engine = DeduplicationEngine()
        is_dup, tool = engine.is_duplicate_tool('Midjourney', 'https://midjourney.com')
        
        assert is_dup is False
        assert tool is None
    
    def test_merge_duplicate_metadata(self, mock_supabase_client):
        """Test that duplicate metadata is merged correctly."""
        existing_tool = {
            'id': '222',
            'name': 'Cool AI Tool',
            'url': 'https://cooltool.ai',
            'source': 'reddit',
            'source_url': 'https://reddit.com/r/ML/comments/123',
            'priority': 50,
            'metadata': {}
        }
        
        # Mock update response
        updated_tool = {
            **existing_tool,
            'priority': 52,
            'metadata': {
                'sources': [
                    {'source': 'reddit', 'source_url': 'https://reddit.com/r/ML/comments/123'},
                    {'source': 'twitter', 'source_url': 'https://twitter.com/user/status/456'}
                ]
            }
        }
        
        mock_update_response = Mock()
        mock_update_response.data = [updated_tool]
        mock_supabase_client.table.return_value.update.return_value.eq.return_value.execute.return_value = mock_update_response
        
        engine = DeduplicationEngine()
        result = engine.merge_duplicate_metadata(
            existing_tool,
            new_source='twitter',
            new_source_url='https://twitter.com/user/status/456'
        )
        
        # Check that priority increased by 2
        assert result['priority'] == 52
        
        # Check that sources array was created
        assert 'sources' in result['metadata']
        assert len(result['metadata']['sources']) == 2
    
    def test_merge_from_three_sources(self, mock_supabase_client):
        """Test merging tool discovered from three sources (Reddit, Twitter, manual)."""
        # Tool initially from Reddit
        existing_tool = {
            'id': '333',
            'name': 'Popular AI Tool',
            'url': 'https://populartool.ai',
            'source': 'reddit',
            'source_url': 'https://reddit.com/r/AI/comments/111',
            'priority': 50,
            'metadata': {
                'sources': [
                    {'source': 'reddit', 'source_url': 'https://reddit.com/r/AI/comments/111'}
                ]
            }
        }
        
        # First merge: Twitter
        updated_tool_1 = {
            **existing_tool,
            'priority': 52,
            'metadata': {
                'sources': [
                    {'source': 'reddit', 'source_url': 'https://reddit.com/r/AI/comments/111'},
                    {'source': 'twitter', 'source_url': 'https://twitter.com/user/status/222'}
                ]
            }
        }
        
        # Second merge: Manual submission
        updated_tool_2 = {
            **updated_tool_1,
            'priority': 54,
            'metadata': {
                'sources': [
                    {'source': 'reddit', 'source_url': 'https://reddit.com/r/AI/comments/111'},
                    {'source': 'twitter', 'source_url': 'https://twitter.com/user/status/222'},
                    {'source': 'manual_submission', 'source_url': None}
                ]
            }
        }
        
        mock_update_response = Mock()
        mock_update_response.data = [updated_tool_2]
        mock_supabase_client.table.return_value.update.return_value.eq.return_value.execute.return_value = mock_update_response
        
        engine = DeduplicationEngine()
        
        # Simulate second merge (already has reddit and twitter)
        result = engine.merge_duplicate_metadata(
            updated_tool_1,
            new_source='manual_submission',
            new_source_url=None
        )
        
        # Priority should be 54 (50 + 2 + 2)
        assert result['priority'] == 54
        
        # Should have 3 sources
        assert len(result['metadata']['sources']) == 3
    
    def test_insert_or_merge_new_tool(self, mock_supabase_client):
        """Test inserting a new tool when no duplicate exists."""
        # Mock no existing tools
        mock_select_response = Mock()
        mock_select_response.data = []
        mock_supabase_client.table.return_value.select.return_value.execute.return_value = mock_select_response
        
        # Mock insert response
        new_tool = {
            'id': '999',
            'slug': 'brand-new-tool',
            'name': 'Brand New Tool',
            'url': 'https://brandnew.ai',
            'source': 'reddit',
            'priority': 0
        }
        mock_insert_response = Mock()
        mock_insert_response.data = [new_tool]
        mock_supabase_client.table.return_value.insert.return_value.execute.return_value = mock_insert_response
        
        engine = DeduplicationEngine()
        action, tool = engine.insert_or_merge_tool(
            name='Brand New Tool',
            url='https://brandnew.ai',
            source='reddit',
            category='code_generation'
        )
        
        assert action == 'inserted'
        assert tool['name'] == 'Brand New Tool'
    
    def test_insert_or_merge_duplicate_tool(self, mock_supabase_client):
        """Test merging when duplicate is detected."""
        existing_tool = {
            'id': '888',
            'name': 'Existing Tool',
            'url': 'https://existingtool.ai',
            'source': 'twitter',
            'priority': 60,
            'metadata': {}
        }
        
        # Mock select response
        mock_select_response = Mock()
        mock_select_response.data = [existing_tool]
        mock_supabase_client.table.return_value.select.return_value.execute.return_value = mock_select_response
        
        # Mock update response
        updated_tool = {
            **existing_tool,
            'priority': 62
        }
        mock_update_response = Mock()
        mock_update_response.data = [updated_tool]
        mock_supabase_client.table.return_value.update.return_value.eq.return_value.execute.return_value = mock_update_response
        
        engine = DeduplicationEngine()
        action, tool = engine.insert_or_merge_tool(
            name='Existing Tool',
            url='https://existingtool.ai',
            source='reddit'
        )
        
        assert action == 'merged'
        assert tool['priority'] == 62


# ============================================================================
# Edge Cases and Integration Tests
# ============================================================================

class TestEdgeCases:
    """Test edge cases and error handling."""
    
    def test_empty_url(self):
        """Test handling of empty URL."""
        # Empty URLs will be normalized but may have empty scheme/netloc
        result = normalize_url("")
        # Just verify it doesn't crash
        assert result is not None
    
    def test_invalid_url_format(self):
        """Test handling of invalid URL format."""
        # Should still normalize, even if malformed
        result = normalize_url("not-a-valid-url")
        assert result is not None
    
    def test_priority_cap_at_100(self):
        """Test that priority is capped at 100."""
        with patch('scripts.deduplication.create_client') as mock_create:
            mock_client = MagicMock()
            mock_create.return_value = mock_client
            
            os.environ['SUPABASE_URL'] = 'https://test.supabase.co'
            os.environ['SUPABASE_SERVICE_KEY'] = 'test-key-123'
            
            existing_tool = {
                'id': '777',
                'name': 'High Priority Tool',
                'url': 'https://highpriority.ai',
                'priority': 99,
                'metadata': {}
            }
            
            # Priority should cap at 100, not go to 101
            updated_tool = {
                **existing_tool,
                'priority': 100  # Capped
            }
            
            mock_update_response = Mock()
            mock_update_response.data = [updated_tool]
            mock_client.table.return_value.update.return_value.eq.return_value.execute.return_value = mock_update_response
            
            engine = DeduplicationEngine()
            result = engine.merge_duplicate_metadata(
                existing_tool,
                new_source='reddit'
            )
            
            assert result['priority'] == 100


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
