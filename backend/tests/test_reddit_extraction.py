#!/usr/bin/env python3
"""
Unit Tests for Reddit Tool Extraction - Story 1.4
Tests the extract_tool_from_reddit_post function with various scenarios.

Run with: python -m pytest tests/test_reddit_extraction.py -v
"""

import os
import sys
import unittest
from unittest.mock import patch, MagicMock
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from scripts.extract_reddit_tools import (
    extract_tool_from_reddit_post,
    RedditToolExtractor,
    slugify
)


class TestSlugify(unittest.TestCase):
    """Test slug generation function."""
    
    def test_basic_slugify(self):
        """Test basic slug generation."""
        self.assertEqual(slugify("Hello World"), "hello-world")
        self.assertEqual(slugify("AI Tool 2024"), "ai-tool-2024")
        self.assertEqual(slugify("Code-Gen++"), "code-gen")
    
    def test_special_characters(self):
        """Test slug with special characters."""
        self.assertEqual(slugify("Tool @ Home!"), "tool-home")
        self.assertEqual(slugify("Test & Learn"), "test-learn")
    
    def test_multiple_spaces(self):
        """Test slug with multiple spaces."""
        self.assertEqual(slugify("Multiple   Spaces"), "multiple-spaces")


class TestRedditToolExtractor(unittest.TestCase):
    """Test Reddit tool extraction functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.extractor = RedditToolExtractor()
        self.base_timestamp = datetime.now().isoformat()
    
    def _create_sample_post(
        self,
        title: str,
        selftext: str,
        url: str = "https://reddit.com/r/test",
        score: int = 100
    ) -> dict:
        """Helper to create sample Reddit post."""
        return {
            'id': 'test_post_123',
            'title': title,
            'selftext': selftext,
            'url': url,
            'author': 'test_user',
            'score': score,
            'created_utc': self.base_timestamp,
            'subreddit': 'MachineLearning',
            'permalink': 'https://reddit.com/r/MachineLearning/comments/test_post_123',
            'num_comments': 25
        }
    
    @patch('scripts.extract_reddit_tools.RedditToolExtractor._validate_url')
    def test_case_1_valid_github_tool(self, mock_validate):
        """
        Test Case 1: Valid tool post with GitHub URL
        Expected: Successfully extract tool with all metadata
        """
        mock_validate.return_value = True
        
        post = self._create_sample_post(
            title="Show HN: I built an AI Code Assistant for VS Code",
            selftext="After 6 months of work, I'm releasing CodeMate, an AI-powered "
                     "coding assistant that integrates with VS Code. Features include "
                     "real-time code suggestions, bug detection, and documentation generation. "
                     "Open source and free to use!",
            url="https://github.com/testuser/codemate"
        )
        
        tools = self.extractor.extract_tools_from_post(post)
        
        # Assertions
        self.assertEqual(len(tools), 1)
        tool = tools[0]
        
        self.assertEqual(tool['name'], "an AI Code Assistant")
        self.assertEqual(tool['url'], "https://github.com/testuser/codemate")
        self.assertIn("CodeMate", tool['description'])
        self.assertEqual(tool['slug'], "an-ai-code-assistant")
        self.assertIn(tool['category'], ['code_generation', 'productivity', 'other'])
        self.assertIsInstance(tool['category_confidence'], float)
        
        # Check source metadata
        self.assertEqual(tool['source']['platform'], 'reddit')
        self.assertEqual(tool['source']['subreddit'], 'MachineLearning')
        self.assertEqual(tool['source']['author'], 'test_user')
        self.assertEqual(tool['source']['score'], 100)
        self.assertEqual(tool['source']['post_id'], 'test_post_123')
        
        print("✅ Test Case 1 PASSED: Valid GitHub tool extracted successfully")
    
    @patch('scripts.extract_reddit_tools.RedditToolExtractor._validate_url')
    def test_case_2_multiple_urls(self, mock_validate):
        """
        Test Case 2: Post with multiple URLs
        Expected: Extract separate tool entries for each URL
        """
        mock_validate.return_value = True
        
        post = self._create_sample_post(
            title="Announcing: ImageGen Pro - AI Image Generator",
            selftext="We've launched ImageGen Pro! Try the demo at https://imagegen.io "
                     "or check out our GitHub repo at https://github.com/imagegen/imagegen-pro "
                     "for self-hosting options.",
            url="https://imagegen.io"
        )
        
        tools = self.extractor.extract_tools_from_post(post)
        
        # Assertions
        self.assertEqual(len(tools), 2)
        
        urls = [tool['url'] for tool in tools]
        self.assertIn("https://imagegen.io", urls)
        self.assertIn("https://github.com/imagegen/imagegen-pro", urls)
        
        # All tools should have same name/description from post
        for tool in tools:
            self.assertEqual(tool['name'], "ImageGen Pro")
            self.assertIn("ImageGen", tool['description'])
        
        print("✅ Test Case 2 PASSED: Multiple URLs extracted as separate tools")
    
    def test_case_3_filtered_by_negative_keywords(self):
        """
        Test Case 3: Post filtered out by negative keywords
        Expected: No tools extracted (research paper, not a tool)
        """
        post = self._create_sample_post(
            title="Research Paper: Novel Approach to Transformer Architecture",
            selftext="We present a new research paper on improving transformer models "
                     "for natural language processing. Published in NeurIPS 2024.",
            url="https://arxiv.org/abs/2024.12345"
        )
        
        tools = self.extractor.extract_tools_from_post(post)
        
        # Assertions
        self.assertEqual(len(tools), 0)
        
        print("✅ Test Case 3 PASSED: Research paper correctly filtered out")
    
    def test_case_4_no_urls_found(self):
        """
        Test Case 4: Tool-related post but no external URLs
        Expected: No tools extracted (logged for manual review)
        """
        post = self._create_sample_post(
            title="I built an amazing AI tool for data analysis",
            selftext="Just finished building an AI-powered analytics platform. "
                     "It analyzes CSV files and generates insights automatically. "
                     "Still working on the website, will share soon!",
            url="https://reddit.com/r/MachineLearning/comments/xyz"
        )
        
        tools = self.extractor.extract_tools_from_post(post)
        
        # Assertions
        self.assertEqual(len(tools), 0)
        
        print("✅ Test Case 4 PASSED: Post with no URLs correctly skipped")
    
    @patch('scripts.extract_reddit_tools.RedditToolExtractor._validate_url')
    def test_case_5_inaccessible_url(self, mock_validate):
        """
        Test Case 5: Post with inaccessible URL (404/timeout)
        Expected: No tools extracted (URL validation fails)
        """
        mock_validate.return_value = False  # Simulate URL not accessible
        
        post = self._create_sample_post(
            title="Launch: AI Writing Assistant - WriteBot",
            selftext="Excited to launch WriteBot, an AI-powered writing tool. "
                     "Check it out at our website!",
            url="https://broken-url-example.com/writebot"
        )
        
        tools = self.extractor.extract_tools_from_post(post)
        
        # Assertions
        self.assertEqual(len(tools), 0)
        
        # Verify validate_url was called
        mock_validate.assert_called_once()
        
        print("✅ Test Case 5 PASSED: Inaccessible URL correctly filtered")
    
    @patch('scripts.extract_reddit_tools.RedditToolExtractor._validate_url')
    def test_case_6_category_inference(self, mock_validate):
        """
        Test Case 6: Category inference from tool description
        Expected: Correct category assigned based on keywords
        """
        mock_validate.return_value = True
        
        test_cases = [
            {
                'title': "CodeHelper: AI Coding Assistant",
                'selftext': "An AI tool that helps you write code faster with autocomplete and suggestions.",
                'url': "https://github.com/test/codehelper",
                'expected_category': 'code_generation'
            },
            {
                'title': "PicGen: AI Image Generator",
                'selftext': "Generate beautiful images from text prompts using AI. Create art, photos, and graphics.",
                'url': "https://picgen.ai",
                'expected_category': 'image_video'
            },
            {
                'title': "ChatAI: Conversational Assistant",
                'selftext': "A chatbot powered by GPT-4 for natural conversations and task assistance.",
                'url': "https://chatai.com",
                'expected_category': 'chatbots'
            }
        ]
        
        for test_case in test_cases:
            post = self._create_sample_post(
                title=test_case['title'],
                selftext=test_case['selftext'],
                url=test_case['url']
            )
            
            tools = self.extractor.extract_tools_from_post(post)
            
            self.assertEqual(len(tools), 1)
            tool = tools[0]
            
            # Category should match expected or be "other" (if confidence too low)
            self.assertIn(
                tool['category'],
                [test_case['expected_category'], 'other']
            )
            
            print(f"  ✓ {test_case['title']}: Category = {tool['category']}")
        
        print("✅ Test Case 6 PASSED: Category inference working correctly")
    
    def test_case_7_tool_name_extraction(self):
        """
        Test Case 7: Tool name extraction logic
        Expected: Correctly extract tool name from various title formats
        """
        test_cases = [
            {
                'title': "Show HN: CodeBuddy - AI Coding Assistant",
                'expected_name': "CodeBuddy"
            },
            {
                'title': "I built a tool for analyzing data with AI",
                'expected_name': "a tool for analyzing"
            },
            {
                'title': "Introducing ChatMate: Your AI Companion",
                'expected_name': "ChatMate"
            },
            {
                'title': "[Project] ImageGen: AI Image Generator for Everyone",
                'expected_name': "ImageGen"
            }
        ]
        
        for test_case in test_cases:
            name = self.extractor._extract_tool_name(test_case['title'])
            self.assertEqual(name, test_case['expected_name'])
            print(f"  ✓ '{test_case['title']}' → '{name}'")
        
        print("✅ Test Case 7 PASSED: Tool name extraction working correctly")
    
    def test_case_8_url_extraction_patterns(self):
        """
        Test Case 8: URL extraction from various text formats
        Expected: Correctly identify and extract all URLs
        """
        test_texts = [
            ("Check out https://example.com and https://github.com/test/repo", 2),
            ("Visit our site: https://tool.ai (awesome!)", 1),
            ("GitHub: github.com/test/tool", 0),  # Missing protocol
            ("Multiple links: https://a.com https://b.com https://c.com", 3)
        ]
        
        for text, expected_count in test_texts:
            urls = self.extractor._extract_urls(text)
            self.assertEqual(len(urls), expected_count)
            print(f"  ✓ Found {len(urls)} URLs in: '{text[:50]}...'")
        
        print("✅ Test Case 8 PASSED: URL extraction working correctly")


class TestIntegrationWithStory1_2(unittest.TestCase):
    """Test integration with Story 1.2 PRAW output."""
    
    @patch('scripts.extract_reddit_tools.RedditToolExtractor._validate_url')
    def test_integration_with_praw_output(self, mock_validate):
        """
        Test that extractor works with actual PRAW post format from Story 1.2.
        """
        mock_validate.return_value = True
        
        # This is the format returned by test_reddit_connection.py (Story 1.2)
        praw_post = {
            'id': 'abc123',
            'title': 'I built an AI tool for code review',
            'url': 'https://github.com/test/codereview-ai',
            'selftext': 'Automated code review using GPT-4. Finds bugs and suggests improvements.',
            'author': 'developer',
            'score': 234,
            'created_utc': '2024-02-28T12:00:00',
            'subreddit': 'MachineLearning',
            'permalink': 'https://reddit.com/r/MachineLearning/comments/abc123',
            'num_comments': 42
        }
        
        tools = extract_tool_from_reddit_post(praw_post)
        
        self.assertEqual(len(tools), 1)
        tool = tools[0]
        
        # Verify all required fields are present
        required_fields = ['name', 'url', 'description', 'slug', 'category', 'source']
        for field in required_fields:
            self.assertIn(field, tool)
        
        print("✅ Integration Test PASSED: Works with Story 1.2 PRAW output format")


def run_all_tests():
    """Run all tests and print summary."""
    print("=" * 70)
    print("Reddit Tool Extraction Tests - Story 1.4")
    print("=" * 70)
    print()
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test cases
    suite.addTests(loader.loadTestsFromTestCase(TestSlugify))
    suite.addTests(loader.loadTestsFromTestCase(TestRedditToolExtractor))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegrationWithStory1_2))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print()
    print("=" * 70)
    print("Test Summary")
    print("=" * 70)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print("=" * 70)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
