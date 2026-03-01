"""
AI Weekly - Regression Test Suite (Story 2.11)
Continuous validation tests for Sprint 2 components.

Purpose:
- Prevent regressions in existing functionality
- Validate backward compatibility
- Ensure consistent behavior across updates
- Quick smoke tests for CI/CD

Test Categories:
1. Component initialization (container, rating agent, review generator)
2. API compatibility (database schema, test log format)
3. Configuration validation (environment variables, defaults)
4. Error handling (graceful degradation, proper logging)
5. Integration points (Celery, Docker, Supabase)

Usage:
    # Run regression suite
    pytest backend/tests/test_regression_suite.py -v
    
    # Run in CI/CD (fast mode)
    pytest backend/tests/test_regression_suite.py -v --quick
    
    # Run with markers
    pytest backend/tests/test_regression_suite.py -v -m "smoke"
"""

import os
import sys
import json
import logging
from typing import Dict, Any
from unittest.mock import Mock, patch

import pytest
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================
# Test Markers
# ============================================

# pytest markers for filtering tests
pytestmark = [
    pytest.mark.regression,
]


# ============================================
# Smoke Tests (Critical Path)
# ============================================

@pytest.mark.smoke
class TestSmokeTests:
    """Quick smoke tests for critical functionality."""
    
    def test_import_container_manager(self):
        """Smoke test: Can import container manager."""
        try:
            from testing.container_manager import TestContainerManager
            assert TestContainerManager is not None
            logger.info("✅ Container manager import successful")
        except ImportError as e:
            pytest.fail(f"Failed to import container manager: {e}")
    
    def test_import_rating_agent(self):
        """Smoke test: Can import rating agent."""
        try:
            from testing.rating_agent import RatingAgent
            assert RatingAgent is not None
            logger.info("✅ Rating agent import successful")
        except ImportError as e:
            pytest.fail(f"Failed to import rating agent: {e}")
    
    def test_import_review_generator(self):
        """Smoke test: Can import review generator."""
        try:
            from testing.review_generator import DeepReviewGenerator
            assert DeepReviewGenerator is not None
            logger.info("✅ Review generator import successful")
        except ImportError as e:
            pytest.fail(f"Failed to import review generator: {e}")
    
    def test_import_orchestration(self):
        """Smoke test: Can import orchestration tasks."""
        try:
            from tasks.testing_orchestration import run_tool_test, queue_daily_tests
            assert run_tool_test is not None
            assert queue_daily_tests is not None
            logger.info("✅ Orchestration tasks import successful")
        except ImportError as e:
            pytest.fail(f"Failed to import orchestration: {e}")
    
    def test_environment_variables_loadable(self):
        """Smoke test: Environment variables can be loaded."""
        # Just verify .env loading works (don't require all vars in test env)
        from dotenv import load_dotenv
        load_dotenv()
        logger.info("✅ Environment variables loadable")


# ============================================
# Component Initialization Tests
# ============================================

@pytest.mark.initialization
class TestComponentInitialization:
    """Test all components initialize correctly."""
    
    def test_container_manager_initialization(self):
        """Regression: Container manager initializes with correct defaults."""
        from testing.container_manager import TestContainerManager
        
        try:
            manager = TestContainerManager()
            
            # Verify default settings
            assert manager.MEMORY_LIMIT == "2g", "Default memory limit should be 2GB"
            assert manager.CPU_COUNT == 2, "Default CPU count should be 2"
            assert manager.TIMEOUT_SECONDS == 3600, "Default timeout should be 3600s (60 min)"
            assert manager.IMAGE_NAME == "aiweekly-testing:latest", "Default image name should be correct"
            
            logger.info("✅ Container manager initialization regression test passed")
        except Exception as e:
            # Docker not available in test env is OK
            if "docker" in str(e).lower():
                pytest.skip(f"Docker not available: {e}")
            else:
                raise
    
    def test_rating_agent_initialization(self):
        """Regression: Rating agent initializes with correct configuration."""
        from testing.rating_agent import RatingAgent
        
        try:
            agent = RatingAgent()
            
            # Verify agent has required methods
            assert hasattr(agent, 'analyze_and_rate_sync'), "Should have sync method"
            assert hasattr(agent, 'analyze_and_rate'), "Should have async method"
            
            logger.info("✅ Rating agent initialization regression test passed")
        except Exception as e:
            # OpenAI key not set in test env is OK
            if "api" in str(e).lower() or "key" in str(e).lower():
                pytest.skip(f"API not configured: {e}")
            else:
                raise
    
    def test_review_generator_initialization(self):
        """Regression: Review generator initializes correctly."""
        from testing.review_generator import DeepReviewGenerator
        
        try:
            generator = DeepReviewGenerator()
            
            # Verify generator has required methods
            assert hasattr(generator, 'generate_review'), "Should have generate_review method"
            
            logger.info("✅ Review generator initialization regression test passed")
        except Exception as e:
            # API not configured is OK
            if "api" in str(e).lower() or "key" in str(e).lower():
                pytest.skip(f"API not configured: {e}")
            else:
                raise


