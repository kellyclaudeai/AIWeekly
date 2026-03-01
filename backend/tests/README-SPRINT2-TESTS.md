# Sprint 2 E2E Testing Suite

**Created:** Story 2.11 — End-to-End Testing  
**Developer:** Amelia (BMAD Developer)  
**Date:** February 28, 2026

---

## Overview

This directory contains comprehensive end-to-end tests for Sprint 2 (Epic 2 - Automated Testing). The test suite validates the entire testing pipeline from Docker container spawn to deep review generation.

---

## Test Files

### 1. `test_e2e_sprint2.py` (Main E2E Suite)

**Tests:** 35+  
**Coverage:** Docker containers, Playwright, rating agent, deep reviews, admin workflows, Celery orchestration

**Test Classes:**
- `TestDockerContainerLifecycle` - Container spawn, cleanup, timeouts
- `TestPlaywrightExecution` - Traffic-light tests, rating agent
- `TestLogStorage` - Database operations
- `TestDeepReviewGeneration` - Review generation
- `TestAdminWorkflows` - Approve/reject/edit workflows
- `TestCeleryOrchestration` - Task queueing and completion
- `TestPerformanceValidation` - Performance targets
- `TestRegressionSuite` - Backward compatibility

**Run:**
```bash
pytest tests/test_e2e_sprint2.py -v -s
```

### 2. `test_performance_validation.py` (Performance Tests)

**Tests:** 15+  
**Coverage:** Performance benchmarks for all pipeline components

**Performance Targets:**
- Container spawn: <30s
- Traffic-light test: <10 min/tool
- Deep review: <40 min/tool
- Rating agent: <2 min/tool
- Parallel capacity: 3 tools simultaneously

**Features:**
- `PerformanceMetrics` class for tracking
- Automatic report generation
- Statistics (mean, median, p95, p99)

**Run:**
```bash
pytest tests/test_performance_validation.py -v -s --performance-report
```

### 3. `test_regression_suite.py` (Regression Tests)

**Tests:** 25+  
**Coverage:** Continuous validation, smoke tests, API compatibility

**Test Categories:**
- Smoke tests (critical imports)
- Component initialization
- API compatibility
- Configuration validation
- Error handling
- Integration points
- Data validation
- Backward compatibility

**Run:**
```bash
# Quick smoke test (no dependencies, <10s)
pytest tests/test_regression_suite.py::TestSmokeTests -v

# Full regression suite (<2 min)
pytest tests/test_regression_suite.py -v
```

---

## Quick Start

### Prerequisites

```bash
# Install dependencies
pip install pytest pytest-cov pytest-asyncio

# Set environment variables
export SUPABASE_URL=https://your-project.supabase.co
export SUPABASE_SERVICE_KEY=your-service-key
export OPENAI_API_KEY=sk-your-key
export REDIS_URL=redis://your-redis-url

# Build Docker image (for container tests)
python3 -c "from testing.container_manager import TestContainerManager; \
            TestContainerManager().build_image()"
```

### Running Tests

**Option 1: Quick Smoke Test (No External Dependencies)**
```bash
pytest tests/test_regression_suite.py::TestSmokeTests -v
# Takes: <10s
# Tests: 5
# Purpose: Verify basic setup
```

**Option 2: Regression Suite (Fast)**
```bash
pytest tests/test_regression_suite.py -v
# Takes: <2 min
# Tests: 25+
# Purpose: Continuous validation
```

**Option 3: Performance Tests**
```bash
pytest tests/test_performance_validation.py -v -s --performance-report
# Takes: 2-5 min
# Tests: 15+
# Output: PERFORMANCE_VALIDATION_REPORT.md
```

**Option 4: Full E2E Suite**
```bash
pytest tests/test_e2e_sprint2.py -v -s
# Takes: 5-15 min
# Tests: 35+
# Purpose: Complete pipeline validation
```

**Option 5: All Tests with Coverage**
```bash
pytest tests/test_e2e_sprint2.py \
       tests/test_performance_validation.py \
       tests/test_regression_suite.py \
       -v -s \
       --cov=backend/testing \
       --cov=backend/tasks/testing_orchestration \
       --cov-report=html \
       --cov-report=term

# Takes: 10-20 min
# Tests: 75+
# Coverage: ~85%
# Output: htmlcov/index.html
```

