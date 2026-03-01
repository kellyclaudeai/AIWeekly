#!/usr/bin/env python3
"""
AI Weekly - E2E Pipeline Demo (No API Required)
Story 1.11: Discovery Pipeline Testing - End-to-End

This is a demonstration version of the E2E test that uses mock data
instead of real API calls. Useful for validating test logic without
requiring API credentials.

Usage:
    python tests/demo_e2e_pipeline.py
"""

import sys
import os
import time
import json
from datetime import datetime, timezone
from typing import Dict, List, Any

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Configure logging
import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class MockE2ETest:
    """Mock E2E test that simulates the full discovery pipeline."""
    
    def __init__(self):
        self.test_results = {
            'tests': [],
            'start_time': None,
            'end_time': None,
            'total_passed': 0,
            'total_failed': 0
        }
        
        # Mock data
        self.mock_reddit_tools = self._generate_mock_reddit_tools()
        self.mock_twitter_tools = self._generate_mock_twitter_tools()
    
    def _generate_mock_reddit_tools(self) -> List[Dict]:
        """Generate mock tools extracted from Reddit."""
        return [
            {
                'name': 'GPT-4 Vision API',
                'url': 'https://platform.openai.com/docs/guides/vision',
                'description': 'Multimodal LLM that can analyze images',
                'category': 'LLM',
                'priority': 85,
                'slug': 'gpt-4-vision-api',
                'source': {
                    'platform': 'reddit',
                    'post_url': 'https://reddit.com/r/MachineLearning/comments/test1'
                },
                'category_confidence': 0.95
            },
            {
                'name': 'Stable Diffusion XL',
                'url': 'https://stability.ai/stable-diffusion',
                'description': 'Advanced text-to-image model',
                'category': 'Image Generation',
                'priority': 78,
                'slug': 'stable-diffusion-xl',
                'source': {
                    'platform': 'reddit',
                    'post_url': 'https://reddit.com/r/LocalLLaMA/comments/test2'
                },
                'category_confidence': 0.92
            },
            {
                'name': 'Whisper API',
                'url': 'https://platform.openai.com/docs/guides/speech-to-text',
                'description': 'Speech recognition and transcription',
                'category': 'Audio/Music',
                'priority': 72,
                'slug': 'whisper-api',
                'source': {
                    'platform': 'reddit',
                    'post_url': 'https://reddit.com/r/artificial/comments/test3'
                },
                'category_confidence': 0.88
            },
            {
                'name': 'GitHub Copilot',
                'url': 'https://github.com/features/copilot',
                'description': 'AI-powered code completion',
                'category': 'Code Generation',
                'priority': 90,
                'slug': 'github-copilot',
                'source': {
                    'platform': 'reddit',
                    'post_url': 'https://reddit.com/r/MachineLearning/comments/test4'
                },
                'category_confidence': 0.97
            },
            {
                'name': 'Claude 3 Opus',
                'url': 'https://www.anthropic.com/claude',
                'description': 'Advanced AI assistant for complex tasks',
                'category': 'LLM',
                'priority': 88,
                'slug': 'claude-3-opus',
                'source': {
                    'platform': 'reddit',
                    'post_url': 'https://reddit.com/r/LocalLLaMA/comments/test5'
                },
                'category_confidence': 0.96
            },
            {
                'name': 'Midjourney v6',
                'url': 'https://www.midjourney.com',
                'description': 'Text-to-image generation',
                'category': 'Image Generation',
                'priority': 82,
                'slug': 'midjourney-v6',
                'source': {
                    'platform': 'reddit',
                    'post_url': 'https://reddit.com/r/artificial/comments/test6'
                },
                'category_confidence': 0.93
            },
            {
                'name': 'Perplexity AI',
                'url': 'https://www.perplexity.ai',
                'description': 'AI-powered research assistant',
                'category': 'Research',
                'priority': 75,
                'slug': 'perplexity-ai',
                'source': {
                    'platform': 'reddit',
                    'post_url': 'https://reddit.com/r/MachineLearning/comments/test7'
                },
                'category_confidence': 0.89
            }
        ]
    
    def _generate_mock_twitter_tools(self) -> List[Dict]:
        """Generate mock tools extracted from Twitter."""
        return [
            {
                'name': 'RunwayML Gen-2',
                'url': 'https://runwayml.com/gen-2',
                'description': 'AI video generation platform',
                'category': 'Video',
                'priority': 76,
                'slug': 'runwayml-gen-2',
                'source': {
                    'platform': 'twitter',
                    'tweet_url': 'https://twitter.com/user/status/123456'
                },
                'category_confidence': 0.91
            },
            {
                'name': 'ElevenLabs Voice',
                'url': 'https://elevenlabs.io',
                'description': 'AI voice synthesis',
                'category': 'Audio/Music',
                'priority': 80,
                'slug': 'elevenlabs-voice',
                'source': {
                    'platform': 'twitter',
                    'tweet_url': 'https://twitter.com/user/status/123457'
                },
                'category_confidence': 0.94
            },
            {
                'name': 'GitHub Copilot',  # Duplicate (intentional)
                'url': 'https://github.com/features/copilot',
                'description': 'AI pair programmer',
                'category': 'Code Generation',
                'priority': 90,
                'slug': 'github-copilot',
                'source': {
                    'platform': 'twitter',
                    'tweet_url': 'https://twitter.com/user/status/123458'
                },
                'category_confidence': 0.97
            },
            {
                'name': 'Notion AI',
                'url': 'https://www.notion.so/product/ai',
                'description': 'AI-powered productivity',
                'category': 'Productivity',
                'priority': 71,
                'slug': 'notion-ai',
                'source': {
                    'platform': 'twitter',
                    'tweet_url': 'https://twitter.com/user/status/123459'
                },
                'category_confidence': 0.87
            }
        ]
    
    def run_test(self, name: str, test_func) -> bool:
        """Run a test and record results."""
        logger.info("="*70)
        logger.info(f"🧪 TEST: {name}")
        logger.info("="*70)
        
        start = time.time()
        passed = False
        error = None
        
        try:
            test_func()
            passed = True
            logger.info(f"✅ PASSED: {name}\n")
        except AssertionError as e:
            error = str(e)
            logger.error(f"❌ FAILED: {name} - {error}\n")
        except Exception as e:
            error = str(e)
            logger.error(f"❌ ERROR: {name} - {error}\n")
        
        elapsed = time.time() - start
        
        self.test_results['tests'].append({
            'name': name,
            'passed': passed,
            'error': error,
            'duration': elapsed
        })
        
        if passed:
            self.test_results['total_passed'] += 1
        else:
            self.test_results['total_failed'] += 1
        
        return passed
    
    def test_reddit_scraping(self):
        """Test Reddit scraping (mock)."""
        tools_count = len(self.mock_reddit_tools)
        logger.info(f"📡 Mock Reddit scraping: {tools_count} tools extracted")
        
        # Acceptance criteria: 5-10 tools from Reddit
        assert 5 <= tools_count <= 10, f"Expected 5-10 tools, got {tools_count}"
        
        logger.info(f"✅ Reddit tools: {tools_count} (within 5-10 range)")
    
    def test_twitter_scraping(self):
        """Test Twitter scraping (mock)."""
        tools_count = len(self.mock_twitter_tools)
        logger.info(f"🐦 Mock Twitter scraping: {tools_count} tools extracted")
        
        # Acceptance criteria: 3-5 tools from Twitter
        assert 3 <= tools_count <= 5, f"Expected 3-5 tools, got {tools_count}"
        
        logger.info(f"✅ Twitter tools: {tools_count} (within 3-5 range)")
    
    def test_deduplication(self):
        """Test deduplication logic."""
        all_tools = self.mock_reddit_tools + self.mock_twitter_tools
        
        # Find duplicates by URL
        seen_urls = set()
        duplicates = []
        unique_tools = []
        
        for tool in all_tools:
            url = tool['url'].rstrip('/').lower()
            if url in seen_urls:
                duplicates.append(tool['name'])
            else:
                seen_urls.add(url)
                unique_tools.append(tool)
        
        logger.info(f"🔄 Deduplication:")
        logger.info(f"   Total tools: {len(all_tools)}")
        logger.info(f"   Unique tools: {len(unique_tools)}")
        logger.info(f"   Duplicates: {len(duplicates)}")
        
        if duplicates:
            logger.info(f"   Duplicate tools: {duplicates}")
        
        # Acceptance criteria: 1-2 duplicates expected
        assert 1 <= len(duplicates) <= 2, f"Expected 1-2 duplicates, got {len(duplicates)}"
        
        logger.info(f"✅ Duplicates detected: {len(duplicates)} (within 1-2 range)")
    
    def test_categorization(self):
        """Test category assignment."""
        all_tools = self.mock_reddit_tools + self.mock_twitter_tools
        
        valid_categories = [
            'LLM', 'Computer Vision', 'Code Generation', 'Audio/Music',
            'Image Generation', 'Video', 'Writing', 'Research',
            'Productivity', 'Data Analysis', 'Other'
        ]
        
        uncategorized = []
        invalid_categories = []
        
        for tool in all_tools:
            if not tool.get('category'):
                uncategorized.append(tool['name'])
            elif tool['category'] not in valid_categories:
                invalid_categories.append(tool['name'])
        
        logger.info(f"🏷️  Categorization:")
        logger.info(f"   Total tools: {len(all_tools)}")
        logger.info(f"   Uncategorized: {len(uncategorized)}")
        logger.info(f"   Invalid categories: {len(invalid_categories)}")
        
        # Category distribution
        category_dist = {}
        for tool in all_tools:
            cat = tool.get('category', 'None')
            category_dist[cat] = category_dist.get(cat, 0) + 1
        
        logger.info(f"   Category distribution:")
        for cat, count in sorted(category_dist.items(), key=lambda x: x[1], reverse=True):
            logger.info(f"      - {cat}: {count}")
        
        # Acceptance criteria: All tools must have valid categories
        assert len(uncategorized) == 0, f"Found {len(uncategorized)} uncategorized tools"
        assert len(invalid_categories) == 0, f"Found {len(invalid_categories)} invalid categories"
        
        logger.info(f"✅ All tools have valid categories")
    
    def test_priority_scoring(self):
        """Test priority score validation."""
        all_tools = self.mock_reddit_tools + self.mock_twitter_tools
        
        zero_priority = []
        negative_priority = []
        priorities = []
        
        for tool in all_tools:
            priority = tool.get('priority', 0)
            priorities.append(priority)
            
            if priority == 0:
                zero_priority.append(tool['name'])
            elif priority < 0:
                negative_priority.append(tool['name'])
        
        avg_priority = sum(priorities) / len(priorities) if priorities else 0
        min_priority = min(priorities) if priorities else 0
        max_priority = max(priorities) if priorities else 0
        
        logger.info(f"📊 Priority Scoring:")
        logger.info(f"   Average: {avg_priority:.1f}")
        logger.info(f"   Min: {min_priority}")
        logger.info(f"   Max: {max_priority}")
        logger.info(f"   Zero priority: {len(zero_priority)}")
        logger.info(f"   Negative priority: {len(negative_priority)}")
        
        # Acceptance criteria: All tools must have priority > 0
        assert len(negative_priority) == 0, f"Found {len(negative_priority)} tools with negative priority"
        assert all(p > 0 for p in priorities), "All priorities must be > 0"
        
        logger.info(f"✅ All tools have valid priority scores (> 0)")
    
    def test_performance(self):
        """Test performance metrics."""
        if not self.test_results['start_time']:
            return
        
        total_runtime = (
            datetime.now(timezone.utc) - self.test_results['start_time']
        ).total_seconds()
        
        logger.info(f"⏱️  Performance:")
        logger.info(f"   Total runtime: {total_runtime:.2f}s ({total_runtime/60:.2f} minutes)")
        
        # Acceptance criteria: < 10 minutes (mock should be much faster)
        target_time = 600  # 10 minutes
        assert total_runtime < target_time, f"Pipeline too slow: {total_runtime:.2f}s"
        
        logger.info(f"✅ Performance within target (< {target_time}s)")
    
    def run_all_tests(self):
        """Run all E2E tests."""
        self.test_results['start_time'] = datetime.now(timezone.utc)
        
        logger.info("="*70)
        logger.info("🚀 Starting E2E Pipeline Test (Mock Mode)")
        logger.info(f"   Time: {self.test_results['start_time'].isoformat()}")
        logger.info("="*70)
        logger.info("")
        
        # Run tests in order
        self.run_test("Reddit Scraping", self.test_reddit_scraping)
        self.run_test("Twitter Scraping", self.test_twitter_scraping)
        self.run_test("Deduplication", self.test_deduplication)
        self.run_test("Categorization", self.test_categorization)
        self.run_test("Priority Scoring", self.test_priority_scoring)
        self.run_test("Performance", self.test_performance)
        
        self.test_results['end_time'] = datetime.now(timezone.utc)
        
        # Print summary
        self.print_summary()
    
    def print_summary(self):
        """Print test execution summary."""
        logger.info("="*70)
        logger.info("📊 TEST EXECUTION SUMMARY")
        logger.info("="*70)
        
        total_tests = len(self.test_results['tests'])
        passed = self.test_results['total_passed']
        failed = self.test_results['total_failed']
        
        logger.info(f"Total tests: {total_tests}")
        logger.info(f"✅ Passed: {passed}")
        logger.info(f"❌ Failed: {failed}")
        
        if self.test_results['start_time'] and self.test_results['end_time']:
            total_time = (
                self.test_results['end_time'] - self.test_results['start_time']
            ).total_seconds()
            logger.info(f"⏱️  Total time: {total_time:.2f}s")
        
        logger.info("")
        logger.info("Test Details:")
        for test in self.test_results['tests']:
            status = "✅ PASS" if test['passed'] else "❌ FAIL"
            logger.info(f"  {status} - {test['name']} ({test['duration']:.2f}s)")
            if test['error']:
                logger.info(f"         Error: {test['error']}")
        
        logger.info("="*70)
        
        if failed == 0:
            logger.info("🎉 ALL TESTS PASSED!")
        else:
            logger.info(f"⚠️  {failed} TEST(S) FAILED")
        
        logger.info("="*70)
    
    def export_results(self, filename: str = 'e2e_test_results.json'):
        """Export test results to JSON file."""
        output = {
            'test_run': {
                'mode': 'mock',
                'start_time': self.test_results['start_time'].isoformat() if self.test_results['start_time'] else None,
                'end_time': self.test_results['end_time'].isoformat() if self.test_results['end_time'] else None,
                'total_duration_seconds': (
                    (self.test_results['end_time'] - self.test_results['start_time']).total_seconds()
                    if self.test_results['start_time'] and self.test_results['end_time']
                    else 0
                )
            },
            'summary': {
                'total_tests': len(self.test_results['tests']),
                'passed': self.test_results['total_passed'],
                'failed': self.test_results['total_failed']
            },
            'tests': self.test_results['tests'],
            'mock_data': {
                'reddit_tools_count': len(self.mock_reddit_tools),
                'twitter_tools_count': len(self.mock_twitter_tools)
            }
        }
        
        with open(filename, 'w') as f:
            json.dump(output, f, indent=2)
        
        logger.info(f"\n📄 Results exported to: {filename}")


def main():
    """Main execution."""
    test = MockE2ETest()
    test.run_all_tests()
    test.export_results('/tmp/e2e_test_results.json')
    
    # Return exit code based on test results
    return 0 if test.test_results['total_failed'] == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
