# AI Weekly - Discovery Orchestration Setup

**Story 1.10: Discovery Scheduler**

This document explains the background job orchestration system that powers AI Weekly's automated tool discovery pipeline.

---

## Overview

The discovery orchestration system uses **Celery** with **Redis** (Upstash) to run scheduled background jobs that:
1. Scrape Reddit for AI tools (every 6 hours)
2. Scrape Twitter for AI tools (every 2 hours)
3. Deduplicate discovered tools
4. Assign categories and calculate priority scores
5. Store new tools in the database

## Architecture

```
┌─────────────────┐
│  Celery Beat    │  Scheduler (triggers tasks on schedule)
│   (Scheduler)   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐      ┌─────────────────┐
│  Redis (Upstash)│◄────►│  Celery Worker  │
│   Task Queue    │      │  (Processor)    │
└─────────────────┘      └────────┬────────┘
                                  │
                                  ▼
                         ┌─────────────────┐
                         │  Supabase DB    │
                         │  (Storage)      │
                         └─────────────────┘
```

### Components

1. **Celery Beat** - Scheduler that triggers tasks based on cron schedules
2. **Celery Worker** - Processes tasks from the Redis queue
3. **Redis (Upstash)** - Message broker and result backend
4. **Discovery Pipeline** - Orchestrates scraping, deduplication, and scoring

---

## Installation

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

Dependencies added for Story 1.10:
- `celery==5.3.6` - Task queue framework
- `redis==5.0.1` - Redis client
- `python-slugify==8.0.4` - URL slugification

### 2. Configure Redis (Upstash)

Sign up for Upstash Redis (free tier):
1. Visit https://console.upstash.com
2. Create a new Redis database
3. Copy the connection URL

Add to `.env`:
```bash
REDIS_URL=redis://default:your_password@your-redis.upstash.io:port
```

### 3. Verify Environment Variables

Ensure all required environment variables are set in `.env`:

```bash
# Redis
REDIS_URL=redis://...

# Reddit API
REDDIT_CLIENT_ID=...
REDDIT_CLIENT_SECRET=...
REDDIT_USER_AGENT=AIWeekly/1.0

# Twitter API (Apify)
APIFY_TOKEN=...

# Supabase Database
SUPABASE_URL=https://...
SUPABASE_SERVICE_KEY=...

# Optional: Monitoring
MAXIM_API_KEY=...  # For metrics
```

---

## Usage

### Development Mode (Single Process)

For local testing, run worker + beat together:

```bash
cd backend
./scripts/run_celery_dev.sh
```

This starts both the worker and scheduler in one process (not recommended for production).

### Production Mode (Separate Processes)

In production, run worker and beat as separate processes:

**Terminal 1 - Start Worker:**
```bash
cd backend
./scripts/run_celery_worker.sh
```

**Terminal 2 - Start Beat:**
```bash
cd backend
./scripts/run_celery_beat.sh
```

### Manual Trigger (CLI)

Trigger pipelines manually for testing or on-demand execution:

```bash
cd backend

# Trigger Reddit scraping
python scripts/trigger_discovery.py reddit

# Trigger Twitter scraping
python scripts/trigger_discovery.py twitter

# Trigger full pipeline (Reddit + Twitter)
python scripts/trigger_discovery.py full

# Update priority scores
python scripts/trigger_discovery.py priorities

# Check task status
python scripts/trigger_discovery.py status <task_id>

# List scheduled tasks
python scripts/trigger_discovery.py schedule
```

### Manual Trigger (Python)

```python
from tasks.discovery_pipeline import (
    scrape_reddit_pipeline,
    scrape_twitter_pipeline,
    full_discovery_pipeline
)

# Trigger Reddit scraping
result = scrape_reddit_pipeline.delay()
print(f"Task ID: {result.id}")

# Check status
print(f"Status: {result.status}")

# Wait for result (blocks until complete)
stats = result.get(timeout=600)  # 10 minute timeout
print(f"Tools found: {stats['new_tools']}")
```

---

## Scheduled Tasks

### Task Schedule