---

## Test Structure

### Fixtures

**Module-scoped (shared across test class):**
- `supabase_client` - Supabase database client
- `container_manager` - Docker container manager
- `rating_agent` - AI rating agent
- `review_generator` - Deep review generator

**Function-scoped (fresh per test):**
- `test_tools` - Test tools in database (creates & cleans up)
- `mock_test_logs` - Mock test logs for 5 scenarios

### Mock Data

**Mock Test Logs (5 scenarios):**
1. **Green** - Fast, simple website (45s)
2. **Green** - Wikipedia (72s)
3. **Green** - GitHub (45s)
4. **Yellow** - Heavy site with warnings (168s)
5. **Red** - Invalid domain (8s, failed)

**Test Tools (5 tools):**
- Fast & Reliable (green)
- Wikipedia (green)
- GitHub (green)
- Heavy Site (yellow)
- Invalid URL (red)

---

## Test Coverage

### Expected Coverage by Component

| Component | File | Coverage Target | Expected |
|-----------|------|----------------|----------|
| Container Manager | `container_manager.py` | 80%+ | ~85% |
| Rating Agent | `rating_agent.py` | 80%+ | ~90% |
| Review Generator | `review_generator.py` | 80%+ | ~80% |
| Test Runner | `test_runner.py` | 80%+ | ~75% |
| Orchestration | `testing_orchestration.py` | 80%+ | ~95% |
| **Overall** | **All Sprint 2** | **80%+** | **~85%** ✅ |

### Generate Coverage Report

```bash
pytest tests/test_e2e_sprint2.py \
       tests/test_performance_validation.py \
       tests/test_regression_suite.py \
       --cov=backend/testing \
       --cov=backend/tasks/testing_orchestration \
       --cov-report=html

# Open coverage report
open htmlcov/index.html
```

---

## Performance Benchmarks

### Expected Performance

| Metric | Target | Expected Actual |
|--------|--------|-----------------|
| Container spawn | <30s | 15-25s |
| Traffic-light test | <10 min | 45s-3 min |
| Deep review | <40 min | 30-38 min |
| Rating agent | <2 min | 5-15s |
| Test log storage | <5s | <1s |
| Parallel capacity | 3 tools | 3 tools |

### Performance Report

```bash
# Run performance tests with report generation
pytest tests/test_performance_validation.py -v -s --performance-report

# Report saved to:
# implementation-artifacts/PERFORMANCE_VALIDATION_REPORT.md
```

---

## CI/CD Integration

### GitHub Actions Workflow

```yaml
# .github/workflows/sprint2-tests.yml
name: Sprint 2 Tests

on:
  push:
    branches: [main, develop]
  pull_request:
  schedule:
    - cron: '0 6 * * *'

jobs:
  smoke-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - run: pip install pytest
      - run: pytest tests/test_regression_suite.py::TestSmokeTests -v
  
  e2e-tests:
    needs: smoke-tests
    runs-on: ubuntu-latest
    env:
      SUPABASE_URL: ${{ secrets.STAGING_SUPABASE_URL }}
      SUPABASE_SERVICE_KEY: ${{ secrets.STAGING_SUPABASE_KEY }}
      OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - run: pip install -r requirements.txt pytest pytest-cov
      - run: pytest tests/ -v --cov=backend/testing --cov-report=xml
      - uses: codecov/codecov-action@v3
```

---

## Troubleshooting

### Issue: Tests Skip Due to Missing Docker

**Solution:**
```bash
# Check Docker is running
docker ps

# Build testing image
python3 -c "from testing.container_manager import TestContainerManager; \
            TestContainerManager().build_image()"
```

### Issue: Tests Fail Due to Missing API Keys

**Solution:**
```bash
# Set environment variables
export OPENAI_API_KEY=sk-your-key
export SUPABASE_URL=https://your-project.supabase.co
export SUPABASE_SERVICE_KEY=your-service-key

# Or create .env file
cat > .env << EOF
OPENAI_API_KEY=sk-your-key
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_KEY=your-service-key
EOF
```

