# End-to-End Pipeline Testing - Story 1.11

## Overview

This document describes how to run the end-to-end discovery pipeline tests for AI Weekly.

## Test Coverage

The E2E test suite (`test_e2e_pipeline.py`) validates:

1. **Full Pipeline Execution**
   - Scrape 100 Reddit posts → Extract tools (expect 5-10)
   - Scrape 100 tweets → Extract tools (expect 3-5)
   - Deduplicate tools (expect 1-2 duplicates)
   - Categorize all tools
   - Score all tools
   - Insert into database

2. **Performance Validation**
   - Pipeline completes in < 10 minutes (target: 5-8 minutes)
   - No database connection timeouts
   - No API rate limit errors

3. **Data Quality Validation**
   - All inserted tools have valid URLs (HTTP 200 check)
   - All tools have assigned categories (no NULL values)
   - All tools have priority scores > 0
   - Duplicate detection works correctly

4. **Error Scenarios**
   - Reddit API down → Twitter scraping continues
   - Invalid URL in Reddit post → tool skipped, logged
   - Database insertion fails → retry logic works

5. **Logging & Monitoring**
   - All logs written to Railway logs
   - No sensitive data (API keys, emails) logged
   - Metrics appear in Maxim AI dashboard

## Prerequisites

### 1. Environment Variables

Create a `.env` file in the `backend/` directory with:

```bash
# Supabase Configuration
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_KEY=your-service-role-key-here

# Reddit API (required for E2E test)
REDDIT_CLIENT_ID=your-reddit-client-id
REDDIT_CLIENT_SECRET=your-reddit-client-secret
REDDIT_USER_AGENT=AIWeekly/1.0

# Redis (Celery broker)
REDIS_URL=redis://default:password@your-upstash-url:6379

# Maxim AI (optional - for monitoring)
MAXIM_API_KEY=your-maxim-api-key
```

### 2. Reddit API Setup

Follow instructions in `REDDIT_SETUP.md` to obtain Reddit API credentials.

### 3. Twitter/Apify Setup (Optional)

Twitter scraping test is currently skipped. To enable:
- Set up Apify account
- Configure Apify Twitter scraper
- Update `test_04_twitter_scraping` to remove `@pytest.mark.skip`

## Running the Tests

### Option 1: Run Full E2E Test Suite

```bash
cd backend/

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run all E2E tests
python -m pytest tests/test_e2e_pipeline.py -v -s
```

### Option 2: Run Individual Tests

```bash
# Test environment setup only
pytest tests/test_e2e_pipeline.py::TestE2EPipeline::test_01_environment_setup -v

# Test database connectivity
pytest tests/test_e2e_pipeline.py::TestE2EPipeline::test_02_database_connectivity -v

# Test Reddit scraping (requires API credentials)
pytest tests/test_e2e_pipeline.py::TestE2EPipeline::test_03_reddit_scraping -v -s
```

### Option 3: Run with Performance Profiling

```bash
# Generate performance profile
python -m cProfile -o profile.stats tests/test_e2e_pipeline.py

# Analyze profile
python -c "import pstats; p = pstats.Stats('profile.stats'); p.sort_stats('cumulative').print_stats(20)"
```

## Test Execution Checklist

Use this checklist when running E2E tests:

- [ ] Environment variables configured (`.env` file exists)
- [ ] Database accessible (Supabase connection works)
- [ ] Reddit API credentials valid (test with `test_reddit_connection.py`)
- [ ] Redis running (Celery broker accessible)
- [ ] Staging database configured (separate from production)
- [ ] Test execution started: `<timestamp>`
- [ ] Test execution completed: `<timestamp>`
- [ ] Total runtime: `<duration>`
- [ ] All tests passed: Yes/No
- [ ] Performance metrics recorded: Yes/No
- [ ] Data quality validated: Yes/No
- [ ] Test tools cleaned up: Yes/No

## Expected Results

### Acceptance Criteria Validation