| Task | Frequency | Schedule (UTC) | Description |
|------|-----------|----------------|-------------|
| **Reddit Scraping** | Every 6 hours | 00:00, 06:00, 12:00, 18:00 | Scrape r/MachineLearning, r/LocalLLaMA, r/artificial |
| **Twitter Scraping** | Every 2 hours | 00:00, 02:00, 04:00, ... | Scrape #AITools, #MachineLearning |
| **Full Pipeline** | Daily | 00:00 (midnight) | Combined Reddit + Twitter scraping |
| **Priority Updates** | Every 6 hours | 00:30, 06:30, 12:30, 18:30 | Recalculate priority scores |

### Task Configuration

Schedule is defined in `backend/celery_app.py`:

```python
app.conf.beat_schedule = {
    'scrape-reddit-every-6-hours': {
        'task': 'tasks.discovery_pipeline.scrape_reddit_pipeline',
        'schedule': crontab(minute=0, hour='*/6'),
    },
    'scrape-twitter-every-2-hours': {
        'task': 'tasks.discovery_pipeline.scrape_twitter_pipeline',
        'schedule': crontab(minute=0, hour='*/2'),
    },
    # ... more tasks
}
```

To modify schedules, edit `celery_app.py` and restart Celery Beat.

---

## Pipeline Details

### Reddit Pipeline (`scrape_reddit_pipeline`)

**Steps:**
1. Initialize Reddit client (PRAW)
2. Fetch hot posts from target subreddits (limit: 100 per subreddit)
3. Extract tool information using `RedditToolExtractor`
4. Check for duplicates using `DeduplicationEngine`
5. Assign categories and calculate priority scores
6. Insert new tools into database with `status='pending'`

**Error Handling:**
- If a subreddit fails, log error and continue to next subreddit
- If Reddit API is down, retry task after 5 minutes (max 3 retries)
- Errors are logged and sent to Maxim AI monitoring

**Output:**
```python
{
    'tools_found': 47,
    'duplicates': 12,
    'new_tools': 35,
    'errors': 0,
    'runtime_seconds': 45.2
}
```

### Twitter Pipeline (`scrape_twitter_pipeline`)

**Steps:**
1. Run Apify Twitter scraper with search queries
2. Extract tool information using `TwitterToolExtractor`
3. Check for duplicates using `DeduplicationEngine`
4. Assign categories and calculate priority scores
5. Insert new tools into database with `status='pending'`

**Error Handling:**
- If Apify fails, retry task after 5 minutes (max 3 retries)
- If Twitter extraction fails for a tweet, log error and continue
- Errors are logged and sent to Maxim AI monitoring

**Output:**
```python
{
    'tools_found': 23,
    'duplicates': 5,
    'new_tools': 18,
    'errors': 0,
    'runtime_seconds': 67.8
}
```

### Full Pipeline (`full_discovery_pipeline`)

Runs both Reddit and Twitter pipelines sequentially, then updates priority scores.

**Steps:**
1. Run Reddit pipeline
2. Run Twitter pipeline
3. Update priority scores for all pending tools

**Output:**
```python
{
    'reddit': { ... },
    'twitter': { ... },
    'total_new_tools': 53,
    'total_duplicates': 17,
    'total_errors': 0,
    'runtime_seconds': 125.6
}
```

### Priority Update (`update_tool_priorities`)

Recalculates priority scores for all pending tools based on:
- Reddit upvotes (40% weight)
- Twitter engagement (30% weight)
- Category diversity (20% weight)
- Manual submission flag (10% weight)

**Output:**
```python
{
    'total_tools': 234,
    'max_score': 87.5,
    'avg_score': 42.3,
    'updated_tools': ['uuid1', 'uuid2', ...]
}
```

---

## Monitoring & Logging

### Log Output

Celery logs include:
- Task start/end timestamps
- Tools discovered, duplicates filtered, new tools added
- Errors with full stack traces
- Performance metrics (runtime, tools/second)

Example log:
```
[2026-02-28 18:00:00: INFO/MainProcess] 🚀 Starting Reddit scraping pipeline
[2026-02-28 18:00:05: INFO/MainProcess] 📡 Fetching posts from r/MachineLearning...
[2026-02-28 18:00:12: INFO/MainProcess] ✅ r/MachineLearning: Found 23 tools
[2026-02-28 18:00:45: INFO/MainProcess] ✅ Reddit pipeline completed: 35 new tools, 12 duplicates
[2026-02-28 18:00:45: INFO/MainProcess] ⏱️  Runtime: 45.2s
```

