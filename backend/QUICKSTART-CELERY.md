# AI Weekly — Celery Quick Start Guide

**Story 1.10: Discovery Scheduler**

This is a 5-minute quick start guide to get the AI Weekly discovery pipeline running locally.

---

## Prerequisites

- Python 3.7+
- Upstash Redis account (free tier: https://console.upstash.com)
- Reddit API credentials
- Apify API token
- Supabase database

---

## 1. Install Dependencies (2 minutes)

```bash
cd backend
pip install -r requirements.txt
```

This installs:
- `celery==5.3.6` — Task queue
- `redis==5.0.1` — Redis client
- All other dependencies from previous stories

---

## 2. Configure Environment (2 minutes)

```bash
# Copy example environment file
cp .env.example .env

# Edit .env and add these required variables:
nano .env
```

**Required variables:**
```bash
# Redis (Upstash)
REDIS_URL=redis://default:your_password@your-redis.upstash.io:port

# Reddit API
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_client_secret
REDDIT_USER_AGENT=AIWeekly/1.0

# Twitter API (Apify)
APIFY_TOKEN=your_apify_token

# Supabase Database
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_KEY=your_service_role_key
```

**Optional variables:**
```bash
# Monitoring (optional)
MAXIM_API_KEY=your_maxim_api_key
```

---

## 3. Test Configuration (30 seconds)

```bash
# Verify Celery loads
python3 -c "from celery_app import app; print('✅ Celery loaded successfully')"

# List scheduled tasks
python scripts/trigger_discovery.py schedule
```

**Expected output:**
```
✅ Celery loaded successfully

======================================================================
⏰ Scheduled Tasks (Celery Beat)
======================================================================

📅 scrape-reddit-every-6-hours
   Task: tasks.discovery_pipeline.scrape_reddit_pipeline
   Schedule: <crontab: 0 */6 * * * (m/h/dw/M/d)>

📅 scrape-twitter-every-2-hours
   Task: tasks.discovery_pipeline.scrape_twitter_pipeline
   Schedule: <crontab: 0 */2 * * * (m/h/dw/M/d)>

📅 full-discovery-daily
   Task: tasks.discovery_pipeline.full_discovery_pipeline
   Schedule: <crontab: 0 0 * * * (m/h/dw/M/d)>

📅 update-priorities-every-6-hours
   Task: tasks.discovery_pipeline.update_tool_priorities
   Schedule: <crontab: 30 */6 * * * (m/h/dw/M/d)>
======================================================================
```

---

## 4. Run the Discovery Pipeline (30 seconds)

### Option A: Manual Trigger (Test Mode)

```bash
# Trigger Reddit scraping
python scripts/trigger_discovery.py reddit

# Trigger Twitter scraping
python scripts/trigger_discovery.py twitter

# Trigger full pipeline (Reddit + Twitter)
python scripts/trigger_discovery.py full

# Update priority scores
python scripts/trigger_discovery.py priorities
```

**Expected output:**
```
======================================================================
🚀 Triggering reddit pipeline...
   Time: 2026-02-28T21:00:00.000000
======================================================================
✅ Task submitted!
   Task ID: abc123-def456-ghi789
   Status: PENDING

💡 Check status with:
   python trigger_discovery.py status abc123-def456-ghi789
======================================================================
```

### Option B: Start Worker + Beat (Production Mode)

**Terminal 1 — Start Worker:**
```bash
./scripts/run_celery_worker.sh
```

**Terminal 2 — Start Beat:**
```bash
./scripts/run_celery_beat.sh
```

**Expected:** Worker processes tasks, Beat triggers scheduled jobs

### Option C: Development Mode (Single Process)

```bash
./scripts/run_celery_dev.sh
```

**Note:** Runs worker + beat in one process (not recommended for production)

---

## 5. Monitor Tasks (30 seconds)

### Check Task Status

```bash
python scripts/trigger_discovery.py status <task_id>
```

**Expected output:**
```
======================================================================
📊 Task Status: abc123-def456-ghi789
======================================================================
   State: SUCCESS
   Ready: True
   Successful: True
   Result: {'tools_found': 47, 'duplicates': 12, 'new_tools': 35, 'errors': 0, 'runtime_seconds': 45.2}
======================================================================
```

### View Logs

Celery worker logs to stdout. Look for:
```
[2026-02-28 21:00:00: INFO/MainProcess] 🚀 Starting Reddit scraping pipeline
[2026-02-28 21:00:45: INFO/MainProcess] ✅ Reddit pipeline completed: 35 new tools, 12 duplicates
[2026-02-28 21:00:45: INFO/MainProcess] ⏱️  Runtime: 45.2s
```

### Check Database

```bash
# Query Supabase for new tools
# Tools should have status='pending' and be ready for Sprint 2 testing
```

---

## Common Issues & Fixes

### Issue: `ModuleNotFoundError: No module named 'celery'`
**Fix:** Run `pip install -r requirements.txt`

### Issue: `Error: REDIS_URL not set in .env`
**Fix:** Add `REDIS_URL` to `.env` file with Upstash Redis URL

### Issue: `ValueError: SUPABASE_URL and SUPABASE_SERVICE_KEY must be set`
**Fix:** Add Supabase credentials to `.env` file

### Issue: Tasks not executing
**Fix:** Ensure both worker AND beat are running (or use dev mode)

### Issue: `praw.exceptions.OAuthException`
**Fix:** Verify Reddit API credentials in `.env` are correct

### Issue: Worker crashes with timeout
**Fix:** Task time limits are 30 minutes. Check for infinite loops or API hangs.

---

## Next Steps

Once the pipeline is running:

1. **Monitor Metrics** — Check logs for tools discovered, duplicates filtered
2. **Verify Database** — Query Supabase `tools` table for new entries
3. **Adjust Schedules** — Edit `celery_app.py` to change scraping frequency
4. **Test Error Handling** — Disable Reddit API and verify pipeline continues to Twitter
5. **Sprint 2** — Begin tool testing and review generation

---

## Production Deployment

### Railway (Recommended)

**Add two services:**

1. **Celery Worker**
   - Command: `./scripts/run_celery_worker.sh`
   - Environment: Copy all variables from `.env`

2. **Celery Beat**
   - Command: `./scripts/run_celery_beat.sh`
   - Environment: Copy all variables from `.env`

### Alternative: Railway Cron Jobs

See `backend/ORCHESTRATION.md` for Railway cron job configuration (simpler but less flexible).

---

## Documentation

- **ORCHESTRATION.md** — Comprehensive guide (installation, usage, troubleshooting)
- **STORY-1.10-COMPLETION.md** — Detailed implementation report
- **STORY-1.10-SUMMARY.md** — Quick summary of what was built
- **STORY-1.10-VERIFICATION.md** — Implementation verification checklist

---

## Support

**Troubleshooting:** See `backend/ORCHESTRATION.md` (Troubleshooting section)

**Questions:** Review completion report at `implementation-artifacts/STORY-1.10-COMPLETION.md`

---

**You're ready to run the AI Weekly discovery pipeline!** 🚀

**Next:** Story 1.11 (End-to-end testing) or Sprint 2 (Tool testing)
