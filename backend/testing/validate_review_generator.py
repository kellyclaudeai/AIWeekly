#!/usr/bin/env python3
"""
AI Weekly - Review Generator Validation (Story 2.6)
Validates the review generator by testing with 5 mock tools.

This script:
1. Loads 5 mock tool definitions
2. Generates reviews for each
3. Validates markdown structure
4. Checks word counts
5. Reports results

Usage:
    python validate_review_generator.py
    python validate_review_generator.py --save-reviews  # Save to files
"""

import argparse
import asyncio
import json
import logging
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List

from review_generator import ReviewGenerator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ReviewGeneratorValidator:
    """Validates review generator with mock tools"""
    
    def __init__(self):
        self.generator = ReviewGenerator()
        self.results = []
    
    def _create_mock_test_results(self, tool_id: str, tool_category: str) -> Dict:
        """Create realistic mock test results based on tool category"""
        
        # Different test scenarios based on category
        scenarios = {
            "code": {
                "duration_ms": 180000,  # 3 minutes
                "exit_code": 0,
                "observations": [
                    "IDE extension installed successfully",
                    "Authentication with GitHub completed",
                    "Code completion suggestions appeared within 2 seconds",
                    "Suggestions were contextually relevant",
                    "Refactoring tools worked as expected"
                ],
                "errors": [],
                "screenshots": ["setup.png", "completion.png", "refactor.png"]
            },
            "image": {
                "duration_ms": 240000,  # 4 minutes
                "exit_code": 0,
                "observations": [
                    "Registration process smooth",
                    "Image generation completed in 15-20 seconds",
                    "Multiple style presets available",
                    "Output quality high for standard resolution",
                    "Download feature worked correctly"
                ],
                "errors": ["Rate limit warning after 5 generations"],
                "screenshots": ["dashboard.png", "generation.png", "output.png"]
            },
            "data": {
                "duration_ms": 420000,  # 7 minutes
                "exit_code": 0,
                "observations": [
                    "Data upload took longer than expected (3 minutes for 2GB CSV)",
                    "Analysis dashboard loaded successfully",
                    "Automatic pattern detection found 12 insights",
                    "Visualization options comprehensive",
                    "Export functionality worked well"
                ],
                "errors": ["Initial upload timeout (retry succeeded)", "Some chart rendering delays"],
                "screenshots": ["upload.png", "analysis.png", "insights.png", "export.png"]
            },
            "audio": {
                "duration_ms": 210000,  # 3.5 minutes
                "exit_code": 0,
                "observations": [
                    "Account creation straightforward",
                    "Voice selection interface intuitive",
                    "Text-to-speech generation fast (5 seconds for 100 words)",
                    "Audio quality excellent",
                    "Download in multiple formats available"
                ],
                "errors": [],
                "screenshots": ["voices.png", "generation.png", "preview.png"]
            },
            "other": {
                "duration_ms": 90000,  # 1.5 minutes
                "exit_code": 1,
                "observations": [
                    "Landing page loaded but CSS partially broken",
                    "JavaScript console showing multiple errors",
                    "Login form appears broken",
                    "404 errors on feature pages"
                ],
                "errors": [
                    "TypeError: Cannot read property 'addEventListener' of null",
                    "Form submission returned 500 Internal Server Error",
                    "Multiple 404 errors on resource loading"
                ],
                "screenshots": ["broken-page.png", "console-errors.png"]
            }
        }
        
        return scenarios.get(tool_category, scenarios["other"])
    
    def _create_mock_rating(self, tool_id: str, tool_category: str) -> Dict:
        """Create realistic mock rating based on tool category"""
        
        ratings = {
            "code": {
                "rating": "green",
                "one_sentence_take": "CodeWhisperer AI delivers fast, accurate code completion with seamless IDE integration. Setup is straightforward and the free tier is generous enough for individual developers.",
                "confidence": 88,
                "reasoning": "Quick setup, no major errors, core functionality works excellently."
            },
            "image": {
                "rating": "green",
                "one_sentence_take": "ImageGen Pro produces high-quality images with an intuitive interface. The rate limits on the free tier are restrictive but the paid plan is reasonably priced for creators.",
                "confidence": 85,
                "reasoning": "Setup under 5 minutes, good functionality, minor rate limit issue noted."
            },
            "data": {
                "rating": "yellow",
                "one_sentence_take": "DataMiner Analytics offers powerful insights but requires significant setup time and has occasional performance hiccups with large datasets. Best for teams with dedicated data analysts.",
                "confidence": 78,
                "reasoning": "Setup took longer than 5 minutes, some technical friction, but core features work well."
            },
            "audio": {
                "rating": "green",
                "one_sentence_take": "VoiceClone Studio delivers natural-sounding audio with impressive language support. The interface is clean and generation is fast, though the free tier is quite limited.",
                "confidence": 90,
                "reasoning": "Fast setup, excellent audio quality, no errors, minor limitation on free tier."
            },
            "other": {
                "rating": "red",
                "one_sentence_take": "BrokenTool Demo is currently non-functional with multiple critical errors. The site fails to load properly and key features are inaccessible.",
                "confidence": 92,
                "reasoning": "Site fundamentally broken, multiple JavaScript errors, unusable in current state."
            }
        }
        
        return ratings.get(tool_category, ratings["other"])
    
    async def validate_single_tool(self, tool_metadata: Dict) -> Dict:
        """Validate review generation for a single tool"""
        
        tool_name = tool_metadata["name"]
        tool_id = tool_metadata["id"]
        tool_category = tool_metadata["category"]
        
        logger.info(f"\n{'='*60}")
        logger.info(f"Testing review generation for: {tool_name}")
        logger.info(f"{'='*60}")
        
        # Create mock test results and rating
        test_results = self._create_mock_test_results(tool_id, tool_category)
        rating_data = self._create_mock_rating(tool_id, tool_category)
        
        # Generate review
        start_time = datetime.utcnow()
        result = await self.generator.generate_review(
            tool_metadata,
            test_results,
            rating_data
        )
        end_time = datetime.utcnow()
        
        duration_seconds = (end_time - start_time).total_seconds()
        
        # Compile results
        validation_result = {
            "tool_name": tool_name,
            "tool_id": tool_id,
            "category": tool_category,
            "status": result["status"],
            "word_count": result.get("word_count", 0),
            "generation_time_seconds": round(duration_seconds, 2),
            "validation": result.get("validation", {}),
            "error": result.get("error")
        }
        
        # Log results
        if result["status"] == "success":
            validation = result["validation"]
            logger.info(f"✅ Review generated successfully")
            logger.info(f"   Word count: {result['word_count']}")
            logger.info(f"   Generation time: {duration_seconds:.2f}s")
            logger.info(f"   All sections present: {validation['all_sections_present']}")
            logger.info(f"   Word count valid: {validation['word_count_valid']}")
            
            if validation["missing_sections"]:
                logger.warning(f"   ⚠️  Missing sections: {', '.join(validation['missing_sections'])}")
        else:
            logger.error(f"❌ Review generation failed: {result.get('error')}")
        
        return validation_result, result.get("content_markdown")
    
    async def run_validation(self, save_reviews: bool = False) -> Dict:
        """Run validation on all mock tools"""
        
        logger.info("="*60)
        logger.info("AI Weekly - Review Generator Validation (Story 2.6)")
        logger.info("="*60)
        
        # Load mock tools
        mock_tools_path = Path(__file__).parent / "mock_tools_for_reviews.json"
        with open(mock_tools_path, 'r') as f:
            mock_tools = json.load(f)
        
        logger.info(f"\nLoaded {len(mock_tools)} mock tools for testing")
        
        # Validate each tool
        results = []
        review_contents = []
        
        for tool in mock_tools:
            try:
                validation_result, content = await self.validate_single_tool(tool)
                results.append(validation_result)
                review_contents.append({
                    "tool_name": tool["name"],
                    "content": content
                })
            except Exception as e:
                logger.error(f"Validation failed for {tool['name']}: {e}")
                results.append({
                    "tool_name": tool["name"],
                    "tool_id": tool["id"],
                    "category": tool["category"],
                    "status": "error",
                    "error": str(e)
                })
        
        # Save reviews if requested
        if save_reviews:
            output_dir = Path(__file__).parent / "generated_reviews"
            output_dir.mkdir(exist_ok=True)
            
            for review in review_contents:
                if review["content"]:
                    filename = f"{review['tool_name'].lower().replace(' ', '_')}_review.md"
                    output_path = output_dir / filename
                    with open(output_path, 'w') as f:
                        f.write(review["content"])
                    logger.info(f"   Saved review to: {output_path}")
        
        # Summary statistics
        summary = {
            "total_tools": len(mock_tools),
            "successful": sum(1 for r in results if r["status"] == "success"),
            "failed": sum(1 for r in results if r["status"] != "success"),
            "average_word_count": round(sum(r.get("word_count", 0) for r in results if r["status"] == "success") / max(1, sum(1 for r in results if r["status"] == "success"))),
            "average_generation_time": round(sum(r.get("generation_time_seconds", 0) for r in results if r["status"] == "success") / max(1, sum(1 for r in results if r["status"] == "success")), 2),
            "all_sections_present": sum(1 for r in results if r.get("validation", {}).get("all_sections_present", False)),
            "word_count_valid": sum(1 for r in results if r.get("validation", {}).get("word_count_valid", False)),
            "under_60_seconds": sum(1 for r in results if r.get("generation_time_seconds", 100) < 60)
        }
        
        # Print summary
        logger.info("\n" + "="*60)
        logger.info("VALIDATION SUMMARY")
        logger.info("="*60)
        logger.info(f"Total tools tested: {summary['total_tools']}")
        logger.info(f"Successful: {summary['successful']} ✅")
        logger.info(f"Failed: {summary['failed']} ❌")
        logger.info(f"Average word count: {summary['average_word_count']}")
        logger.info(f"Average generation time: {summary['average_generation_time']}s")
        logger.info(f"All sections present: {summary['all_sections_present']}/{summary['total_tools']}")
        logger.info(f"Word count valid (1200-1800): {summary['word_count_valid']}/{summary['total_tools']}")
        logger.info(f"Generated under 60 seconds: {summary['under_60_seconds']}/{summary['total_tools']}")
        
        # Detailed results
        logger.info("\n" + "="*60)
        logger.info("DETAILED RESULTS")
        logger.info("="*60)
        for result in results:
            status_icon = "✅" if result["status"] == "success" else "❌"
            logger.info(f"\n{status_icon} {result['tool_name']} ({result['category']})")
            logger.info(f"   Status: {result['status']}")
            if result["status"] == "success":
                logger.info(f"   Word count: {result['word_count']}")
                logger.info(f"   Generation time: {result['generation_time_seconds']}s")
                validation = result.get("validation", {})
                logger.info(f"   Sections complete: {'✅' if validation.get('all_sections_present') else '❌'}")
                logger.info(f"   Word count valid: {'✅' if validation.get('word_count_valid') else '❌'}")
                if validation.get("missing_sections"):
                    logger.info(f"   Missing: {', '.join(validation['missing_sections'])}")
            else:
                logger.info(f"   Error: {result.get('error')}")
        
        return {
            "summary": summary,
            "results": results
        }


async def main():
    """CLI entry point"""
    parser = argparse.ArgumentParser(
        description="AI Weekly Review Generator Validation (Story 2.6)"
    )
    parser.add_argument(
        "--save-reviews",
        action="store_true",
        help="Save generated reviews to markdown files"
    )
    parser.add_argument(
        "--output",
        help="Output file for validation results JSON"
    )
    
    args = parser.parse_args()
    
    # Run validation
    validator = ReviewGeneratorValidator()
    validation_results = await validator.run_validation(save_reviews=args.save_reviews)
    
    # Save results if requested
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(validation_results, f, indent=2)
        logger.info(f"\nValidation results saved to: {args.output}")
    
    # Exit code based on success rate
    summary = validation_results["summary"]
    success_rate = summary["successful"] / summary["total_tools"] if summary["total_tools"] > 0 else 0
    
    if success_rate >= 0.8:  # 80% success rate
        logger.info("\n✅ Validation PASSED (80%+ success rate)")
        sys.exit(0)
    else:
        logger.error(f"\n❌ Validation FAILED ({success_rate*100:.0f}% success rate, need 80%+)")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
