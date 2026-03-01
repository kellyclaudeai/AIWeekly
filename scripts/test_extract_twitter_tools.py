#!/usr/bin/env python3
"""
Unit tests for Twitter tool extraction logic
Story 1.5: Tool Extraction Logic - Twitter Parser

Tests cover:
- Tool detection (keyword matching, filtering)
- Tool name extraction (various strategies)
- URL selection (prioritization logic)
- Slug generation
- Category inference integration
- Edge cases (replies, threads, no URLs, etc.)

Run with: python -m pytest test_extract_twitter_tools.py -v
Or: python test_extract_twitter_tools.py
"""

import unittest
import sys
import os

# Add scripts directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from extract_twitter_tools import (
    TwitterToolExtractor,
    extract_tool_from_tweet,
    ToolExtractionConfig
)


class TestToolDetection(unittest.TestCase):
    """Test cases for tool-related tweet detection"""
    
    def setUp(self):
        """Initialize extractor for tests"""
        self.extractor = TwitterToolExtractor()
    
    def test_keyword_detection_launch(self):
        """Test detection of tweets with 'launch' keyword"""
        tweet = {
            "tweet_text": "Just launched my new AI tool!",
            "author": "developer",
            "tweet_url": "https://twitter.com/developer/status/123",
            "mentioned_urls": ["https://mytool.com"],
            "timestamp": "2024-01-15T10:00:00Z",
            "likes": 100,
            "retweets": 20,
            "replies": 5,
            "engagement_total": 125,
            "is_retweet": False,
            "is_reply": False
        }
        
        self.assertTrue(self.extractor.is_tool_tweet(tweet))
    
    def test_keyword_detection_releasing(self):
        """Test detection of tweets with 'releasing' keyword"""
        tweet = {
            "tweet_text": "Releasing version 2.0 of our AI assistant!",
            "author": "startup",
            "tweet_url": "https://twitter.com/startup/status/124",
            "mentioned_urls": ["https://aiassistant.com"],
            "timestamp": "2024-01-15T11:00:00Z",
            "likes": 200,
            "retweets": 50,
            "replies": 15,
            "engagement_total": 265,
            "is_retweet": False,
            "is_reply": False
        }
        
        self.assertTrue(self.extractor.is_tool_tweet(tweet))
    
    def test_keyword_detection_built(self):
        """Test detection of tweets with 'built' keyword"""
        tweet = {
            "tweet_text": "I built a tool to automate code reviews using GPT-4",
            "author": "engineer",
            "tweet_url": "https://twitter.com/engineer/status/125",
            "mentioned_urls": ["https://github.com/engineer/code-review-ai"],
            "timestamp": "2024-01-15T12:00:00Z",
            "likes": 500,
            "retweets": 120,
            "replies": 30,
            "engagement_total": 650,
            "is_retweet": False,
            "is_reply": False
        }
        
        self.assertTrue(self.extractor.is_tool_tweet(tweet))
    
    def test_filter_retweet(self):
        """Test that pure retweets are filtered out"""
        tweet = {
            "tweet_text": "RT @someone: Check out this amazing tool!",
            "author": "retweeter",
            "tweet_url": "https://twitter.com/retweeter/status/126",
            "mentioned_urls": ["https://tool.com"],
            "timestamp": "2024-01-15T13:00:00Z",
            "likes": 10,
            "retweets": 0,
            "replies": 0,
            "engagement_total": 10,
            "is_retweet": True,  # Pure retweet flag
            "is_reply": False
        }
        
        self.assertFalse(self.extractor.is_tool_tweet(tweet))
    
    def test_filter_low_engagement(self):
        """Test that low-engagement tweets are filtered out"""
        tweet = {
            "tweet_text": "Just launched my tool at https://mytool.com",
            "author": "newbie",
            "tweet_url": "https://twitter.com/newbie/status/127",
            "mentioned_urls": ["https://mytool.com"],
            "timestamp": "2024-01-15T14:00:00Z",
            "likes": 5,
            "retweets": 1,
            "replies": 0,
            "engagement_total": 6,  # Below threshold of 50
            "is_retweet": False,
            "is_reply": False
        }
        
        self.assertFalse(self.extractor.is_tool_tweet(tweet))
    
    def test_filter_no_url(self):
        """Test that tweets without URLs are filtered out"""
        tweet = {
            "tweet_text": "I just built an amazing AI tool for data analysis!",
            "author": "developer",
            "tweet_url": "https://twitter.com/developer/status/128",
            "mentioned_urls": [],  # No URL
            "timestamp": "2024-01-15T15:00:00Z",
            "likes": 150,
            "retweets": 30,
            "replies": 10,
            "engagement_total": 190,
            "is_retweet": False,
            "is_reply": False
        }
        
        self.assertFalse(self.extractor.is_tool_tweet(tweet))


