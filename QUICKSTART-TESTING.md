# Quick Start: AI Weekly Testing System

**Get the automated testing pipeline running in 5 minutes** ⚡

---

## Prerequisites

- ✅ Docker installed and running
- ✅ Python 3.11+
- ✅ Node.js 18+
- ✅ Supabase project created
- ✅ OpenAI API key

---

## 1. Clone & Install (2 minutes)

```bash
# Navigate to project
cd /Users/austenallred/clawd/bmad-factory/projects/aiweekly

# Backend
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Frontend (admin dashboard)
cd ../frontend/admin-dashboard
npm install
```

---

## 2. Configure Environment (1 minute)

Create `.env` in project root:

```bash
# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_KEY=your-service-role-key
SUPABASE_ANON_KEY=your-anon-key

# OpenAI (for rating agent)
OPENAI_API_KEY=sk-your-openai-key

# Redis (Upstash - for Celery)
REDIS_URL=redis://default:password@your-redis.upstash.io:6379

# Docker
DOCKER_HOST=unix:///var/run/docker.sock
```

---

## 3. Database Setup (1 minute)

```bash
# Apply Sprint 2 migrations
cd supabase/migrations
supabase link --project-ref your-project-id
supabase db push

# Verify tables created
psql $SUPABASE_URL -c "SELECT tablename FROM pg_tables WHERE schemaname='public'"
# Should see: tools, ratings, test_logs, reviews
```

---

## 4. Build Docker Test Image (1 minute, one-time)

```bash
cd backend/testing
python3 -c "from container_manager import TestContainerManager; TestContainerManager().build_image()"
```

This builds the Playwright test container (takes 1-2 minutes first time).

---

## 5. Start Services (30 seconds)

Open 4 terminal windows:

**Terminal 1: Testing Worker**
```bash
cd backend
source venv/bin/activate
celery -A celery_app worker --loglevel=info -c 3
```

**Terminal 2: Scheduler (Celery Beat)**
```bash
cd backend
source venv/bin/activate
celery -A celery_app beat --loglevel=info
```

**Terminal 3: Monitoring Dashboard (Flower)**
```bash
cd backend
source venv/bin/activate
celery -A celery_app flower --port=5555
```

**Terminal 4: Admin Dashboard**
```bash
cd frontend/admin-dashboard
npm run dev
```

---

## 6. Verify Installation (30 seconds)

```bash
# Quick validation
cd backend/testing
python3 quick_test.py

# Expected output:
# ✅ Docker daemon accessible
# ✅ Test container manager initialized
# ✅ OpenAI API configured
# ✅ Supabase connection successful
```

---

## 7. Create Test Data (Optional)

```bash
cd backend
python scripts/create_mock_data.py
```

This creates:
- 10 mock ratings (4 green, 4 yellow, 2 red)
- 5 mock reviews (1,000-1,500 words)

---

## Access Points

Once running, access:

| Service | URL | Description |
|---------|-----|-------------|
| **Admin Dashboard** | http://localhost:3001/admin/review | Review ratings/reviews |
| **Flower (Celery Monitor)** | http://localhost:5555 | Task monitoring |
| **Backend API** | http://localhost:8000/docs | FastAPI docs |

---

## Test the Pipeline

### Quick Test (5 tools, ~10 minutes)

```bash
cd backend
python -c "
from tasks.testing_orchestration import queue_daily_tests
queue_daily_tests.delay()
"
```

This queues the top 5 priority tools for testing. Monitor progress:

1. **Flower:** http://localhost:5555 → See active tasks
2. **Admin Dashboard:** http://localhost:3001/admin/review → Review results
3. **Database:** `SELECT * FROM ratings WHERE tested_at > NOW() - INTERVAL '1 hour'`

---

## Daily Automated Testing

Celery Beat automatically runs:

- **06:00 UTC:** Queue top 25 priority tools for testing
- **12:00 UTC:** Generate 5 deep reviews from Green-rated tools

No manual intervention needed—check admin dashboard for results!

---

## Common Commands

```bash
# Check Celery worker status
celery -A celery_app inspect active

# Restart Celery workers
pkill -f celery
./scripts/start_testing_worker.sh

# View task history
celery -A celery_app events

# Check Redis connection
redis-cli -u $REDIS_URL ping

# Rebuild Docker test image
cd backend/testing
docker build -f ../docker/Dockerfile.testing -t aiweekly-test-runner:latest ..
```

---

## Troubleshooting

### Docker Container Won't Start

```bash
# Check Docker daemon
docker ps

# Check permissions
sudo usermod -aG docker $USER
# Then logout/login

# Check disk space
df -h  # Need 10GB+ free
```

### Celery Tasks Not Running

```bash
# Check Redis
redis-cli -u $REDIS_URL ping
# Should return: PONG

# Check worker logs
celery -A celery_app worker --loglevel=debug
```

### OpenAI API Errors

```bash
# Verify API key
echo $OPENAI_API_KEY
# Should start with: sk-

# Test connection
cd backend/testing
python3 -c "from rating_agent import RatingAgent; print(RatingAgent().test_connection())"
```

---

## Next Steps

Once setup is complete:

1. **Add tools to test:** Insert into `tools` table with `status='pending'`
2. **Review ratings:** Admin dashboard → Ratings tab
3. **Approve reviews:** Admin dashboard → Reviews tab
4. **Monitor tasks:** Flower dashboard → Task history
5. **Check logs:** `backend/logs/celery.log`

---

## Full Documentation

For detailed information:

- **System Architecture:** `docs/sprint-2-testing-system.md` (1,800 words)
- **Troubleshooting Guide:** `docs/sprint-2-testing-system.md#troubleshooting`
- **Story Completion Reports:** `implementation-artifacts/STORY-2.*-COMPLETION.md`

---

## Quick Reference Card

| Task | Command |
|------|---------|
| Start testing worker | `celery -A celery_app worker -c 3` |
| Start scheduler | `celery -A celery_app beat` |
| Start monitoring | `celery -A celery_app flower` |
| Start admin dashboard | `npm run dev` (in frontend/admin-dashboard) |
| Queue test jobs | `queue_daily_tests.delay()` |
| Validate setup | `python testing/quick_test.py` |
| Rebuild Docker image | `TestContainerManager().build_image()` |

---

**Time to first test result:** ~5 minutes after setup  
**Daily automated testing:** 06:00 UTC (top 25 tools)  
**Deep reviews generation:** 12:00 UTC (top 5 green tools)

✅ **You're ready to start testing AI tools!**
