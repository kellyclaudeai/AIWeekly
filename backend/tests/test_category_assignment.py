"""
Unit Tests for Category Assignment Module
Story 1.8 - AI Weekly Tool Discovery

Tests cover all 6 categories plus edge cases.
"""

import unittest
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from tasks.category_assignment import CategoryAssigner, assign_category


class TestCategoryAssignment(unittest.TestCase):
    """Test suite for category auto-assignment functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.assigner = CategoryAssigner()
    
    # ===== CODE GENERATION TESTS =====
    
    def test_code_generation_github_copilot(self):
        """Test code_generation: GitHub Copilot"""
        result = self.assigner.assign_category(
            "GitHub Copilot",
            "AI-powered code completion and autocomplete for programming",
            "https://github.com/features/copilot"
        )
        self.assertEqual(result['category'], 'code_generation')
        self.assertGreaterEqual(result['confidence'], 0.5)
        self.assertTrue(any(kw in ['code', 'copilot', 'autocomplete'] for kw in result['matched_keywords']))
    
    def test_code_generation_replit(self):
        """Test code_generation: Replit AI"""
        result = self.assigner.assign_category(
            "Replit AI",
            "AI coding assistant for the Replit IDE",
            "https://replit.com/ai"
        )
        self.assertEqual(result['category'], 'code_generation')
        self.assertGreaterEqual(result['confidence'], 0.5)
    
    def test_code_generation_domain_hint(self):
        """Test code_generation: Domain hint from github.com"""
        result = self.assigner.assign_category(
            "CodeHelper",
            "A tool for developers to write better code",
            "https://github.com/user/codehelper"
        )
        self.assertEqual(result['category'], 'code_generation')
        self.assertTrue(result['domain_hint'])
    
    # ===== IMAGE/VIDEO TESTS =====
    
    def test_image_video_midjourney(self):
        """Test image_video: Midjourney"""
        result = self.assigner.assign_category(
            "Midjourney",
            "Generate stunning images and art from text prompts",
            "https://midjourney.com"
        )
        self.assertEqual(result['category'], 'image_video')
        self.assertGreaterEqual(result['confidence'], 0.5)
    
    def test_image_video_stable_diffusion(self):
        """Test image_video: Stable Diffusion with multi-word keyword"""
        result = self.assigner.assign_category(
            "Stable Diffusion WebUI",
            "Generate images using stable diffusion models",
            "https://github.com/AUTOMATIC1111/stable-diffusion-webui"
        )
        self.assertEqual(result['category'], 'image_video')
        self.assertIn('stable diffusion', result['matched_keywords'])
    
    def test_image_video_dalle(self):
        """Test image_video: DALL-E"""
        result = self.assigner.assign_category(
            "DALL-E 3",
            "Create realistic images and art with dalle",
            "https://openai.com/dall-e-3"
        )
        self.assertEqual(result['category'], 'image_video')
    
    # ===== DATA ANALYSIS TESTS =====
    
    def test_data_analysis_csv_tool(self):
        """Test data_analysis: CSV analytics tool"""
        result = self.assigner.assign_category(
            "DataWizard",
            "Analyze CSV files and Excel spreadsheets with AI-powered insights",
            "https://datawizard.io"
        )
        self.assertEqual(result['category'], 'data_analysis')
        self.assertGreaterEqual(result['confidence'], 0.5)
    
    def test_data_analysis_dashboard(self):
        """Test data_analysis: Dashboard builder"""
        result = self.assigner.assign_category(
            "DashAI",
            "Create analytics dashboards and data visualizations",
            "https://dashai.com"
        )
        self.assertEqual(result['category'], 'data_analysis')
    
    # ===== RESEARCH TESTS =====
    
    def test_research_arxiv(self):
        """Test research: ArXiv helper"""
        result = self.assigner.assign_category(
            "ArXiv Assistant",
            "Search and summarize academic papers and research from arxiv",
            "https://arxiv.org/assistant"
        )
        self.assertEqual(result['category'], 'research')
        self.assertGreaterEqual(result['confidence'], 0.5)
    
    def test_research_scholar(self):
        """Test research: Scholar tool"""
        result = self.assigner.assign_category(
            "ScholarAI",
            "Find academic literature and scientific publications with AI",
            "https://scholarai.io"
        )
        self.assertEqual(result['category'], 'research')
    
    # ===== PRODUCTIVITY TESTS =====
    
    def test_productivity_workflow(self):
        """Test productivity: Workflow automation"""
        result = self.assigner.assign_category(
            "FlowMaster",
            "Automate your workflow and boost productivity with task management",
            "https://flowmaster.io"
        )
        self.assertEqual(result['category'], 'productivity')
        self.assertGreaterEqual(result['confidence'], 0.5)
    
    def test_productivity_notion_domain(self):
        """Test productivity: Notion domain hint"""
        result = self.assigner.assign_category(
            "NotionAI",
            "AI-powered notes and task management for productivity",
            "https://notion.so/product/ai"
        )
        self.assertEqual(result['category'], 'productivity')
        self.assertTrue(result['domain_hint'])
    
    # ===== CHATBOTS TESTS =====
    
    def test_chatbots_gpt(self):
        """Test chatbots: GPT-based assistant"""
        result = self.assigner.assign_category(
            "ChatGPT",
            "Conversational AI assistant powered by GPT-4",
            "https://openai.com/chatgpt"
        )
        self.assertEqual(result['category'], 'chatbots')
        self.assertGreaterEqual(result['confidence'], 0.5)
    
    def test_chatbots_claude(self):
        """Test chatbots: Claude assistant"""
        result = self.assigner.assign_category(
            "Claude",
            "AI assistant for conversations and chat",
            "https://anthropic.com/claude"
        )
        self.assertEqual(result['category'], 'chatbots')
    
    # ===== EDGE CASES =====
    
    def test_edge_case_no_description(self):
        """Test edge case: Missing description"""
        result = self.assigner.assign_category(
            "GitHub Copilot",
            None,
            "https://github.com/features/copilot"
        )
        # Should still work with domain hint and name
        self.assertEqual(result['category'], 'code_generation')
    
    def test_edge_case_empty_strings(self):
        """Test edge case: Empty name and description"""
        result = self.assigner.assign_category(
            "",
            "",
            "https://example.com"
        )
        # Should assign "other" due to no matches
        self.assertEqual(result['category'], 'other')
        self.assertEqual(result['confidence'], 0.0)
    
    def test_edge_case_multiple_categories(self):
        """Test edge case: Tool matches multiple categories"""
        result = self.assigner.assign_category(
            "CodeViz",
            "Generate code visualizations and images of your programming workflow",
            "https://codeviz.io"
        )
        # Should pick one category deterministically
        self.assertIn(result['category'], ['code_generation', 'image_video'])
        self.assertGreaterEqual(result['confidence'], 0.5)
    
    def test_edge_case_low_confidence(self):
        """Test edge case: Low confidence should assign 'other'"""
        result = self.assigner.assign_category(
            "RandomTool",
            "Some generic description without specific keywords",
            "https://randomtool.com"
        )
        # Should assign "other" due to low confidence
        self.assertEqual(result['category'], 'other')
        self.assertLess(result['confidence'], 0.5)
    
    def test_edge_case_domain_only_match(self):
        """Test edge case: Domain hint only, no keyword matches"""
        result = self.assigner.assign_category(
            "NewTool",
            "A new tool on GitHub",
            "https://github.com/user/newtool"
        )
        # Should use domain hint
        self.assertEqual(result['category'], 'code_generation')
        self.assertTrue(result['domain_hint'])
    
    def test_edge_case_case_insensitive(self):
        """Test edge case: Case-insensitive matching"""
        result = self.assigner.assign_category(
            "COPILOT ASSISTANT",
            "AI CODE GENERATION TOOL FOR PROGRAMMING",
            "https://example.com"
        )
        self.assertEqual(result['category'], 'code_generation')
    
    # ===== CONVENIENCE FUNCTION TEST =====
    
    def test_convenience_function(self):
        """Test standalone assign_category() function"""
        result = assign_category(
            "GitHub Copilot",
            "AI code completion",
            "https://github.com"
        )
        self.assertEqual(result['category'], 'code_generation')
        self.assertIn('category', result)
        self.assertIn('confidence', result)
        self.assertIn('matched_keywords', result)
        self.assertIn('domain_hint', result)


class TestCategoryConfidenceScoring(unittest.TestCase):
    """Test suite for confidence scoring logic."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.assigner = CategoryAssigner()
    
    def test_high_confidence_many_keywords(self):
        """Test high confidence with many keyword matches"""
        result = self.assigner.assign_category(
            "Ultimate Code Assistant",
            "AI-powered code generation, autocomplete, and programming copilot for developers using IDE",
            "https://github.com/ultimate"
        )
        self.assertGreaterEqual(result['confidence'], 0.7)
    
    def test_medium_confidence_few_keywords(self):
        """Test medium confidence with fewer keyword matches"""
        result = self.assigner.assign_category(
            "CodeHelper",
            "Tool for programming",
            "https://example.com"
        )
        self.assertGreaterEqual(result['confidence'], 0.5)
        self.assertLess(result['confidence'], 0.9)
    
    def test_confidence_boost_from_domain(self):
        """Test confidence boost when domain matches category"""
        result_with_domain = self.assigner.assign_category(
            "CodeTool",
            "Programming assistant",
            "https://github.com/codetool"
        )
        result_without_domain = self.assigner.assign_category(
            "CodeTool",
            "Programming assistant",
            "https://example.com/codetool"
        )
        # Domain hint should boost confidence
        self.assertGreater(result_with_domain['confidence'], result_without_domain['confidence'])


def run_tests():
    """Run all tests and print results."""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test cases
    suite.addTests(loader.loadTestsFromTestCase(TestCategoryAssignment))
    suite.addTests(loader.loadTestsFromTestCase(TestCategoryConfidenceScoring))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "="*70)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print("="*70)
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
