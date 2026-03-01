#!/usr/bin/env python3
"""
AI Weekly - Rating Agent Validation Script (Story 2.4)

Tests the rating agent with 10 mock test logs and validates accuracy.

Target: 9/10 correct ratings (90%+ accuracy)

Usage:
    python validate_rating_agent.py [--dry-run]
    
Options:
    --dry-run: Don't call OpenAI API, just validate mock data structure
"""

import argparse
import asyncio
import json
import logging
import sys
from datetime import datetime
from typing import Dict, List

from mock_test_logs import MOCK_TEST_LOGS, EXPECTED_DISTRIBUTION
from rating_agent import RatingAgent

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ValidationResult:
    """Tracks validation results across all test cases"""
    
    def __init__(self):
        self.total = 0
        self.correct = 0
        self.incorrect = 0
        self.errors = 0
        self.results = []
        self.distribution = {"green": 0, "yellow": 0, "red": 0}
    
    def add_result(self, test_log: Dict, rating_result: Dict, expected: str):
        """Add a test result"""
        actual = rating_result.get("rating", "error")
        is_correct = actual == expected
        
        self.total += 1
        if is_correct:
            self.correct += 1
        elif actual == "pending_review" or actual == "error":
            self.errors += 1
        else:
            self.incorrect += 1
        
        if actual in self.distribution:
            self.distribution[actual] += 1
        
        self.results.append({
            "tool_url": test_log["tool_url"],
            "slug": test_log["slug"],
            "expected": expected,
            "actual": actual,
            "correct": is_correct,
            "confidence": rating_result.get("confidence", 0),
            "one_sentence_take": rating_result.get("one_sentence_take", ""),
            "needs_review": rating_result.get("needs_review", False)
        })
    
    def get_accuracy(self) -> float:
        """Calculate accuracy percentage"""
        if self.total == 0:
            return 0.0
        return (self.correct / self.total) * 100
    
    def print_summary(self):
        """Print validation summary"""
        print("\n" + "="*80)
        print("RATING AGENT VALIDATION SUMMARY")
        print("="*80)
        print(f"\nTotal Tests: {self.total}")
        print(f"Correct: {self.correct} ✅")
        print(f"Incorrect: {self.incorrect} ❌")
        print(f"Errors: {self.errors} ⚠️")
        print(f"\nAccuracy: {self.get_accuracy():.1f}%")
        print(f"Target: 90%+ (9/10 correct)")
        
        if self.get_accuracy() >= 90:
            print("✅ VALIDATION PASSED - Target accuracy met!")
        else:
            print("❌ VALIDATION FAILED - Accuracy below target")
        
        print(f"\nRating Distribution:")
        print(f"  Green:  {self.distribution['green']} (expected: {EXPECTED_DISTRIBUTION['green']})")
        print(f"  Yellow: {self.distribution['yellow']} (expected: {EXPECTED_DISTRIBUTION['yellow']})")
        print(f"  Red:    {self.distribution['red']} (expected: {EXPECTED_DISTRIBUTION['red']})")
        
        print("\nDetailed Results:")
        print("-"*80)
        for i, result in enumerate(self.results, 1):
            status = "✅" if result["correct"] else "❌"
            print(f"{i}. {status} {result['slug']}")
            print(f"   Expected: {result['expected']} | Actual: {result['actual']} | Confidence: {result['confidence']}%")
            print(f"   Take: {result['one_sentence_take'][:100]}...")
            if result['needs_review']:
                print(f"   ⚠️  Flagged for manual review (low confidence)")
            print()
    
    def save_report(self, filepath: str):
        """Save validation report to JSON file"""
        report = {
            "timestamp": datetime.utcnow().isoformat(),
            "summary": {
                "total": self.total,
                "correct": self.correct,
                "incorrect": self.incorrect,
                "errors": self.errors,
                "accuracy": self.get_accuracy(),
                "target_accuracy": 90.0,
                "passed": self.get_accuracy() >= 90
            },
            "distribution": {
                "actual": self.distribution,
                "expected": EXPECTED_DISTRIBUTION
            },
            "results": self.results
        }
        
        with open(filepath, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"Validation report saved to: {filepath}")