class TestToolNameExtraction(unittest.TestCase):
    """Test cases for tool name extraction"""
    
    def setUp(self):
        """Initialize extractor for tests"""
        self.extractor = TwitterToolExtractor()
    
    def test_extract_from_mention(self):
        """Test extraction from @ mention"""
        tweet = {
            "tweet_text": "Check out @CodeAI for AI-powered code completion!",
            "author": "influencer",
            "tweet_url": "https://twitter.com/influencer/status/200",
            "mentioned_urls": ["https://codeai.com"],
            "timestamp": "2024-01-15T10:00:00Z",
            "likes": 100,
            "retweets": 20,
            "replies": 5,
            "engagement_total": 125,
            "is_retweet": False,
            "is_reply": False
        }
        
        name = self.extractor.extract_tool_name(tweet)
        self.assertEqual(name, "Codeai")
    
    def test_extract_from_quotes(self):
        """Test extraction from quoted text"""
        tweet = {
            "tweet_text": 'Just launched "ImageGen Pro" - the best AI image generator!',
            "author": "founder",
            "tweet_url": "https://twitter.com/founder/status/201",
            "mentioned_urls": ["https://imagegen.ai"],
            "timestamp": "2024-01-15T11:00:00Z",
            "likes": 200,
            "retweets": 50,
            "replies": 15,
            "engagement_total": 265,
            "is_retweet": False,
            "is_reply": False
        }
        
        name = self.extractor.extract_tool_name(tweet)
        self.assertEqual(name, "ImageGen Pro")
    
    def test_extract_after_keyword(self):
        """Test extraction of capitalized phrase after keyword"""
        tweet = {
            "tweet_text": "Introducing DataViz AI - visualize your data with AI!",
            "author": "startup",
            "tweet_url": "https://twitter.com/startup/status/202",
            "mentioned_urls": ["https://dataviz.ai"],
            "timestamp": "2024-01-15T12:00:00Z",
            "likes": 300,
            "retweets": 80,
            "replies": 20,
            "engagement_total": 400,
            "is_retweet": False,
            "is_reply": False
        }
        
        name = self.extractor.extract_tool_name(tweet)
        self.assertIn("DataViz", name)
    
    def test_extract_capitalized_phrase(self):
        """Test extraction of capitalized multi-word phrases"""
        tweet = {
            "tweet_text": "Code Assistant is now available for all developers!",
            "author": "company",
            "tweet_url": "https://twitter.com/company/status/203",
            "mentioned_urls": ["https://codeassistant.dev"],
            "timestamp": "2024-01-15T13:00:00Z",
            "likes": 400,
            "retweets": 100,
            "replies": 25,
            "engagement_total": 525,
            "is_retweet": False,
            "is_reply": False
        }
        
        name = self.extractor.extract_tool_name(tweet)
        self.assertEqual(name, "Code Assistant")
    
    def test_extract_from_url_fallback(self):
        """Test extraction from URL as fallback"""
        tweet = {
            "tweet_text": "finally done with this project! link: https://awesome-tool.com",
            "author": "builder",
            "tweet_url": "https://twitter.com/builder/status/204",
            "mentioned_urls": ["https://awesome-tool.com"],
            "timestamp": "2024-01-15T14:00:00Z",
            "likes": 100,
            "retweets": 25,
            "replies": 8,
            "engagement_total": 133,
            "is_retweet": False,
            "is_reply": False
        }
        
        name = self.extractor.extract_tool_name(tweet)
        self.assertIsNotNone(name)
        # Should extract from domain name as fallback
        self.assertTrue("awesome" in name.lower() or "tool" in name.lower())