| Criteria | Target | Actual | Status |
|----------|--------|--------|--------|
| Reddit tools extracted | 5-10 | ___ | ⬜ Pass / ⬜ Fail |
| Twitter tools extracted | 3-5 | ___ | ⬜ Pass / ⬜ Fail |
| Duplicates detected | 1-2 | ___ | ⬜ Pass / ⬜ Fail |
| Pipeline runtime | < 10 min | ___ | ⬜ Pass / ⬜ Fail |
| All tools categorized | 100% | ___ | ⬜ Pass / ⬜ Fail |
| All tools have priority > 0 | 100% | ___ | ⬜ Pass / ⬜ Fail |
| URL accessibility rate | > 80% | ___ | ⬜ Pass / ⬜ Fail |
| No database timeouts | 0 | ___ | ⬜ Pass / ⬜ Fail |
| No API rate limits hit | 0 | ___ | ⬜ Pass / ⬜ Fail |

### Performance Targets

- **Reddit scraping**: < 3 minutes
- **Twitter scraping**: < 2 minutes
- **Deduplication**: < 1 minute
- **Category assignment**: < 30 seconds
- **Priority scoring**: < 30 seconds
- **Database insertion**: < 1 minute
- **Total pipeline**: < 10 minutes (target: 5-8 minutes)

## Troubleshooting

### Common Issues

1. **Missing environment variables**
   - Error: `ValueError: SUPABASE_URL and SUPABASE_SERVICE_KEY must be set`
   - Solution: Create `.env` file with required credentials

2. **Reddit API authentication failed**
   - Error: `OAuthException: invalid_grant`
   - Solution: Verify `REDDIT_CLIENT_ID` and `REDDIT_CLIENT_SECRET` are correct

3. **Database connection timeout**
   - Error: `ConnectionRefusedError`
   - Solution: Check Supabase URL and verify network connectivity

4. **Redis connection failed**
   - Error: `redis.exceptions.ConnectionError`
   - Solution: Verify `REDIS_URL` is correct and Redis is running

5. **Rate limit errors**
   - Error: `429 Too Many Requests`
   - Solution: Reduce scraping frequency or wait before retrying

## Staging vs. Production

**IMPORTANT**: Always run E2E tests in a **staging environment** first!

### Staging Setup

1. Create separate Supabase project for staging
2. Use staging Redis instance
3. Configure `.env` with staging credentials:

```bash
SUPABASE_URL=https://your-staging-project.supabase.co
SUPABASE_SERVICE_KEY=your-staging-service-key
REDIS_URL=redis://staging-redis-url:6379
```

### Database Cleanup

After running E2E tests, clean up test data:

```sql
-- Delete tools inserted during E2E test
DELETE FROM tools 
WHERE metadata->>'test_run' = 'e2e_story_1.11';
```

Or use the cleanup function in the test (runs automatically on teardown).

## Continuous Integration

To run E2E tests in CI/CD (GitHub Actions, Railway):

```yaml
# .github/workflows/e2e-test.yml
name: E2E Pipeline Test

on:
  push:
    branches: [main, develop]
  schedule:
    - cron: '0 0 * * 0'  # Weekly on Sunday

jobs:
  e2e-test:
    runs-on: ubuntu-latest
    
    env:
      SUPABASE_URL: ${{ secrets.STAGING_SUPABASE_URL }}
      SUPABASE_SERVICE_KEY: ${{ secrets.STAGING_SUPABASE_KEY }}
      REDDIT_CLIENT_ID: ${{ secrets.REDDIT_CLIENT_ID }}
      REDDIT_CLIENT_SECRET: ${{ secrets.REDDIT_CLIENT_SECRET }}
      REDIS_URL: ${{ secrets.STAGING_REDIS_URL }}
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          cd backend
          pip install -r requirements.txt
      
      - name: Run E2E tests
        run: |
          cd backend
          pytest tests/test_e2e_pipeline.py -v --tb=short
      
      - name: Upload test results
        if: always()
        uses: actions/upload-artifact@v3
        with:
          name: e2e-test-results
          path: backend/test-results/
```

## Next Steps

After successful E2E testing:

1. ✅ Verify all acceptance criteria met
2. ✅ Document any deviations or issues
3. ✅ Update `STORY-1.11-COMPLETION.md` with results
4. ✅ Schedule regular E2E test runs (before each sprint demo)
5. ✅ Set up monitoring alerts for pipeline failures