async def validate_agent(agent: RatingAgent, test_logs: List[Dict]) -> ValidationResult:
    """
    Run validation tests on all mock test logs.
    
    Args:
        agent: Initialized RatingAgent
        test_logs: List of mock test logs
        
    Returns:
        ValidationResult with accuracy metrics
    """
    results = ValidationResult()
    
    for i, test_log in enumerate(test_logs, 1):
        expected = test_log.pop("expected_rating")  # Remove expected rating from log
        slug = test_log["slug"]
        
        logger.info(f"\n{'='*60}")
        logger.info(f"Test {i}/{len(test_logs)}: {slug}")
        logger.info(f"Expected rating: {expected}")
        logger.info(f"{'='*60}")
        
        try:
            # Analyze with rating agent
            rating_result = await agent.analyze_and_rate(
                test_log,
                tool_id=f"mock-tool-{i}",  # Mock UUID
                tool_url=test_log["tool_url"],
                category=test_log["category"]
            )
            
            logger.info(f"Result: {rating_result['rating']} (confidence: {rating_result['confidence']}%)")
            logger.info(f"Take: {rating_result['one_sentence_take'][:100]}...")
            
            # Add to results
            results.add_result(test_log, rating_result, expected)
            
            # Check correctness
            if rating_result["rating"] == expected:
                logger.info("✅ CORRECT")
            else:
                logger.warning(f"❌ INCORRECT - Expected {expected}, got {rating_result['rating']}")
            
            # Small delay to avoid rate limits
            await asyncio.sleep(1)
            
        except Exception as e:
            logger.error(f"❌ ERROR during test: {str(e)}")
            results.add_result(
                test_log,
                {"rating": "error", "confidence": 0, "one_sentence_take": str(e), "needs_review": True},
                expected
            )
    
    return results


async def dry_run_validation(test_logs: List[Dict]) -> bool:
    """
    Validate mock test log structure without calling OpenAI API.
    
    Args:
        test_logs: List of mock test logs
        
    Returns:
        True if all logs are valid
    """
    logger.info("Running dry-run validation (no API calls)")
    
    required_fields = [
        "tool_url", "category", "slug", "steps", "observations",
        "errors", "screenshots", "duration_ms", "exit_code", "tested_at"
    ]
    
    all_valid = True
    
    for i, test_log in enumerate(test_logs, 1):
        logger.info(f"\nValidating test log {i}/{len(test_logs)}: {test_log.get('slug', 'unknown')}")
        
        # Check required fields
        missing_fields = [field for field in required_fields if field not in test_log]
        if missing_fields:
            logger.error(f"❌ Missing fields: {missing_fields}")
            all_valid = False
        else:
            logger.info("✅ All required fields present")
        
        # Check expected_rating
        if "expected_rating" not in test_log:
            logger.error("❌ Missing expected_rating field")
            all_valid = False
        elif test_log["expected_rating"] not in ["green", "yellow", "red"]:
            logger.error(f"❌ Invalid expected_rating: {test_log['expected_rating']}")
            all_valid = False
        else:
            logger.info(f"✅ Expected rating: {test_log['expected_rating']}")
        
        # Check data types
        if not isinstance(test_log.get("steps", None), list):
            logger.error("❌ 'steps' must be a list")
            all_valid = False
        
        if not isinstance(test_log.get("observations", None), list):
            logger.error("❌ 'observations' must be a list")
            all_valid = False
        
        if not isinstance(test_log.get("errors", None), list):
            logger.error("❌ 'errors' must be a list")
            all_valid = False
    
    if all_valid:
        logger.info("\n✅ All mock test logs are valid!")
    else:
        logger.error("\n❌ Some mock test logs have validation errors")
    
    return all_valid


async def main():
    """Main validation entry point"""
    parser = argparse.ArgumentParser(
        description="Validate Rating Agent with mock test logs (Story 2.4)"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate mock data structure only (no API calls)"
    )
    parser.add_argument(
        "--output",
        default="validation_report.json",
        help="Output file for validation report (default: validation_report.json)"
    )
    
    args = parser.parse_args()
    
    # Dry run mode - just validate structure
    if args.dry_run:
        success = await dry_run_validation(MOCK_TEST_LOGS)
        sys.exit(0 if success else 1)
    
    # Full validation with OpenAI API
    logger.info("Starting Rating Agent validation with OpenAI API")
    logger.info(f"Total test cases: {len(MOCK_TEST_LOGS)}")
    logger.info(f"Expected distribution: {EXPECTED_DISTRIBUTION}")
    
    try:
        # Initialize agent
        agent = RatingAgent()
        logger.info(f"Agent initialized with model: {agent.MODEL}")
        
        # Run validation
        results = await validate_agent(agent, MOCK_TEST_LOGS.copy())
        
        # Print summary
        results.print_summary()
        
        # Save report
        results.save_report(args.output)
        
        # Exit with appropriate code
        if results.get_accuracy() >= 90:
            logger.info("\n✅ VALIDATION PASSED")
            sys.exit(0)
        else:
            logger.error("\n❌ VALIDATION FAILED")
            sys.exit(1)
    
    except Exception as e:
        logger.error(f"Validation failed with error: {e}", exc_info=True)
        sys.exit(2)


if __name__ == "__main__":
    asyncio.run(main())