class TestURLSelection(unittest.TestCase):
    """Test cases for URL selection and prioritization"""
    
    def setUp(self):
        """Initialize extractor for tests"""
        self.extractor = TwitterToolExtractor()
    
    def test_single_url(self):
        """Test selection with single URL"""
        urls = ["https://mytool.com"]
        selected = self.extractor.select_best_url(urls)
        self.assertEqual(selected, "https://mytool.com")
    
    def test_prioritize_github(self):
        """Test GitHub URLs are prioritized over blog posts"""
        urls = [
            "https://medium.com/blog-post-about-tool",
            "https://github.com/user/awesome-tool"
        ]
        selected = self.extractor.select_best_url(urls)
        self.assertIn("github.com", selected)
    
    def test_prioritize_app_subdomain(self):
        """Test app. subdomains are prioritized"""
        urls = [
            "https://blog.mytool.com/announcement",
            "https://app.mytool.com"
        ]
        selected = self.extractor.select_best_url(urls)
        self.assertIn("app.", selected)
    
    def test_deprioritize_blog(self):
        """Test blog posts are deprioritized"""
        urls = [
            "https://dev.to/article",
            "https://mytool.com"
        ]
        selected = self.extractor.select_best_url(urls)
        self.assertEqual(selected, "https://mytool.com")
    
    def test_empty_urls(self):
        """Test handling of empty URL list"""
        urls = []
        selected = self.extractor.select_best_url(urls)
        self.assertIsNone(selected)


class TestSlugGeneration(unittest.TestCase):
    """Test cases for slug generation"""
    
    def setUp(self):
        """Initialize extractor for tests"""
        self.extractor = TwitterToolExtractor()
    
    def test_basic_slug(self):
        """Test basic slug generation"""
        text = "Code Assistant"
        slug = self.extractor.slugify(text)
        self.assertEqual(slug, "code-assistant")
    
    def test_slug_with_special_chars(self):
        """Test slug with special characters"""
        text = "AI Tool 2.0 (Beta)!"
        slug = self.extractor.slugify(text)
        self.assertEqual(slug, "ai-tool-20-beta")
    
    def test_slug_with_underscores(self):
        """Test slug with underscores"""
        text = "code_gen_ai"
        slug = self.extractor.slugify(text)
        self.assertEqual(slug, "code-gen-ai")
    
    def test_slug_multiple_spaces(self):
        """Test slug with multiple spaces"""
        text = "My   Awesome    Tool"
        slug = self.extractor.slugify(text)
        self.assertEqual(slug, "my-awesome-tool")
    
    def test_slug_empty_string(self):
        """Test slug with empty string"""
        text = ""
        slug = self.extractor.slugify(text)
        self.assertEqual(slug, "")