### Issue: Low Test Coverage

**Solution:**
```bash
# Generate detailed coverage report
pytest tests/test_e2e_sprint2.py --cov=backend/testing --cov-report=html

# Open report and identify uncovered lines
open htmlcov/index.html
```

### Issue: Tests Timeout

**Solution:**
```bash
# Run with timeout
pytest tests/test_e2e_sprint2.py --timeout=300 -v

# Run specific test
pytest tests/test_e2e_sprint2.py::TestDockerContainerLifecycle::test_container_spawn_and_cleanup -v -s
```

---

## Test Execution Times

| Suite | Tests | Duration | When to Run |
|-------|-------|----------|-------------|
| Smoke Tests | 5 | <10s | Before every commit |
| Regression Suite | 25+ | <2 min | Before every PR |
| Performance Tests | 15+ | 2-5 min | Before releases |
| E2E Suite | 35+ | 5-15 min | Daily in CI/CD |
| Complete Suite | 75+ | 10-20 min | Before major releases |

---

## Test Markers

```bash
# Run smoke tests only
pytest -m smoke -v

# Run regression tests only
pytest -m regression -v

# Run specific test class
pytest tests/test_e2e_sprint2.py::TestDockerContainerLifecycle -v

# Run specific test
pytest tests/test_e2e_sprint2.py::TestDockerContainerLifecycle::test_container_spawn_and_cleanup -v
```

---

## Files and Documentation

### Test Files
- `test_e2e_sprint2.py` - Main E2E test suite (1,400+ lines)
- `test_performance_validation.py` - Performance tests (800+ lines)
- `test_regression_suite.py` - Regression tests (700+ lines)

### Documentation
- `README-SPRINT2-TESTS.md` - This file
- `../implementation-artifacts/TEST_EXECUTION_REPORT.md` - Complete execution guide
- `../implementation-artifacts/STORY-2.11-COMPLETION.md` - Full completion report
- `../implementation-artifacts/STORY-2.11-SUMMARY.md` - Quick summary

---

## Contributing

### Adding New Tests

1. **Choose appropriate test file:**
   - E2E scenarios → `test_e2e_sprint2.py`
   - Performance benchmarks → `test_performance_validation.py`
   - Smoke/regression → `test_regression_suite.py`

2. **Follow existing patterns:**
   - Use fixtures for setup/teardown
   - Mock external APIs (OpenAI, etc.)
   - Clean up test data
   - Add clear docstrings

3. **Update coverage:**
   - Aim for 80%+ coverage
   - Test error paths
   - Test edge cases

### Example Test

```python
def test_new_feature(self, supabase_client, test_tools):
    """Test new feature works correctly."""
    # Setup
    tool = test_tools[0]
    
    # Execute
    result = some_function(tool)
    
    # Assert
    assert result is not None, "Should return result"
    assert result['status'] == 'success', "Should succeed"
    
    # Cleanup (if needed)
    # handled by fixture teardown
```

---

## Quick Reference

### Most Common Commands

```bash
# Quick validation (before commit)
pytest tests/test_regression_suite.py::TestSmokeTests -v

# Before PR
pytest tests/test_regression_suite.py -v

# Before release
pytest tests/ -v --cov=backend/testing --cov-report=html

# View coverage
open htmlcov/index.html
```

### Environment Variables

```bash
# Required
SUPABASE_URL=https://...
SUPABASE_SERVICE_KEY=...
OPENAI_API_KEY=sk-...

# Optional
REDIS_URL=redis://...
DOCKER_HOST=unix:///var/run/docker.sock
```

---

## Support

For issues or questions:
1. Check `TEST_EXECUTION_REPORT.md` for detailed troubleshooting
2. Check `STORY-2.11-COMPLETION.md` for implementation details
3. Review test code for examples
4. Contact: Amelia (BMAD Developer)

---

**Test Suite Version:** 1.0  
**Created:** Story 2.11  
**Last Updated:** February 28, 2026

**Status:** ✅ Ready for continuous validation
