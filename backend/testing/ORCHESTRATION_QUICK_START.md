# Testing Orchestration Quick Start (Story 2.10)

**AI Weekly** — Celery-based testing pipeline orchestration

---

## Overview

The testing orchestration system manages the complete automated testing workflow:

1. **Queue** → Top 25 priority tools queued daily at 06:00 UTC
2. **Fetch** → Tool data retrieved from database
3. **Test** → Docker container spawned, Playwright test executed
4. **Rate** → LLM agent analyzes test log and assigns rating
5. **Store** → Results saved to database, tool status updated

---

## Architecture

### Components

```
┌─────────────────┐
│  Celery Beat    │  (Scheduler)
│  06:00 UTC      │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────┐
│  queue_daily_tests()            │  Fetch top 25 pending tools
│  Tasks: testing_orchestration   │  Queue each for testing
└────────┬────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│  run_tool_test(tool_id)         │  Orchestrate testing workflow
│  Max 3 concurrent (parallel)    │
└────────┬────────────────────────┘
         │
         ├──► [1] Fetch tool from DB
         ├──► [2] Spawn Docker container
         ├──► [3] Run Playwright test
         ├──► [4] Parse test log JSON
         ├──► [5] Invoke rating agent (GPT-4)
         ├──► [6] Store results + rating
         └──► [7] Update status → "tested"
```

### Resource Limits

- **Max Concurrent Tests**: 3 (Docker containers)
- **Task Timeout**: 15 minutes (10 min test + 5 min overhead)
- **Retry Logic**: 1 retry after 10 minutes
- **Container Resources**: 2GB RAM, 2 vCPU, 10GB disk

---

## Quick Start

### 1. Prerequisites

Ensure you have:

- ✅ Docker installed and running
- ✅ Redis (Upstash) configured
- ✅ Supabase credentials in `.env`
- ✅ OpenAI API key in `.env`
- ✅ Testing Docker image built (Story 2.1)

```bash
# Verify Docker is running
docker ps

# Check Redis connection
redis-cli -u $REDIS_URL ping
# Expected: PONG

# Build testing image
cd backend
python -c "from testing.container_manager import TestContainerManager; TestContainerManager().build_image()"
```

### 2. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

New dependency added for Story 2.10:
- `flower==2.0.1` (Celery monitoring dashboard)

### 3. Start Celery Worker (Testing Queue)

The testing worker processes tasks from the `testing` queue with concurrency limit of 3:

```bash
# Option 1: Use provided script
./scripts/start_testing_worker.sh

# Option 2: Manual command
celery -A celery_app worker -c 3 -Q testing --loglevel=info
```

**Worker Output:**
```
celery@testing-worker ready.
- celery.backend_cleanup
- tasks.testing_orchestration.queue_daily_tests
- tasks.testing_orchestration.run_tool_test
```

### 4. Start Celery Beat (Scheduler)

In a separate terminal:

```bash
celery -A celery_app beat --loglevel=info
```

**Beat will schedule:**
- `queue_daily_tests` → Daily at 06:00 UTC

### 5. Start Celery Flower (Monitoring)

In a separate terminal:

```bash
# Option 1: Use provided script
./scripts/start_flower.sh

# Option 2: Manual command
celery -A celery_app flower --port=5555 --url_prefix=/admin/tasks
```

**Access dashboard:**
- Local: http://localhost:5555/admin/tasks
- Credentials: `admin:changeme` (set via `FLOWER_USER` / `FLOWER_PASSWORD` env vars)

---

## Usage

### Manual Testing (Single Tool)

```python
from tasks.testing_orchestration import run_tool_test

# Queue a single tool for testing
result = run_tool_test.delay("f47ac10b-58cc-4372-a567-0e02b2c3d479")

# Get task ID
task_id = result.id
print(f"Task queued: {task_id}")

# Check status (async)
print(result.status)  # PENDING, STARTED, SUCCESS, FAILURE, RETRY

# Get result (blocks until complete)
final_result = result.get(timeout=900)
print(final_result)
```

### Batch Testing (Daily Cron)

```python
from tasks.testing_orchestration import queue_daily_tests

# Manually trigger daily batch (normally runs via Beat at 06:00 UTC)
result = queue_daily_tests.delay()

# Check result
final_result = result.get(timeout=60)
print(f"Queued {final_result['queued_count']} tools")
```

### Check Task Status via CLI

```bash
# List active tasks
celery -A celery_app inspect active

# List scheduled tasks
celery -A celery_app inspect scheduled

# List registered tasks
celery -A celery_app inspect registered
```

---

## Monitoring

### Celery Flower Dashboard

Access at: http://localhost:5555/admin/tasks

**Key Features:**
- Real-time task monitoring
- Task history and results
- Worker status and metrics
- Retry/revoke tasks
- Task timeline visualization

**Important Views:**
- **Tasks** → See all queued/active/completed tasks
- **Workers** → Monitor worker health and capacity
- **Broker** → Redis queue status

### Task Metrics

Each task provides:
- `status`: success | error | skipped
- `tool_id`: UUID of tested tool
- `rating`: green | yellow | red
- `confidence`: 0-100 (LLM confidence score)
- `exit_code`: 0 (success) | 1 (failure) | 124 (timeout)
- `container_id`: Docker container ID

---

## Testing

### Integration Test (5 Tools)

Run the end-to-end integration test:

```bash
cd backend
pytest tests/test_orchestration_integration.py -v -s
```