class TestEndToEndExtraction(unittest.TestCase):
    """End-to-end test cases for complete extraction flow"""
    
    def setUp(self):
        """Initialize extractor for tests"""
        self.extractor = TwitterToolExtractor()
    
    def test_successful_extraction_code_tool(self):
        """Test successful extraction of a code generation tool"""
        tweet = {
            "tweet_text": "Just launched CodeAI - AI-powered code completion for developers! Check it out: https://codeai.com",
            "author": "johndoe",
            "author_name": "John Doe",
            "tweet_url": "https://twitter.com/johndoe/status/300",
            "mentioned_urls": ["https://codeai.com"],
            "timestamp": "2024-01-15T10:00:00Z",
            "likes": 250,
            "retweets": 60,
            "replies": 18,
            "engagement_total": 328,
            "is_retweet": False,
            "is_reply": False
        }
        
        result = self.extractor.extract_tool_from_tweet(tweet)
        
        self.assertIsNotNone(result)
        self.assertIn("name", result)
        self.assertIn("url", result)
        self.assertIn("description", result)
        self.assertIn("slug", result)
        self.assertIn("category", result)
        self.assertIn("source", result)
        
        # Check values
        self.assertEqual(result["url"], "https://codeai.com")
        self.assertIsNotNone(result["slug"])
        self.assertEqual(result["source"]["platform"], "twitter")
        self.assertEqual(result["source"]["author"], "johndoe")
    
    def test_successful_extraction_image_tool(self):
        """Test successful extraction of an image generation tool"""
        tweet = {
            "tweet_text": "Releasing ImageGen Pro - create stunning AI art in seconds! Try it: https://imagegen.ai",
            "author": "aiartist",
            "author_name": "AI Artist",
            "tweet_url": "https://twitter.com/aiartist/status/301",
            "mentioned_urls": ["https://imagegen.ai"],
            "timestamp": "2024-01-15T11:00:00Z",
            "likes": 480,
            "retweets": 125,
            "replies": 35,
            "engagement_total": 640,
            "is_retweet": False,
            "is_reply": False
        }
        
        result = self.extractor.extract_tool_from_tweet(tweet)
        
        self.assertIsNotNone(result)
        self.assertIn("ImageGen", result["name"])
        self.assertEqual(result["url"], "https://imagegen.ai")
    
    def test_failed_extraction_retweet(self):
        """Test that pure retweets return None"""
        tweet = {
            "tweet_text": "RT @someone: Check out this cool tool!",
            "author": "retweeter",
            "author_name": "Retweeter",
            "tweet_url": "https://twitter.com/retweeter/status/302",
            "mentioned_urls": ["https://tool.com"],
            "timestamp": "2024-01-15T12:00:00Z",
            "likes": 5,
            "retweets": 0,
            "replies": 0,
            "engagement_total": 5,
            "is_retweet": True,
            "is_reply": False
        }
        
        result = self.extractor.extract_tool_from_tweet(tweet)
        self.assertIsNone(result)
    
    def test_failed_extraction_no_keywords(self):
        """Test that tweets without tool keywords return None"""
        tweet = {
            "tweet_text": "This is just a random tweet about AI with a link https://example.com",
            "author": "random",
            "author_name": "Random User",
            "tweet_url": "https://twitter.com/random/status/303",
            "mentioned_urls": ["https://example.com"],
            "timestamp": "2024-01-15T13:00:00Z",
            "likes": 200,
            "retweets": 50,
            "replies": 10,
            "engagement_total": 260,
            "is_retweet": False,
            "is_reply": False
        }
        
        result = self.extractor.extract_tool_from_tweet(tweet)
        self.assertIsNone(result)
    
    def test_extraction_multiple_urls(self):
        """Test extraction with multiple URLs (should prioritize GitHub)"""
        tweet = {
            "tweet_text": "Built a new CLI tool for AI! Blog post: https://dev.to/mypost Code: https://github.com/user/tool",
            "author": "developer",
            "author_name": "Developer",
            "tweet_url": "https://twitter.com/developer/status/304",
            "mentioned_urls": [
                "https://dev.to/mypost",
                "https://github.com/user/tool"
            ],
            "timestamp": "2024-01-15T14:00:00Z",
            "likes": 350,
            "retweets": 80,
            "replies": 22,
            "engagement_total": 452,
            "is_retweet": False,
            "is_reply": False
        }
        
        result = self.extractor.extract_tool_from_tweet(tweet)
        
        self.assertIsNotNone(result)
        # Should prioritize GitHub URL over dev.to
        self.assertIn("github.com", result["url"])


class TestConvenienceFunction(unittest.TestCase):
    """Test the convenience function"""
    
    def test_convenience_function(self):
        """Test that convenience function works"""
        tweet = {
            "tweet_text": "Launching DataViz AI! https://dataviz.ai",
            "author": "founder",
            "author_name": "Founder",
            "tweet_url": "https://twitter.com/founder/status/400",
            "mentioned_urls": ["https://dataviz.ai"],
            "timestamp": "2024-01-15T10:00:00Z",
            "likes": 180,
            "retweets": 45,
            "replies": 12,
            "engagement_total": 237,
            "is_retweet": False,
            "is_reply": False
        }
        
        result = extract_tool_from_tweet(tweet)
        self.assertIsNotNone(result)
        self.assertEqual(result["url"], "https://dataviz.ai")


def run_tests():
    """Run all tests"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test cases
    suite.addTests(loader.loadTestsFromTestCase(TestToolDetection))
    suite.addTests(loader.loadTestsFromTestCase(TestToolNameExtraction))
    suite.addTests(loader.loadTestsFromTestCase(TestURLSelection))
    suite.addTests(loader.loadTestsFromTestCase(TestSlugGeneration))
    suite.addTests(loader.loadTestsFromTestCase(TestEndToEndExtraction))
    suite.addTests(loader.loadTestsFromTestCase(TestConvenienceFunction))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    import sys
    sys.exit(run_tests())