### Metrics (Maxim AI Integration)

After each job run, metrics are sent to Maxim AI (if `MAXIM_API_KEY` is configured):

```json
{
    "task": "reddit_scraping",
    "status": "success",
    "timestamp": "2026-02-28T18:00:45Z",
    "metrics": {
        "tools_found": 47,
        "duplicates": 12,
        "new_tools": 35,
        "errors": 0,
        "runtime_seconds": 45.2
    }
}
```

This enables:
- Success/failure rate tracking
- Performance monitoring
- Alert on failures

---

## Troubleshooting

### Common Issues

**1. Celery worker won't start**
```
Error: REDIS_URL not set in .env
```
→ Ensure `REDIS_URL` is configured in `.env`

**2. Tasks not executing**
```
WARNING: No workers available
```
→ Start the Celery worker: `./scripts/run_celery_worker.sh`

**3. Beat not scheduling tasks**
```
Tasks appear in logs but don't execute
```
→ Ensure both worker AND beat are running (separate processes in production)

**4. Database connection errors**
```
ValueError: SUPABASE_URL and SUPABASE_SERVICE_KEY must be set
```
→ Verify Supabase credentials in `.env`

**5. Reddit/Twitter API errors**
```
praw.exceptions.OAuthException
```
→ Check Reddit API credentials in `.env`

### Debug Mode

Run Celery with debug logging:

```bash
./scripts/run_celery_dev.sh --loglevel=debug
```

This shows:
- Task routing
- Result backend operations
- Detailed error traces

### Check Task Status

Use the trigger script to check task status:

```bash
python scripts/trigger_discovery.py status <task_id>
```

Or via Python:

```python
from celery.result import AsyncResult
from celery_app import app

result = AsyncResult('task-id', app=app)
print(f"State: {result.state}")
print(f"Info: {result.info}")
```

---

## Railway Deployment (Alternative)

If Celery is overkill for your use case, you can use Railway's built-in cron jobs instead.

Add to `railway.toml`:

```toml
[[services]]
name = "discovery-cron"
source = "backend"

[services.cron]
enabled = true

# Reddit scraping every 6 hours
[[services.cron.schedule]]
command = "python scripts/trigger_discovery.py reddit"
schedule = "0 */6 * * *"

# Twitter scraping every 2 hours
[[services.cron.schedule]]
command = "python scripts/trigger_discovery.py twitter"
schedule = "0 */2 * * *"

# Priority updates every 6 hours
[[services.cron.schedule]]
command = "python scripts/trigger_discovery.py priorities"
schedule = "30 */6 * * *"
```

**Pros:**
- Simpler setup (no Redis, no Celery)
- Native Railway integration

**Cons:**
- Less flexible (can't change schedules without redeployment)
- No task retries or result tracking
- Limited monitoring

---

## Future Enhancements (Post-Sprint 1)

- **Admin Dashboard Integration** (Sprint 5): Trigger pipelines from web UI
- **Real-time Monitoring**: Live task status dashboard
- **Custom Schedules**: User-configurable scraping frequency
- **Webhooks**: Notify on pipeline completion
- **Performance Optimization**: Parallel scraping, caching

---

## Files

- `backend/celery_app.py` - Celery configuration and schedule
- `backend/tasks/discovery_pipeline.py` - Orchestration tasks
- `backend/scripts/run_celery_worker.sh` - Worker launcher
- `backend/scripts/run_celery_beat.sh` - Beat launcher
- `backend/scripts/run_celery_dev.sh` - Development mode launcher
- `backend/scripts/trigger_discovery.py` - Manual trigger CLI

---

## Support

For issues or questions:
1. Check the logs (Celery worker and beat)
2. Verify environment variables in `.env`
3. Test manual triggers: `python scripts/trigger_discovery.py reddit`
4. Review task status: `python scripts/trigger_discovery.py status <task_id>`

**Story 1.10 Complete** ✅