**Test Plan:**
- Creates 5 test tools (3 green, 1 yellow, 1 red expected)
- Queues all for testing
- Verifies ratings and database updates
- Cleans up test data

**Expected Output:**
```
Testing Orchestration Integration Test (Story 2.10)
============================================================

[Step 1/4] Queuing tools for testing...
  Queuing: Test Tool 1 - Fast and Simple
    Status: success
    Rating: green (confidence: 95%)
  ...

[Step 2/4] Verifying task completion...
  Success: 5/5

[Step 3/4] Verifying database updates...
  Test Tool 1 - Fast and Simple          | Status: tested     | Rating: green
  ...

[Step 4/4] Verifying rating distribution...
  Green: 3
  Yellow: 1
  Red: 1

✅ Integration test PASSED!
```

### Manual Test (Single Tool)

```bash
# Run synchronously (for testing)
python -c "
from tasks.testing_orchestration import run_tool_test
result = run_tool_test('YOUR_TOOL_ID_HERE')
print(result)
"
```

---

## Production Deployment

### Environment Variables

Add to `.env`:

```bash
# Redis (Upstash)
REDIS_URL=redis://default:password@your-upstash-url:6379

# Celery Flower Authentication
FLOWER_USER=admin
FLOWER_PASSWORD=your-secure-password-here

# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_KEY=your-service-role-key

# OpenAI (for rating agent)
OPENAI_API_KEY=sk-...
```

### Process Management (Systemd)

Create systemd service files:

**1. Worker Service** (`/etc/systemd/system/aiweekly-worker.service`):

```ini
[Unit]
Description=AI Weekly Celery Testing Worker
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/var/www/aiweekly/backend
Environment="PATH=/var/www/aiweekly/backend/venv/bin"
ExecStart=/var/www/aiweekly/backend/venv/bin/celery -A celery_app worker -c 3 -Q testing --loglevel=info
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**2. Beat Service** (`/etc/systemd/system/aiweekly-beat.service`):

```ini
[Unit]
Description=AI Weekly Celery Beat Scheduler
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/var/www/aiweekly/backend
Environment="PATH=/var/www/aiweekly/backend/venv/bin"
ExecStart=/var/www/aiweekly/backend/venv/bin/celery -A celery_app beat --loglevel=info
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**3. Flower Service** (`/etc/systemd/system/aiweekly-flower.service`):

```ini
[Unit]
Description=AI Weekly Celery Flower Monitoring
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/var/www/aiweekly/backend
Environment="PATH=/var/www/aiweekly/backend/venv/bin"
ExecStart=/var/www/aiweekly/backend/venv/bin/celery -A celery_app flower --port=5555 --url_prefix=/admin/tasks
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Enable and start:**

```bash
sudo systemctl enable aiweekly-worker aiweekly-beat aiweekly-flower
sudo systemctl start aiweekly-worker aiweekly-beat aiweekly-flower
sudo systemctl status aiweekly-worker aiweekly-beat aiweekly-flower
```

### Nginx Proxy (for Flower)

Add to nginx config:

```nginx
# Celery Flower monitoring dashboard
location /admin/tasks {
    proxy_pass http://localhost:5555/admin/tasks;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    
    # Basic auth (optional, Flower has built-in auth)
    auth_basic "Restricted";
    auth_basic_user_file /etc/nginx/.htpasswd;
}
```

---

## Troubleshooting

### Worker Not Picking Up Tasks

**Check 1: Is worker running?**
```bash
celery -A celery_app inspect active
```

**Check 2: Is Redis accessible?**
```bash
redis-cli -u $REDIS_URL ping
```

**Check 3: Are tasks registered?**
```bash
celery -A celery_app inspect registered
# Should see: tasks.testing_orchestration.run_tool_test
```

### Docker Container Errors

**Check 1: Is Docker running?**
```bash
docker ps
```

**Check 2: Is testing image built?**
```bash
docker images | grep aiweekly-testing
```

**Check 3: Check container logs**
```bash
# View recent container logs
docker ps -a --filter "name=aiweekly-test-" --format "table {{.ID}}\t{{.Image}}\t{{.Status}}"

# Get logs from specific container
docker logs <container_id>
```

### Rating Agent Errors

**Check 1: OpenAI API key set?**
```bash
echo $OPENAI_API_KEY
```

**Check 2: Test rating agent directly**
```bash
cd backend/testing
python rating_agent.py --test-log test_log_example.json --tool-id test-123
```

### Task Stuck in PENDING

Possible causes:
- Worker not running
- Wrong queue (task in `testing` queue, worker listening to `default`)
- Redis connection issue

**Fix:**
```bash
# Restart worker with correct queue
celery -A celery_app worker -c 3 -Q testing --loglevel=info
```

---

## Next Steps

1. ✅ **Story 2.10 Complete** → Testing orchestration working
2. 🎯 **Story 2.11** → Manual Review Dashboard (flag low-confidence ratings)
3. 🎯 **Story 2.12** → Publishing Pipeline (approved tests → public)
4. 🎯 **Story 3.x** → Deep Review Generation

---

## Related Documentation

- **Story 2.1**: Container Manager (`testing/TESTING_GUIDE.md`)
- **Story 2.3**: Test Runner (`testing/README.md`)
- **Story 2.4**: Rating Agent (`testing/RATING_AGENT_README.md`)
- **Celery Setup**: `backend/QUICKSTART-CELERY.md`

---

**Questions?** Check the implementation artifacts or run the integration tests!