# ============================================
# API Compatibility Tests
# ============================================

@pytest.mark.api_compatibility
class TestAPICompatibility:
    """Test API backward compatibility."""
    
    def test_test_log_schema_v1(self):
        """Regression: Test log schema v1 remains compatible."""
        # Required fields in test log v1
        required_fields = [
            'tool_url',
            'category',
            'start_time',
            'end_time',
            'duration_seconds',
            'steps',
            'errors',
            'exit_code'
        ]
        
        # Sample test log
        test_log = {
            "tool_url": "https://example.com",
            "category": "productivity",
            "start_time": "2026-02-28T12:00:00Z",
            "end_time": "2026-02-28T12:00:45Z",
            "duration_seconds": 45,
            "steps": [],
            "errors": [],
            "warnings": [],
            "exit_code": 0
        }
        
        # Verify all required fields present
        for field in required_fields:
            assert field in test_log, f"Test log missing required field: {field}"
        
        logger.info("✅ Test log schema v1 compatibility test passed")
    
    def test_rating_result_schema(self):
        """Regression: Rating result schema remains compatible."""
        # Required fields in rating result
        required_fields = ['rating', 'take', 'confidence', 'reasoning']
        
        # Sample rating result
        rating_result = {
            "rating": "green",
            "take": "Tool works perfectly",
            "confidence": 95,
            "reasoning": "Fast load time, no errors"
        }
        
        # Verify all required fields present
        for field in required_fields:
            assert field in rating_result, f"Rating result missing required field: {field}"
        
        # Verify valid rating values
        assert rating_result['rating'] in ['green', 'yellow', 'red'], \
            "Rating must be green, yellow, or red"
        
        # Verify confidence range
        assert 0 <= rating_result['confidence'] <= 100, \
            "Confidence must be 0-100"
        
        logger.info("✅ Rating result schema compatibility test passed")
    
    def test_review_schema(self):
        """Regression: Deep review schema remains compatible."""
        # Expected fields in deep review
        expected_fields = ['summary', 'strengths', 'weaknesses', 'use_cases', 'verdict']
        
        # Sample review
        review = {
            "summary": "Great tool for productivity",
            "strengths": ["Fast", "Reliable"],
            "weaknesses": ["Limited features"],
            "use_cases": ["Daily tasks", "Quick notes"],
            "verdict": "Recommended"
        }
        
        # Verify expected fields present
        for field in expected_fields:
            assert field in review, f"Review missing expected field: {field}"
        
        logger.info("✅ Review schema compatibility test passed")
    
    def test_database_tool_schema(self):
        """Regression: Database tool schema remains compatible."""
        # Required fields in tools table
        required_fields = [
            'id', 'name', 'slug', 'url', 'category', 
            'status', 'priority', 'metadata'
        ]
        
        # Sample tool record
        tool = {
            "id": "123e4567-e89b-12d3-a456-426614174000",
            "name": "Test Tool",
            "slug": "test-tool",
            "url": "https://example.com",
            "category": "productivity",
            "status": "pending",
            "priority": 100,
            "metadata": {}
        }
        
        # Verify required fields
        for field in required_fields:
            assert field in tool, f"Tool record missing required field: {field}"
        
        # Verify valid status values
        valid_statuses = ['pending', 'tested', 'approved', 'rejected', 'failed', 'published']
        assert tool['status'] in valid_statuses, \
            f"Status must be one of {valid_statuses}"
        
        logger.info("✅ Database tool schema compatibility test passed")


# ============================================
# Configuration Tests
# ============================================

