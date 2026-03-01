# AI Weekly - Discovery System Documentation

**Version:** 1.0  
**Last Updated:** 2026-02-28  
**Author:** Amelia, BMAD Developer

---

## Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Data Flow](#data-flow)
4. [Configuration](#configuration)
5. [Running Locally](#running-locally)
6. [Monitoring](#monitoring)
7. [Troubleshooting](#troubleshooting)
8. [Testing](#testing)
9. [Key Functions Reference](#key-functions-reference)

---

## Overview

The AI Weekly Discovery System is an automated pipeline that discovers, processes, and stores 50-100 AI tools daily from multiple sources. The system runs as a background job orchestrated by Celery, with scheduled scraping from Reddit and Twitter, plus manual submissions via a public API.

### Key Features

- **Multi-Source Discovery**: Reddit (PRAW), Twitter (Apify), Manual Submissions (REST API)
- **Intelligent Deduplication**: URL normalization + fuzzy name matching
- **Auto-Categorization**: Keyword-based category assignment with confidence scoring
- **Priority Scoring**: Engagement-based ranking for testing queue
- **Fault-Tolerant**: Error handling, retries, and partial failure recovery
- **Monitored**: Comprehensive logging and metrics (Maxim AI integration)

### Discovery Rate

- **Reddit**: ~30-50 tools/day (3 subreddits × 100 posts × 10-15% hit rate)
- **Twitter**: ~20-30 tools/day (#AITools, #MachineLearning)
- **Manual**: ~5-10 tools/day (public submission form)
- **Total**: 50-100 tools/day after deduplication (~30% duplicate rate)

---

## Architecture

### High-Level Pipeline

```
┌──────────────┐      ┌──────────────┐      ┌──────────────┐
│   Reddit     │      │   Twitter    │      │   Manual     │
│   (PRAW)     │      │   (Apify)    │      │  Submission  │
└──────┬───────┘      └──────┬───────┘      └──────┬───────┘
       │                     │                     │
       │  Posts              │  Tweets             │  API Request
       │                     │                     │
       ▼                     ▼                     ▼
┌─────────────────────────────────────────────────────────┐
│              Tool Extraction & Parsing                  │
│  - URL detection                                        │
│  - Keyword matching                                     │
│  - Metadata extraction                                  │
└─────────────────┬───────────────────────────────────────┘
                  │  Extracted Tools
                  ▼
┌─────────────────────────────────────────────────────────┐
│              Deduplication Engine                       │
│  - URL normalization (lowercase, trim slashes)          │
│  - Fuzzy name matching (Levenshtein distance < 3)       │
│  - Database lookup (existing tools check)               │
└─────────────────┬───────────────────────────────────────┘
                  │  Unique Tools Only
                  ▼
┌─────────────────────────────────────────────────────────┐
│              Category Assignment                        │
│  - Keyword matching against config/categories.json     │
│  - Confidence scoring (0.0-1.0)                         │
│  - Domain-based hints                                   │
└─────────────────┬───────────────────────────────────────┘
                  │  Categorized Tools
                  ▼
┌─────────────────────────────────────────────────────────┐
│              Priority Scoring                           │
│  - Reddit upvotes (40% weight)                          │
│  - Twitter engagement (30% weight)                      │
│  - Category diversity (20% weight)                      │
│  - Source bonus (10% weight)                            │
└─────────────────┬───────────────────────────────────────┘
                  │  Scored Tools
                  ▼
┌─────────────────────────────────────────────────────────┐
│              Supabase Database                          │
│  Table: tools (status='pending', priority=0-100)        │
└─────────────────────────────────────────────────────────┘
```

### Orchestration Architecture

```
┌─────────────────┐
│  Celery Beat    │  Scheduler (triggers tasks on schedule)
│   (Scheduler)   │  - Reddit: every 6 hours
└────────┬────────┘  - Twitter: every 2 hours
         │           - Priority updates: every 6 hours
         │
         ▼
┌─────────────────┐
│  Redis Queue    │  Message broker (Upstash)
│   (Upstash)     │  - Task queue
└────────┬────────┘  - Result backend
         │           - Rate limiting
         │
         ▼
┌─────────────────┐      ┌──────────────────┐
│  Celery Worker  │─────►│  Discovery Tasks │
│   (Processor)   │      │  - Reddit scraper│
└─────────────────┘      │  - Twitter scraper│
                         │  - Priority update│
                         └──────────────────┘
```

---

## Data Flow

### Step-by-Step: Reddit Post → Database Entry

**1. Scheduled Trigger (Celery Beat)**

```python
# Every 6 hours: 00:00, 06:00, 12:00, 18:00 UTC
scrape_reddit_pipeline.delay()
```

**2. Reddit API Fetch (PRAW)**

```python
# Fetch hot posts from target subreddits
subreddit = reddit.subreddit('MachineLearning')
for submission in subreddit.hot(limit=100):
    # Extract: id, title, selftext, url, score, author, created_utc
    post_dict = {...}
```

**3. Tool Extraction (RedditToolExtractor)**

```python
# Check if post is tool-related (keyword matching)
if self._is_tool_related(post['title'], post['selftext']):
    # Extract URLs from body
    urls = self._extract_urls(post['selftext'])
    
    # Parse tool info
    tool = {
        'name': 'GPT-4 API',
        'url': 'https://openai.com/gpt-4',
        'description': 'OpenAI GPT-4 API for developers',
        'source': {
            'platform': 'reddit',
            'post_url': 'https://reddit.com/r/MachineLearning/...',
            'author': 'username',
            'upvotes': 1234
        }
    }
```

**4. Deduplication Check (DeduplicationEngine)**

```python
# Normalize URL
normalized_url = normalize_url('HTTPS://OpenAI.COM/GPT-4/')
# Result: 'https://openai.com/gpt-4'

# Check database for exact URL match
existing_tool = db.table('tools').select('*').eq('url', normalized_url).execute()

if existing_tool.data:
    # Duplicate found - merge metadata
    merge_duplicate_metadata(existing_tool, new_source='reddit', ...)
else:
    # New tool - proceed to next step
    pass
```

**5. Category Assignment (CategoryAssigner)**

```python
# Match keywords from config/categories.json
matched_keywords = ['api', 'gpt', 'developer']
category = 'code_generation'
confidence = 0.85

tool['category'] = category
tool['category_confidence'] = confidence
tool['matched_keywords'] = matched_keywords
```

**6. Priority Scoring**

```python
# Calculate priority score (0-100)
priority = (
    reddit_upvotes * 0.4 +        # 1234 → 49.4 points
    category_diversity * 0.2 +     # Low diversity → 10 points
    source_bonus * 0.1             # Reddit → 5 points
)
# Final score: 64.4
```

**7. Database Insert (Supabase)**

```python
tool_data = {
    'slug': 'gpt-4-api',
    'name': 'GPT-4 API',
    'url': 'https://openai.com/gpt-4',
    'description': 'OpenAI GPT-4 API for developers',
    'category': 'code_generation',
    'priority': 64,
    'status': 'pending',
    'source': 'reddit',
    'source_url': 'https://reddit.com/r/MachineLearning/...',
    'metadata': {
        'source': {...},
        'category_confidence': 0.85,
        'matched_keywords': ['api', 'gpt', 'developer']
    }
}

db.table('tools').insert(tool_data).execute()
```

**8. Logging & Metrics**

```python
logger.info(f"✅ Inserted: GPT-4 API (priority: 64)")

# Send metrics to Maxim AI
send_metrics_to_maxim('reddit_scraping', {
    'tools_found': 47,
    'duplicates': 12,
    'new_tools': 35,
    'runtime_seconds': 45.2
})
```

---

## Configuration

### Environment Variables

Required environment variables in `.env`:

```bash
# ============================================
# Reddit API (Story 1.2)
# ============================================
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_client_secret
REDDIT_USER_AGENT=AIWeekly/1.0

# ============================================
# Twitter API (Story 1.3)
# ============================================
APIFY_TOKEN=your_apify_token

# ============================================
# Database (Story 1.1)
# ============================================
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_KEY=your_service_role_key
SUPABASE_ANON_KEY=your_anon_key

# ============================================
# Redis/Celery (Story 1.10)
# ============================================
REDIS_URL=redis://default:password@your-redis.upstash.io:6379

# ============================================
# Monitoring (Optional)
# ============================================
MAXIM_API_KEY=your_maxim_api_key  # For metrics
LOG_LEVEL=INFO                     # DEBUG, INFO, WARNING, ERROR
```

**How to Get Credentials:**

- **Reddit API**: https://www.reddit.com/prefs/apps → Create app → Copy client ID/secret
- **Apify**: https://console.apify.com/account/integrations → API Token
- **Supabase**: Supabase project settings → API → Service role key
- **Upstash Redis**: https://console.upstash.com → Create database → Copy Redis URL

### Keyword Configuration

File: `backend/config/categories.json`

Defines keywords and domains for each category:

```json
{
  "categories": {
    "code_generation": {
      "keywords": ["code", "copilot", "autocomplete", "programming", ...],
      "domains": ["github.com", "replit.com", "codesandbox.io"]
    },
    "image_video": {
      "keywords": ["image", "video", "midjourney", "dalle", ...],
      "domains": ["huggingface.co", "midjourney.com"]
    },
    ...
  }
}
```

**To Add a New Category:**

1. Edit `backend/config/categories.json`
2. Add category with keywords and domains
3. Update database enum constraint:

```sql
ALTER TABLE tools 
DROP CONSTRAINT tools_category_check;

ALTER TABLE tools 
ADD CONSTRAINT tools_category_check 
CHECK (category IN ('code_generation', 'image_video', 'data_analysis', 'research', 'productivity', 'chatbots', 'your_new_category', 'other'));
```

4. Restart Celery worker

### Schedule Configuration

File: `backend/celery_app.py`

Modify `app.conf.beat_schedule` to change scraping frequency:

```python
app.conf.beat_schedule = {
    'scrape-reddit-every-6-hours': {
        'task': 'tasks.discovery_pipeline.scrape_reddit_pipeline',
        'schedule': crontab(minute=0, hour='*/6'),  # Change '*/6' to desired interval
    },
    'scrape-twitter-every-2-hours': {
        'task': 'tasks.discovery_pipeline.scrape_twitter_pipeline',
        'schedule': crontab(minute=0, hour='*/2'),  # Change '*/2' to desired interval
    },
}
```

**Crontab Format:**

- `minute=0, hour='*/6'` → Every 6 hours at :00 (00:00, 06:00, 12:00, 18:00)
- `minute=30, hour=9` → Daily at 9:30 AM
- `day_of_week=1` → Every Monday

---

## Running Locally

### Prerequisites

1. **Python 3.11+** installed
2. **Redis** running (Upstash or local)
3. **Environment variables** configured in `.env`

### Installation

```bash
# Navigate to backend directory
cd /Users/austenallred/clawd/bmad-factory/projects/aiweekly/backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp ../.env.example .env
# Edit .env with your credentials
nano .env
```

### Start Celery Worker

**Development Mode (Worker + Beat in one process):**

```bash
cd backend
./scripts/run_celery_dev.sh
```

**Production Mode (Separate processes):**

Terminal 1:
```bash
cd backend
./scripts/run_celery_worker.sh
```

Terminal 2:
```bash
cd backend
./scripts/run_celery_beat.sh
```

### Manual Job Trigger

**CLI Method:**

```bash
# Trigger Reddit scraping
celery -A celery_app call tasks.discovery_pipeline.scrape_reddit_pipeline

# Trigger Twitter scraping
celery -A celery_app call tasks.discovery_pipeline.scrape_twitter_pipeline

# Trigger full pipeline (Reddit + Twitter)
celery -A celery_app call tasks.discovery_pipeline.full_discovery_pipeline

# Update priority scores
celery -A celery_app call tasks.discovery_pipeline.update_tool_priorities
```

**Python Script Method:**

```bash
cd backend

# Trigger Reddit scraping
python scripts/trigger_discovery.py reddit

# Trigger Twitter scraping
python scripts/trigger_discovery.py twitter

# Trigger full pipeline
python scripts/trigger_discovery.py full

# Check task status
python scripts/trigger_discovery.py status <task_id>

# List scheduled tasks
python scripts/trigger_discovery.py schedule
```

**Python API Method:**

```python
from tasks.discovery_pipeline import (
    scrape_reddit_pipeline,
    scrape_twitter_pipeline,
    full_discovery_pipeline
)

# Trigger task
result = scrape_reddit_pipeline.delay()

# Get task ID
print(f"Task ID: {result.id}")

# Check status (non-blocking)
print(f"Status: {result.status}")  # PENDING, STARTED, SUCCESS, FAILURE

# Wait for result (blocking)
try:
    stats = result.get(timeout=600)  # 10 minute timeout
    print(f"✅ Completed! New tools: {stats['new_tools']}")
except Exception as e:
    print(f"❌ Failed: {e}")
```

---

## Monitoring

### Log Output

Celery worker logs include structured output:

```
[2026-02-28 18:00:00: INFO] =====================================
[2026-02-28 18:00:00: INFO] 🚀 Starting Reddit scraping pipeline
[2026-02-28 18:00:00: INFO] =====================================
[2026-02-28 18:00:05: INFO] 📡 Fetching posts from r/MachineLearning...
[2026-02-28 18:00:12: INFO] ✅ r/MachineLearning: Found 23 tools
[2026-02-28 18:00:18: INFO] 📡 Fetching posts from r/LocalLLaMA...
[2026-02-28 18:00:25: INFO] ✅ r/LocalLLaMA: Found 15 tools
[2026-02-28 18:00:30: INFO] 📡 Fetching posts from r/artificial...
[2026-02-28 18:00:37: INFO] ✅ r/artificial: Found 9 tools
[2026-02-28 18:00:45: INFO] 📊 Total tools extracted: 47
[2026-02-28 18:00:45: INFO] 🔄 Duplicate found: ChatGPT
[2026-02-28 18:00:45: INFO] ✅ Inserted: GPT-4 API (priority: 64)
[2026-02-28 18:00:45: INFO] =====================================
[2026-02-28 18:00:45: INFO] ✅ Reddit pipeline completed: 35 new tools, 12 duplicates
[2026-02-28 18:00:45: INFO] ⏱️  Runtime: 45.2s
[2026-02-28 18:00:45: INFO] =====================================
```

### Railway Dashboard (Production)

**Location:** https://railway.app/project/your-project-id

**What to Monitor:**
1. **Celery Worker Logs**: Real-time task execution
2. **CPU Usage**: Should be <50% during scraping
3. **Memory**: Should be <512 MB (worker uses ~200 MB baseline)
4. **Network**: Spikes during Reddit/Twitter API calls

**Alerts to Set:**
- Worker crashes (check logs for `SIGTERM`, `OOM`)
- High error rate (>5 errors per pipeline run)
- Slow execution (>5 minutes per pipeline)

### Maxim AI Dashboard

**Location:** https://maxim.ai/dashboard (if configured)

**Metrics Sent:**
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

### Key Metrics to Watch

| Metric | Healthy Range | Action Threshold |
|--------|---------------|------------------|
| **Tools discovered/day** | 50-100 | <20 (check scrapers) |
| **Duplicate rate** | 20-40% | >60% (keyword tuning needed) |
| **Error rate** | 0-5 per run | >10 (investigate logs) |
| **Pipeline runtime** | 1-3 minutes | >5 minutes (API rate limit?) |
| **Category confidence** | >0.7 avg | <0.5 (keyword update needed) |

---

## Troubleshooting

### Common Errors and Solutions

#### 1. Reddit API Rate Limit

**Error:**
```
praw.exceptions.TooManyRequests: received 429 HTTP response
```

**Cause:** Reddit API rate limit exceeded (60 requests/minute)

**Solution:**
- Task will auto-retry after 5 minutes
- Reduce `limit=100` in `subreddit.hot(limit=100)` to `limit=50`
- Add delays between requests: `time.sleep(1)`

---

#### 2. Apify Quota Exceeded

**Error:**
```
ApifyClientError: Actor run limit reached. Upgrade your plan.
```

**Cause:** Apify free tier limit hit (usually $5/month free credit)

**Solution:**
- Check Apify usage: https://console.apify.com/billing
- Upgrade plan or reduce Twitter scraping frequency
- Alternative: Switch to direct Twitter API (requires Twitter API approval)

---

#### 3. Database Connection Timeout

**Error:**
```
supabase.lib.exceptions.PostgrestAPIError: Connection timeout
```

**Cause:** Supabase connection pool exhausted or network issue

**Solution:**
- Check Supabase dashboard for database health
- Verify `SUPABASE_URL` and `SUPABASE_SERVICE_KEY` in `.env`
- Check connection pool settings (default: 10 connections)
- Add retry logic: Task will auto-retry 3 times with 5-minute delay

---

#### 4. Celery Worker Not Processing Tasks

**Symptom:** Tasks appear in logs but never execute

**Cause:** Worker not running or not connected to Redis

**Solution:**
```bash
# Check if worker is running
ps aux | grep celery

# Check Redis connection
redis-cli -u $REDIS_URL ping
# Should return: PONG

# Restart worker
pkill -f "celery worker"
./scripts/run_celery_worker.sh
```

---

#### 5. Duplicate Tools Still Being Inserted

**Symptom:** Same tool appears multiple times with different slugs

**Cause:** URL normalization not catching edge cases

**Solution:**
```python
# Check normalized URLs in database
SELECT name, url, slug FROM tools WHERE name ILIKE '%tool name%';

# Manually deduplicate
DELETE FROM tools WHERE id IN (
    SELECT id FROM (
        SELECT id, ROW_NUMBER() OVER (PARTITION BY url ORDER BY discovered_at DESC) AS rn
        FROM tools
    ) t WHERE t.rn > 1
);

# Update normalization logic in scripts/deduplication.py
# Add edge case handling
```

---

#### 6. Category Assignment Confidence Low

**Symptom:** Many tools assigned to `'other'` category with confidence <0.5

**Cause:** Keywords not matching tool descriptions

**Solution:**
```bash
# Analyze unassigned tools
SELECT name, description, category, metadata->'category_confidence' AS confidence
FROM tools
WHERE category = 'other'
ORDER BY discovered_at DESC
LIMIT 20;

# Update keywords in backend/config/categories.json
# Add missing keywords based on tool descriptions
nano backend/config/categories.json

# Restart Celery worker to reload config
pkill -f "celery worker"
./scripts/run_celery_worker.sh
```

---

### Manual Tool Addition

If scraping fails for a specific tool, you can add it manually:

**Option 1: Public API (Recommended)**

```bash
curl -X POST https://aiweekly.com/api/tools/discover \
  -H "Content-Type: application/json" \
  -d '{
    "name": "AwesomeAI",
    "url": "https://awesomeai.com",
    "category": "code_generation",
    "description": "AI coding assistant",
    "submitted_by_email": "admin@aiweekly.com"
  }'
```

**Option 2: Direct Database Insert**

```sql
INSERT INTO tools (
    slug,
    name,
    url,
    description,
    category,
    priority,
    status,
    source,
    source_url,
    metadata
) VALUES (
    'awesomeai',
    'AwesomeAI',
    'https://awesomeai.com',
    'AI coding assistant',
    'code_generation',
    50,
    'pending',
    'manual_submission',
    NULL,
    '{"submitted_by": "admin@aiweekly.com"}'::jsonb
);
```

---

## Testing

### Unit Tests

Run unit tests for individual modules:

```bash
cd backend

# Test deduplication engine
pytest tests/test_deduplication.py -v

# Test category assignment
pytest tests/test_category_assignment.py -v

# Test Reddit extraction
pytest tests/test_reddit_extraction.py -v

# Test Twitter extraction
pytest tests/test_twitter_extraction.py -v

# Run all tests
pytest tests/ -v
```

### End-to-End Test (Story 1.11)

**Full pipeline test with real data:**

```bash
cd backend
python scripts/test_end_to_end.py
```

**What it tests:**
1. Reddit scraping (fetch 10 posts from r/MachineLearning)
2. Tool extraction (parse posts for tool URLs)
3. Deduplication (check against database)
4. Category assignment (assign categories with confidence)
5. Priority scoring (calculate scores based on engagement)
6. Database insertion (insert new tools)

**Expected output:**
```
========================================
🧪 AI Weekly Discovery Pipeline E2E Test
========================================

Step 1: Scraping Reddit...
✅ Fetched 10 posts from r/MachineLearning

Step 2: Extracting tools...
✅ Extracted 3 tools

Step 3: Checking for duplicates...
🔄 Duplicate found: ChatGPT (skipping)
✅ 2 unique tools

Step 4: Assigning categories...
✅ CodeAssist → code_generation (confidence: 0.85)
✅ ImageGen AI → image_video (confidence: 0.92)

Step 5: Calculating priorities...
✅ CodeAssist → priority: 67
✅ ImageGen AI → priority: 54

Step 6: Inserting into database...
✅ Inserted 2 tools

========================================
✅ E2E Test Passed!
Tools: 2 inserted, 1 duplicate
Runtime: 8.3 seconds
========================================
```

### Integration Test (Celery Task)

**Test Celery task execution:**

```bash
cd backend

# Trigger test pipeline
celery -A celery_app call tasks.discovery_pipeline.scrape_reddit_pipeline

# Check task status
python scripts/trigger_discovery.py status <task_id>
```

---

## Key Functions Reference

### `extract_tool_from_reddit_post(post_dict)`

**Module:** `backend/scripts/extract_reddit_tools.py`  
**Purpose:** Parse a Reddit post and extract tool information

**Input:**
```python
post_dict = {
    'id': 'abc123',
    'title': 'Awesome new AI tool for coding!',
    'selftext': 'Check out CodeAssist at https://codeassist.ai',
    'url': 'https://reddit.com/r/MachineLearning/...',
    'author': 'username',
    'score': 1234,
    'created_utc': '2026-02-28T18:00:00Z',
    'subreddit': 'MachineLearning'
}
```

**Output:**
```python
[{
    'name': 'CodeAssist',
    'url': 'https://codeassist.ai',
    'description': 'AI tool for coding',
    'slug': 'codeassist',
    'category': 'code_generation',
    'category_confidence': 0.85,
    'matched_keywords': ['code', 'coding', 'ai'],
    'source': {
        'platform': 'reddit',
        'post_url': 'https://reddit.com/r/MachineLearning/...',
        'author': 'username',
        'upvotes': 1234,
        'subreddit': 'MachineLearning'
    }
}]
```

**Usage:**
```python
from scripts.extract_reddit_tools import RedditToolExtractor

extractor = RedditToolExtractor()
tools = extractor.extract_tools_from_post(post_dict)

for tool in tools:
    print(f"Found: {tool['name']} at {tool['url']}")
```

---

### `is_duplicate_tool(name, url)`

**Module:** `backend/scripts/deduplication.py`  
**Purpose:** Check if a tool already exists in the database

**Input:**
```python
name = "ChatGPT"
url = "HTTPS://OpenAI.COM/ChatGPT/"
```

**Output:**
```python
(True, existing_tool_dict)  # If duplicate found
(False, None)               # If unique
```

**Logic:**
1. Normalize URL: `https://openai.com/chatgpt`
2. Check exact URL match in database
3. If no URL match, check fuzzy name match (Levenshtein distance < 3)
4. Return `(is_duplicate, existing_tool_or_none)`

**Usage:**
```python
from scripts.deduplication import DeduplicationEngine

deduper = DeduplicationEngine()
is_dup, existing_tool = deduper.is_duplicate_tool(
    name="ChatGPT",
    url="https://openai.com/chatgpt"
)

if is_dup:
    print(f"Duplicate! Existing tool: {existing_tool['name']}")
else:
    print("New tool - proceed with insertion")
```

---

### `assign_category(name, description, url)`

**Module:** `backend/tasks/category_assignment.py`  
**Purpose:** Auto-assign a category based on keywords and domain

**Input:**
```python
name = "CodeAssist"
description = "AI pair programming tool for VS Code"
url = "https://codeassist.ai"
```

**Output:**
```python
{
    'category': 'code_generation',
    'confidence': 0.85,
    'matched_keywords': ['code', 'programming', 'ai'],
    'method': 'keyword'  # or 'domain', 'fallback'
}
```

**Logic:**
1. Extract keywords from name + description
2. Match against `config/categories.json` keywords
3. Calculate confidence score: `matched_keywords / total_keywords`
4. If no keyword match, check domain (e.g., github.com → code_generation)
5. If no domain match, assign `'other'` with confidence 0.3

**Usage:**
```python
from tasks.category_assignment import CategoryAssigner

assigner = CategoryAssigner()
result = assigner.assign_category(
    name="CodeAssist",
    description="AI pair programming tool",
    url="https://codeassist.ai"
)

print(f"Category: {result['category']} (confidence: {result['confidence']})")
```

---

## Additional Resources

- **Backend README**: `/backend/README.md` - API documentation
- **Orchestration Guide**: `/backend/ORCHESTRATION.md` - Celery setup
- **Celery Quickstart**: `/backend/QUICKSTART-CELERY.md` - Quick reference
- **PRD**: `/planning-artifacts/prd.md` - Product requirements
- **Architecture**: `/planning-artifacts/architecture.md` - System design
- **Sprint Plan**: `/implementation-artifacts/sprint-1-plan.md` - Sprint 1 tasks

---

## Changelog

- **2026-02-28**: Initial version (Story 1.12) - Amelia
- Document created for Sprint 1 (Epic 1 - Tool Discovery)
- Covers Stories 1.1-1.10 implementation

---

**Questions or Issues?**  
Contact: Amelia, BMAD Developer  
Slack: #aiweekly-dev  
Email: dev@aiweekly.com