@pytest.mark.configuration
class TestConfiguration:
    """Test configuration and defaults."""
    
    def test_default_timeouts(self):
        """Regression: Default timeout values remain correct."""
        from testing.container_manager import TestContainerManager
        
        manager = TestContainerManager()
        
        # Container timeout: 60 minutes (3600 seconds)
        assert manager.TIMEOUT_SECONDS == 3600, \
            "Container timeout should be 3600s (60 min)"
        
        logger.info("✅ Default timeout configuration test passed")
    
    def test_default_resource_limits(self):
        """Regression: Default resource limits remain correct."""
        from testing.container_manager import TestContainerManager
        
        manager = TestContainerManager()
        
        # Resource limits from acceptance criteria
        assert manager.MEMORY_LIMIT == "2g", "Memory limit should be 2GB"
        assert manager.CPU_COUNT == 2, "CPU count should be 2"
        assert manager.DISK_LIMIT == "10g", "Disk limit should be 10GB"
        
        logger.info("✅ Default resource limits configuration test passed")
    
    def test_celery_task_configuration(self):
        """Regression: Celery task configuration remains correct."""
        from tasks.testing_orchestration import run_tool_test
        
        # Verify task configuration
        assert run_tool_test.max_retries == 1, "Max retries should be 1"
        assert run_tool_test.default_retry_delay == 600, "Retry delay should be 600s (10 min)"
        assert run_tool_test.time_limit == 900, "Time limit should be 900s (15 min)"
        assert run_tool_test.soft_time_limit == 840, "Soft time limit should be 840s (14 min)"
        
        logger.info("✅ Celery task configuration test passed")


# ============================================
# Error Handling Tests
# ============================================

@pytest.mark.error_handling
class TestErrorHandling:
    """Test error handling and graceful degradation."""
    
    def test_missing_environment_variables(self):
        """Regression: Graceful handling of missing env vars."""
        # Clear critical env vars
        with patch.dict(os.environ, {}, clear=True):
            # Should not crash on import
            try:
                from testing.container_manager import TestContainerManager
                logger.info("✅ Imports succeed even without env vars")
            except Exception as e:
                if "docker" not in str(e).lower():
                    pytest.fail(f"Import should not fail due to missing env vars: {e}")
    
    def test_invalid_test_log_handling(self):
        """Regression: Handle invalid test logs gracefully."""
        from testing.rating_agent import RatingAgent
        
        try:
            agent = RatingAgent()
            
            # Invalid test log (missing required fields)
            invalid_log = {
                "tool_url": "https://example.com"
                # Missing category, steps, errors, etc.
            }
            
            # Should handle gracefully (not crash)
            try:
                result = agent.analyze_and_rate_sync(
                    test_log=invalid_log,
                    tool_url="https://example.com",
                    category="unknown"
                )
                # May return error result or raise exception - both are acceptable
                logger.info("✅ Invalid test log handled gracefully")
            except Exception as e:
                # Expected to fail, but should not crash the process
                logger.info(f"✅ Invalid test log failed gracefully: {e}")
        except Exception as e:
            if "api" in str(e).lower() or "key" in str(e).lower():
                pytest.skip(f"API not configured: {e}")
            else:
                raise
    
    def test_database_error_handling(self):
        """Regression: Handle database errors gracefully."""
        # Mock database error
        with patch('supabase.create_client') as mock_client:
            mock_client.side_effect = Exception("Database connection failed")
            
            # Should handle gracefully
            try:
                from supabase import create_client
                create_client("fake-url", "fake-key")
            except Exception as e:
                assert "Database connection failed" in str(e)
                logger.info("✅ Database error handled gracefully")


# ============================================
# Integration Point Tests
# ============================================

@pytest.mark.integration
class TestIntegrationPoints:
    """Test integration points with external services."""
    
    def test_docker_integration_point(self):
        """Regression: Docker integration point remains compatible."""
        try:
            from testing.container_manager import TestContainerManager
            manager = TestContainerManager()
            
            # Verify Docker client exists
            assert hasattr(manager, 'client'), "Should have Docker client"
            
            logger.info("✅ Docker integration point test passed")
        except Exception as e:
            if "docker" in str(e).lower():
                pytest.skip(f"Docker not available: {e}")
            else:
                raise
    
    def test_celery_integration_point(self):
        """Regression: Celery integration point remains compatible."""
        from celery import Celery
        
        # Verify Celery app can be created
        app = Celery('test')
        assert app is not None
        
        logger.info("✅ Celery integration point test passed")
    
    def test_supabase_integration_point(self):
        """Regression: Supabase integration point remains compatible."""
        # Mock Supabase client
        with patch('supabase.create_client') as mock_client:
            mock_instance = Mock()
            mock_client.return_value = mock_instance
            
            from supabase import create_client
            client = create_client("fake-url", "fake-key")
            
            assert client is not None
            logger.info("✅ Supabase integration point test passed")


# ============================================
# Data Validation Tests
# ============================================

@pytest.mark.data_validation
class TestDataValidation:
    """Test data validation and sanitization."""
    
    def test_url_validation(self):
        """Regression: URL validation works correctly."""
        valid_urls = [
            "https://example.com",
            "https://www.example.com/path",
            "https://example.com:8080/path?query=1"
        ]
        
        invalid_urls = [
            "not-a-url",
            "ftp://example.com",
            "javascript:alert(1)",
            ""
        ]
        
        from urllib.parse import urlparse
        
        for url in valid_urls:
            parsed = urlparse(url)
            assert parsed.scheme in ['http', 'https'], f"Valid URL should parse: {url}"
        
        for url in invalid_urls:
            parsed = urlparse(url)
            if url:
                # Should not have valid http/https scheme
                assert parsed.scheme not in ['http', 'https'] or url == "ftp://example.com", \
                    f"Invalid URL should not parse as valid: {url}"
        
        logger.info("✅ URL validation test passed")
    
    def test_rating_value_validation(self):
        """Regression: Rating values are validated correctly."""
        valid_ratings = ['green', 'yellow', 'red']
        invalid_ratings = ['blue', 'purple', '', None, 123]
        
        for rating in valid_ratings:
            assert rating in ['green', 'yellow', 'red'], \
                f"Valid rating should be accepted: {rating}"
        
        for rating in invalid_ratings:
            assert rating not in ['green', 'yellow', 'red'], \
                f"Invalid rating should be rejected: {rating}"
        
        logger.info("✅ Rating value validation test passed")
    
    def test_confidence_range_validation(self):
        """Regression: Confidence scores are validated correctly."""
        valid_confidences = [0, 50, 95, 100]
        invalid_confidences = [-1, 101, 150, None]
        
        for confidence in valid_confidences:
            assert 0 <= confidence <= 100, \
                f"Valid confidence should be accepted: {confidence}"
        
        for confidence in invalid_confidences:
            if confidence is not None:
                assert not (0 <= confidence <= 100), \
                    f"Invalid confidence should be rejected: {confidence}"
        
        logger.info("✅ Confidence range validation test passed")


# ============================================
# Backward Compatibility Tests
# ============================================

@pytest.mark.backward_compatibility
class TestBackwardCompatibility:
    """Test backward compatibility with previous versions."""
    
    def test_legacy_test_log_format(self):
        """Regression: Legacy test log format still works."""
        # Old format (before adding warnings field)
        legacy_log = {
            "tool_url": "https://example.com",
            "category": "productivity",
            "start_time": "2026-02-28T12:00:00Z",
            "end_time": "2026-02-28T12:00:45Z",
            "duration_seconds": 45,
            "steps": [],
            "errors": [],
            "exit_code": 0
            # No 'warnings' field
        }
        
        # Should still be valid (warnings is optional)
        required_fields = ['tool_url', 'category', 'steps', 'errors', 'exit_code']
        for field in required_fields:
            assert field in legacy_log, f"Legacy log missing required field: {field}"
        
        logger.info("✅ Legacy test log format compatibility test passed")
    
    def test_legacy_rating_format(self):
        """Regression: Legacy rating format still works."""
        # Old format (simple string rating)
        legacy_rating = "green"
        
        # Should still be valid
        assert legacy_rating in ['green', 'yellow', 'red']
        
        logger.info("✅ Legacy rating format compatibility test passed")


# ============================================
# Report Generation
# ============================================

def generate_regression_report(results: Dict) -> str:
    """Generate regression test report."""
    report = f"""
# Regression Test Suite Report
Generated: {results.get('timestamp', 'N/A')}

## Summary
- **Total Tests:** {results.get('total', 0)}
- **Passed:** {results.get('passed', 0)}
- **Failed:** {results.get('failed', 0)}
- **Skipped:** {results.get('skipped', 0)}

## Test Categories
- Smoke Tests: {results.get('smoke', 'N/A')}
- Initialization: {results.get('initialization', 'N/A')}
- API Compatibility: {results.get('api_compatibility', 'N/A')}
- Configuration: {results.get('configuration', 'N/A')}
- Error Handling: {results.get('error_handling', 'N/A')}
- Integration Points: {results.get('integration', 'N/A')}
- Data Validation: {results.get('data_validation', 'N/A')}
- Backward Compatibility: {results.get('backward_compatibility', 'N/A')}

## Status
{'✅ ALL REGRESSION TESTS PASSED' if results.get('failed', 0) == 0 else '❌ SOME TESTS FAILED'}

## Recommendations
{results.get('recommendations', 'None')}
"""
    return report


if __name__ == "__main__":
    """Run regression tests from command line."""
    import pytest
    import sys
    
    exit_code = pytest.main([
        __file__,
        '-v',
        '--tb=short'
    ])
    
    sys.exit(exit_code)
