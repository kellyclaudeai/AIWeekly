# AI Weekly — Sprint 2 Plan

**Sprint:** Sprint 2 (Epic 2 - Automated Testing)  
**Duration:** 5 days (recommended parallel execution)  
**Target Launch:** May 21, 2026 (12 weeks from project start)  
**Dependencies:** Sprint 1 COMPLETE ✅ (Tool discovery pipeline operational)  
**Focus:** Traffic-light rating system + Deep review generation

---

## 1. Sprint Goal

**Deliver an automated testing pipeline that validates 20-30 AI tools daily, assigns traffic-light ratings (🟢🟡🔴), generates 5 Wirecutter-level deep reviews (1,500 words each), and publishes test logs for transparency — all with human editorial oversight before publication.**

---

## 2. Sprint Duration

**5 days** (Monday-Friday recommended for synchronous handoffs)

- Days 1-2: Docker testing infrastructure + Playwright automation
- Days 3-4: LLM rating logic + deep review generation
- Day 5: Admin review dashboard + E2E testing

**Estimated Effort:** 38 points (vs Sprint 1's 19 points)  
**Parallel Capacity:** Up to 6 concurrent stories (with 6 developer agents)

---

## 3. Story Breakdown

### 3.1 Infrastructure Stories (Foundation - Days 1-2)

---

#### **Story 2.1: Docker Testing Environment** 
**ID:** 2.1  
**Title:** Docker-Isolated Test Containers  
**Estimated Effort:** L (6 hours)

**Description:**  
Create Docker-based isolated testing environment that spins up fresh Ubuntu 22.04 containers with Playwright, Chrome, and Python 3.11+ for reproducible tool testing. Each test runs in a clean container to prevent cross-contamination.

**Acceptance Criteria:**
1. Dockerfile creates Ubuntu 22.04 base with Playwright + Chrome headless installed
2. Container starts in <30 seconds
3. Container has 2GB RAM limit, 2 vCPU, 10GB disk
4. Container auto-terminates after 60 minutes (hard timeout)
5. Container logs streamed to Railway console
6. Screenshot capture working (saves to `/tmp/screenshots/`)
7. Container network isolated (no outbound except HTTP/HTTPS)
8. Exit codes captured: 0 (success), 1 (failure), 124 (timeout)

**Technical Notes:**
- Use `playwright/python:v1.40.0` as base image (includes Chrome)
- Mount test scripts via Docker volume
- Use Docker SDK for Python to spawn containers from backend
- Store container ID in `test_logs.container_id` for debugging
- Railway supports up to 10 containers; start with 3 parallel workers

**Dependencies:**
- None (parallel with 2.2)

**Parallel:** Yes (can run simultaneously with 2.2, 2.3)

---

#### **Story 2.2: Database Schema for Testing**
**ID:** 2.2  
**Title:** Extend Database for Ratings & Test Logs  
**Estimated Effort:** S (2 hours)

**Description:**  
Create `ratings` and `test_logs` tables in Supabase PostgreSQL to store traffic-light ratings, one-sentence takes, test execution logs, and screenshots.

**Acceptance Criteria:**
1. `ratings` table created with fields: id, tool_id, rating (enum: green/yellow/red), one_sentence_take, test_duration_seconds, confidence_score, tested_at, tested_by, is_published, published_at
2. `test_logs` table created with fields: id, rating_id, log_data (JSONB), screenshots (TEXT[]), execution_time_ms, container_id, exit_code, error_message
3. Foreign keys: ratings.tool_id → tools.id, test_logs.rating_id → ratings.id (CASCADE delete)
4. Indexes: idx_ratings_tool_id, idx_ratings_published, idx_test_logs_rating_id
5. RLS policies: Public read on published ratings, admin-only write
6. Migration script runs without errors on Supabase
7. Test data inserted successfully (5 sample ratings + logs)

**Technical Notes:**
- Refer to architecture.md Section 3.1.2 and 3.1.3 for exact schema
- `log_data` JSONB structure: {steps[], observations[], errors[], screenshots[]}
- Confidence score 0-100: AI self-assessment of rating accuracy
- One rating per tool enforced in application layer (not DB constraint)

**Dependencies:**
- None (parallel with 2.1)

**Parallel:** Yes (foundational, blocks nothing initially)

---

#### **Story 2.3: Playwright Automation Scripts**
**ID:** 2.3  
**Title:** Browser Automation Test Framework  
**Estimated Effort:** M (4 hours)

**Description:**  
Build Playwright-based testing framework that navigates to tool URLs, follows installation steps, executes basic functionality tests, captures screenshots, and logs observations.

**Acceptance Criteria:**
1. `test_runner.py` script accepts tool URL + category as CLI args
2. Script navigates to URL, waits for page load (<10s timeout)
3. Detects signup/login flow: clicks signup button if present
4. Fills test forms with dummy data (email: test@aiweekly.test)
5. Takes screenshots: (1) initial page, (2) after signup, (3) after first action
6. Executes category-specific test:
   - Code tools: Find code editor, type "hello world", check output
   - Image tools: Find upload button, generate/upload image, check render
   - Data tools: Upload CSV, run basic analysis
   - API tools: Send test API request, check response
7. Returns structured JSON log: {steps[], observations[], errors[], duration_ms, exit_code}
8. Handles errors gracefully: timeout → exit code 124, crash → exit code 1
9. Screenshots saved to `/tmp/screenshots/{tool_slug}-{timestamp}-{step}.png`
10. Script tested manually on 5 real tools (3 green, 1 yellow, 1 red expected)

**Technical Notes:**
- Playwright headless: `browser.new_page(headless=True)`
- Timeout per action: 10 seconds (fail fast)
- Error handling: try/except on all Playwright actions
- CLI interface: `python test_runner.py --url <url> --category <category> --slug <slug>`
- Return JSON to stdout for parsing by orchestrator

**Dependencies:**
- 2.1 (Docker environment must exist to test Playwright)

**Parallel:** Can start simultaneously with 2.1 (develop locally, then test in Docker)

---

### 3.2 Rating Logic Stories (Core Intelligence - Days 2-3)

---

#### **Story 2.4: Traffic-Light Rating Agent**
**ID:** 2.4  
**Title:** LLM-Powered Rating Assignment (Red/Yellow/Green)  
**Estimated Effort:** L (6 hours)

**Description:**  
Build LLM-powered agent (GPT-4 Turbo) that analyzes test logs and screenshots to assign traffic-light ratings (🟢 Green, 🟡 Yellow, 🔴 Red) with one-sentence explanation.

**Acceptance Criteria:**
1. `rating_agent.py` accepts test log JSON + screenshot URLs
2. Agent sends structured prompt to GPT-4 Turbo with:
   - Tool URL, category, test duration
   - Test log (steps, observations, errors)
   - Screenshots (base64-encoded or URLs)
3. Prompt includes rating criteria:
   - **Green**: Install <5 min, core functionality works, no major errors
   - **Yellow**: Install >5 min OR complex setup OR limited use cases OR minor bugs
   - **Red**: Broken, inaccessible, vaporware, or not functional
4. LLM returns JSON: {rating: "green"|"yellow"|"red", one_sentence_take: "...", confidence: 0-100, reasoning: "..."}
5. Agent stores result in `ratings` table with is_published=false
6. Agent stores full test log in `test_logs` table with rating_id foreign key
7. Confidence threshold: Flag for manual review if confidence <70
8. One-sentence take: 2-3 sentences max, explains rating clearly
9. Agent tested on 10 mock test logs (distribution: 5 green, 3 yellow, 2 red)
10. Accuracy validated: 9/10 correct ratings vs expected (90%+ accuracy target)

**Technical Notes:**
- Use GPT-4 Turbo (128K context): `gpt-4-turbo-2024-04-09`
- Prompt engineering: Include 3 examples per rating tier (few-shot learning)
- Screenshot analysis: Send up to 3 screenshots per test (most important: initial page, error screens, final state)
- Token optimization: Truncate test logs if >10K tokens (keep first/last steps + errors)
- Cost per rating: ~$0.05-0.10 (500 input tokens, 100 output tokens)
- Fallback: If LLM timeout, mark as "pending_review" for manual rating

**Dependencies:**
- 2.2 (Database schema must exist)
- 2.3 (Test logs must be generated first)

**Parallel:** No (sequential after 2.3)

---

#### **Story 2.5: Test Log Storage & Retrieval**
**ID:** 2.5  
**Title:** Public Test Log Pages for Transparency  
**Estimated Effort:** S (2 hours)

**Description:**  
Create API endpoint and frontend page to display detailed test logs for any rated tool, enabling users to verify rating methodology.

**Acceptance Criteria:**
1. API endpoint: `GET /api/test-logs/:rating_id` returns full test log JSON
2. Test log page: `/tools/:slug/test-log` renders human-readable log
3. Page displays:
   - Tool name, category, test duration, timestamp
   - Step-by-step execution log with timestamps
   - Observations (what worked)
   - Errors/warnings (what failed)
   - Screenshots (embedded images, clickable for full-size)
   - Container ID and exit code (for debugging)
4. Logs publicly accessible (no authentication required)
5. Logs retained for 90 days (automatic cleanup via cron job)
6. Frontend styled with Tailwind CSS (readable, professional)
7. "View Test Log" link added to tool detail pages
8. Mobile-responsive layout
9. Schema.org structured data for SEO (TestLogPage entity)

**Technical Notes:**
- Use Next.js SSG (static generation) for test log pages
- Screenshots stored in Supabase Storage: `/test-logs/{rating_id}/{step}.png`
- Log format: Render JSONB as collapsible sections (steps, observations, errors)
- Pagination: If log >100 steps, paginate (25 steps per page)
- Privacy: Redact sensitive data (API keys, emails) from logs before display

**Dependencies:**
- 2.2 (Database schema)
- 2.4 (Test logs must be generated)

**Parallel:** Can start after 2.2 (develop UI independently, mock data)

---

### 3.3 Deep Review Stories (Premium Content - Days 3-4)

---

#### **Story 2.6: Deep Review Generation Agent**
**ID:** 2.6  
**Title:** LLM-Generated 1,500-Word Wirecutter-Style Reviews  
**Estimated Effort:** L (8 hours)

**Description:**  
Build LLM agent that conducts extended 30-40 minute testing sessions and generates comprehensive 13-section deep reviews (1,200-1,800 words) for top 5 Green-rated tools daily.

**Acceptance Criteria:**
1. `review_agent.py` selects top 5 Green-rated tools daily based on:
   - Confidence score (highest first)
   - Category diversity (1-2 per category max)
   - Community interest (Reddit/Twitter engagement)
2. Agent runs extended test session:
   - 30-40 minute timeout (vs 10 min for traffic-light)
   - Tests 5+ use cases (vs 1 in quick test)
   - Runs benchmarks where applicable (speed, accuracy, cost)
   - Compares vs 2-3 competitor tools (manual research or LLM-generated)
3. Agent generates 13-section review (PRD Section 3.2.2):
   1. Quick Take (2 sentences)
   2. What It Does (product description, 100-150 words)
   3. Installation Timeline (step-by-step with timestamps)
   4. Use Cases (5+ real-world scenarios tested)
   5. Benchmarks (performance metrics: speed, accuracy, cost)
   6. Strengths (3-5 bullet points)
   7. Weaknesses (3-5 bullet points)
   8. Gotchas (edge cases, compatibility issues)
   9. Competitor Comparison (vs 2-3 similar tools)
   10. Pricing Analysis (free tier, paid tiers, value assessment)
   11. Who Should Use This (target user persona)
   12. Who Should Skip This (anti-persona)
   13. Verdict (final recommendation, 2-3 sentences)
4. Review word count: 1,200-1,800 words (validated via token count)
5. Review includes: 3-5 screenshots, 1-2 code examples (if applicable)
6. Review stored in `reviews` table with is_published=false
7. Review linked to rating_id (one review per rating)
8. SEO metadata auto-generated: meta title, description, keywords
9. Reading time calculated (avg 200 words/min)
10. Agent tested on 3 real tools: code gen, image gen, data analysis

**Technical Notes:**
- Use GPT-4 Turbo (128K context) for review generation
- Prompt: 13-section framework with examples + tool test log + competitor research
- Extended testing: Re-run Playwright scripts with 40-minute timeout
- Competitor research: LLM searches for "alternatives to [tool]" and summarizes
- Cost per review: ~$0.50-1.00 (5K input tokens, 2K output tokens)
- Storage: Review content stored as JSONB (13 sections as JSON object)
- Quality gate: Word count 1,200-1,800; if outside range, regenerate with adjusted prompt

**Dependencies:**
- 2.4 (Must have traffic-light ratings to select top tools)
- 2.3 (Extended testing uses same Playwright scripts)

**Parallel:** No (sequential after 2.4, but can run 5 reviews in parallel via sub-agents)

---

#### **Story 2.7: Reviews Database Schema**
**ID:** 2.7  
**Title:** Extend Database for Deep Reviews  
**Estimated Effort:** S (2 hours)

**Description:**  
Create `reviews` table in Supabase PostgreSQL to store deep reviews (13-section content, SEO metadata, publication status).

**Acceptance Criteria:**
1. `reviews` table created with fields: id, tool_id, rating_id, title, content (JSONB), word_count, reading_time_minutes, author (default: 'ai_agent'), is_published, published_at, seo_meta (JSONB)
2. Foreign keys: reviews.tool_id → tools.id, reviews.rating_id → ratings.id (CASCADE delete)
3. Indexes: idx_reviews_tool_id, idx_reviews_published, idx_reviews_rating_id
4. RLS policies: Free users see reviews where is_published=true (headline only), Premium users see full content
5. Migration script runs without errors
6. Test data inserted: 5 sample reviews with 13-section JSONB content
7. JSONB structure validated: {quick_take, what_it_does, installation_timeline, use_cases, benchmarks, strengths, weaknesses, gotchas, competitor_comparison, pricing_analysis, who_should_use, who_should_skip, verdict}

**Technical Notes:**
- Refer to architecture.md Section 3.1.4 for exact schema
- Content stored as JSONB for flexibility (allows adding sections later)
- SEO metadata: {title: "...", description: "...", keywords: ["...", "..."]}
- Reading time calculation: word_count / 200 (avg reading speed)
- One review per rating (1:1 relationship)

**Dependencies:**
- 2.2 (Extends existing database schema)

**Parallel:** Yes (can run with 2.1, 2.3)

---

### 3.4 Editorial Workflow Stories (Human Oversight - Day 5)

---

#### **Story 2.8: Admin Review Dashboard**
**ID:** 2.8  
**Title:** Editorial Interface for Rating/Review Approval  
**Estimated Effort:** M (5 hours)

**Description:**  
Build admin dashboard where human editors can review AI-generated ratings and deep reviews, approve/reject/edit content before publication.

**Acceptance Criteria:**
1. Dashboard at `/admin/review` (authenticated, admin-only)
2. Ratings tab shows all pending ratings (is_published=false):
   - Tool name, category, rating (🟢🟡🔴), one-sentence take
   - Test duration, confidence score
   - "View Test Log" link
   - Actions: Approve, Edit, Reject, View Test Log
3. Reviews tab shows all pending deep reviews (is_published=false):
   - Tool name, title, word count, reading time
   - Review preview (first 200 chars)
   - Actions: Approve, Edit (opens editor), Reject
4. Approve action:
   - Sets is_published=true, published_at=NOW()
   - Redirects to ratings/reviews list
5. Reject action:
   - Prompts for reason (free text)
   - Sets tool status to "needs_retest" or "rejected"
   - Logs rejection in database
6. Edit action:
   - Opens in-line editor (textarea for one-sentence take, rich text for reviews)
   - Save updates rating/review
   - Logs edit history (who, when, what changed)
7. Bulk actions: "Approve All" button (requires confirmation)
8. Filter controls: rating (green/yellow/red), category, confidence score >70
9. Pagination: 25 items per page
10. Dashboard tested with 10 mock ratings + 5 mock reviews

**Technical Notes:**
- Use Next.js + React for dashboard (server-side rendering)
- Authentication: Supabase Auth with admin role check
- Rich text editor for reviews: TipTap or Quill (embeds into form)
- Edit history: Store in `rating_edits` table (optional, nice-to-have)
- Mobile-responsive (Tailwind CSS)
- Real-time updates: Supabase Realtime subscription (optional)

**Dependencies:**
- 2.2 (Database schema for ratings)
- 2.7 (Database schema for reviews)
- 2.4 + 2.6 (Must have ratings/reviews to approve)

**Parallel:** Can start UI development after 2.2, 2.7 (mock data)

---

#### **Story 2.9: Review Editor (Rich Text)**
**ID:** 2.9  
**Title:** In-Dashboard Rich Text Editor for Deep Reviews  
**Estimated Effort:** M (4 hours)

**Description:**  
Build rich text editor interface for admins to edit deep review content (13 sections), preview formatted output, and save changes.

**Acceptance Criteria:**
1. Editor opens from admin dashboard ("Edit" button on review)
2. Editor displays 13 section fields (textareas or rich text):
   - Quick Take (plain text, 2 sentences max)
   - What It Does (rich text, 100-200 words)
   - Installation Timeline (list editor: add/remove steps)
   - Use Cases (list editor: 5+ items)
   - Benchmarks (key-value editor: metric name + value)
   - Strengths, Weaknesses, Gotchas (list editors)
   - Competitor Comparison (rich text)
   - Pricing Analysis (rich text)
   - Who Should Use, Who Should Skip (rich text)
   - Verdict (plain text, 2-3 sentences)
3. Preview mode: Renders review as it will appear on frontend
4. Save draft: Saves changes without publishing
5. Publish: Sets is_published=true and redirects to review page
6. Cancel: Discards changes and returns to dashboard
7. Character count shown for each section (live update)
8. Auto-save every 30 seconds (prevents data loss)
9. Version history: Can revert to previous version (optional)
10. Editor tested on 3 mock reviews (edit, save, publish flow)

**Technical Notes:**
- Use TipTap (headless rich text editor for React)
- Persist content as JSONB (13 sections as JSON object)
- Preview: Use same React components as frontend (DRY)
- Auto-save: Debounced save to database (no save button spam)
- Version history: Store previous JSONB in `review_versions` table (optional)

**Dependencies:**
- 2.8 (Admin dashboard must exist)
- 2.7 (Reviews schema)

**Parallel:** Can develop simultaneously with 2.8 (separate components)

---

### 3.5 Integration & Testing Stories (Day 5)

---

#### **Story 2.10: Testing Agent Orchestration**
**ID:** 2.10  
**Title:** Celery Job Queue for Test Execution  
**Estimated Effort:** M (4 hours)

**Description:**  
Build Celery-based job queue that orchestrates the testing pipeline: fetch pending tools, spawn Docker containers, run Playwright tests, invoke rating agent, store results.

**Acceptance Criteria:**
1. Celery task: `run_tool_test(tool_id)` accepts tool_id from database
2. Task workflow:
   - Fetch tool from database (status=pending)
   - Spawn Docker container (Story 2.1)
   - Run Playwright test (Story 2.3)
   - Parse test log JSON
   - Invoke rating agent (Story 2.4)
   - Store rating + test log in database
   - Update tool status to "tested"
3. Task runs in background (async, non-blocking)
4. Task timeout: 15 minutes (10 min test + 5 min overhead)
5. Error handling: If task fails, mark tool as "failed", log error
6. Retry logic: Retry failed tests 1x after 10 minutes
7. Parallelization: Up to 3 tasks running concurrently (3 Docker containers)
8. Task monitoring: Celery Flower dashboard accessible at `/admin/tasks`
9. Task scheduling: Daily cron job at 06:00 UTC queues top 25 priority tools
10. Integration tested: End-to-end test runs 5 tools (3 green, 1 yellow, 1 red expected)

**Technical Notes:**
- Use Celery + Redis (Upstash) for queue backend
- Task signature: `@celery.task(bind=True, max_retries=1)`
- Docker SDK for Python: `docker.from_env().containers.run(...)`
- Celery Beat for scheduling (cron job triggers task enqueue)
- Monitoring: Celery Flower (web UI for task status)
- Concurrency limit: `-c 3` (3 worker processes)

**Dependencies:**
- 2.1 (Docker environment)
- 2.3 (Playwright scripts)
- 2.4 (Rating agent)
- 2.2 (Database schema)

**Parallel:** No (integrates all prior components, must be last)

---

#### **Story 2.11: Deep Review Orchestration**
**ID:** 2.11  
**Title:** Daily Deep Review Generation Pipeline  
**Estimated Effort:** S (3 hours)

**Description:**  
Build Celery task that selects top 5 Green-rated tools daily, spawns deep review generation jobs (Story 2.6), and stores results in database.

**Acceptance Criteria:**
1. Celery task: `generate_daily_reviews()` runs daily at 12:00 UTC
2. Task workflow:
   - Fetch all Green-rated tools from last 24 hours (is_published=false)
   - Sort by: confidence_score DESC, category diversity, community engagement
   - Select top 5 tools
   - For each tool, spawn `generate_deep_review(tool_id)` sub-task
   - Wait for all 5 sub-tasks to complete (parallel execution)
   - Log results (success count, failure count)
3. Sub-task: `generate_deep_review(tool_id)`:
   - Run extended Playwright test (40-minute timeout)
   - Invoke review agent (Story 2.6)
   - Store review in database (is_published=false)
   - Link review to rating_id
4. Error handling: If review generation fails, log error and skip tool
5. Notification: Send Slack alert to admin when reviews are ready for approval
6. Task monitoring: Visible in Celery Flower dashboard
7. Integration tested: End-to-end test generates 3 reviews (code, image, data tools)

**Technical Notes:**
- Use Celery chord for parallel sub-tasks: `chord(subtasks)(callback)`
- Extended Playwright timeout: 40 minutes (vs 10 min for traffic-light)
- Review agent cost: ~$0.50-1.00 per review (GPT-4 Turbo)
- Slack notification: POST to Slack webhook URL
- Fallback: If <5 Green tools available, generate as many as possible (min 3)

**Dependencies:**
- 2.10 (Testing orchestration foundation)
- 2.6 (Review generation agent)
- 2.7 (Reviews database schema)

**Parallel:** Can start after 2.10 (separate Celery task)

---

#### **Story 2.12: End-to-End Testing & Documentation**
**ID:** 2.12  
**Title:** Sprint 2 Integration Tests + Documentation  
**Estimated Effort:** M (4 hours)

**Description:**  
Write comprehensive E2E tests that validate the entire testing pipeline (discovery → testing → rating → review → admin approval) and document Sprint 2 system architecture.

**Acceptance Criteria:**
1. E2E test suite covers:
   - Docker container spawn + test execution + cleanup
   - Playwright test run (mock 5 tools: 3 green, 1 yellow, 1 red)
   - Rating agent assigns correct ratings (90%+ accuracy)
   - Test logs stored correctly in database
   - Deep review generation (mock 2 tools)
   - Admin dashboard displays pending ratings/reviews
   - Approve/reject/edit workflows
   - Celery task orchestration (queue 5 tools, verify completion)
2. Test coverage: 80%+ for new code (stories 2.1-2.11)
3. All tests pass in CI/CD (GitHub Actions or Railway)
4. Performance validated:
   - Traffic-light test: <10 min per tool
   - Deep review: <40 min per tool
   - Parallel capacity: 3 tools simultaneously
5. Documentation written (1,500-2,000 words):
   - Sprint 2 summary
   - Architecture diagram (ASCII) showing testing pipeline
   - Story completion report (12 stories)
   - Technical setup guide (Docker, Playwright, GPT-4 API)
   - Troubleshooting guide (common errors + solutions)
6. README updated with Sprint 2 components
7. QUICKSTART-TESTING.md guide created

**Technical Notes:**
- Use pytest for E2E tests (Python)
- Mock external APIs (OpenAI GPT-4) with recorded responses
- Mock Docker containers for CI/CD (use lightweight test images)
- Performance tests: Measure and log execution times
- Documentation: Markdown format, 2,000 words max

**Dependencies:**
- All stories 2.1-2.11 (integrates entire sprint)

**Parallel:** No (final validation step)

---

## 4. Parallelization Strategy

### Phase 1: Infrastructure (Days 1-2) — Up to 4 parallel stories
**Concurrent:**
- 2.1 (Docker environment) — RALPH-1
- 2.2 (Database schema - ratings) — RALPH-2
- 2.7 (Database schema - reviews) — RALPH-3
- 2.3 (Playwright scripts) — RALPH-4 (starts after 2.1 ready, but can develop locally)

**Critical Path:** 2.1 → 2.3 (Docker required for Playwright testing)

---

### Phase 2: Core Logic (Days 2-3) — Up to 3 parallel stories
**Sequential after Phase 1:**
- 2.4 (Rating agent) — Requires 2.2, 2.3 (RALPH-1)
- 2.5 (Test log pages) — Can start after 2.2 (RALPH-2, parallel with 2.4)

**Concurrent with Phase 2:**
- 2.6 (Deep review agent) — Starts after 2.4 complete (RALPH-1)

---

### Phase 3: Editorial Workflow (Days 4-5) — Up to 3 parallel stories
**Concurrent after 2.2, 2.7:**
- 2.8 (Admin dashboard) — RALPH-1
- 2.9 (Review editor) — RALPH-2 (parallel with 2.8)

---

### Phase 4: Integration (Day 5) — Sequential
**After all components ready:**
- 2.10 (Testing orchestration) — Integrates 2.1, 2.3, 2.4, 2.2
- 2.11 (Deep review orchestration) — After 2.10, integrates 2.6, 2.7
- 2.12 (E2E tests + docs) — After 2.11

---

**Peak Parallel Capacity:** 4 stories (Phase 1)  
**Average Parallel Capacity:** 2-3 stories  
**Critical Path Length:** 7 stories sequential (2.1 → 2.3 → 2.4 → 2.6 → 2.10 → 2.11 → 2.12)

---

## 5. Story Dependencies Graph

```
PHASE 1: INFRASTRUCTURE (Days 1-2)
┌─────────┐  ┌─────────┐  ┌─────────┐
│  2.1    │  │  2.2    │  │  2.7    │
│ Docker  │  │Database │  │Database │
│ Env     │  │(Ratings)│  │(Reviews)│
└────┬────┘  └────┬────┘  └────┬────┘
     │            │            │
     v            │            │
┌─────────┐       │            │
│  2.3    │       │            │
│Playwright│      │            │
│ Scripts │       │            │
└────┬────┘       │            │
     │            │            │
     └────────┬───┴────────────┘
              v
PHASE 2: CORE LOGIC (Days 2-3)
     ┌────────────────┐
     │     2.4        │
     │ Rating Agent   │
     │ (Red/Ylw/Grn) │
     └───┬────────┬───┘
         │        │
         v        v
    ┌─────────┐  ┌─────────┐
    │  2.5    │  │  2.6    │
    │Test Log │  │Deep Rev │
    │  Pages  │  │ Agent   │
    └─────────┘  └────┬────┘
                      │
                      v
PHASE 3: EDITORIAL (Days 4-5)
              ┌────────────┐
              │   2.8      │
              │Admin Dash  │
              └──────┬─────┘
                     │
                     v
              ┌────────────┐
              │   2.9      │
              │Rich Editor │
              └──────┬─────┘
                     │
                     v
PHASE 4: INTEGRATION (Day 5)
              ┌────────────┐
              │   2.10     │
              │Test Orch.  │
              └──────┬─────┘
                     v
              ┌────────────┐
              │   2.11     │
              │Review Orch │
              └──────┬─────┘
                     v
              ┌────────────┐
              │   2.12     │
              │ E2E Tests  │
              └────────────┘

CRITICAL PATH: 2.1 → 2.3 → 2.4 → 2.6 → 2.10 → 2.11 → 2.12 (7 stories)
PARALLELIZABLE: 2.2, 2.7 (anytime), 2.5 (after 2.2), 2.8/2.9 (after 2.2+2.7)
```

---

## 6. Technical Setup

### 6.1 Required Services

**Infrastructure:**
- **Railway** (Docker hosting, 3-10 containers for parallel testing)
- **Supabase** (PostgreSQL for ratings/reviews/test_logs tables)
- **Upstash Redis** (Celery task queue backend)
- **Vercel** (Next.js frontend for admin dashboard)

**APIs:**
- **OpenAI GPT-4 Turbo** (rating + review generation, API key required)
  - Endpoint: `https://api.openai.com/v1/chat/completions`
  - Model: `gpt-4-turbo-2024-04-09`
  - Cost: ~$0.05 per rating, ~$0.75 per deep review
- **Supabase Storage** (screenshot storage, S3-compatible)

**Development Tools:**
- **Docker** (local testing of containerized environment)
- **Playwright** (browser automation, pre-installed in Docker image)
- **Celery + Redis** (job orchestration)

### 6.2 Environment Variables

```bash
# OpenAI
OPENAI_API_KEY=sk-...

# Supabase
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_SERVICE_KEY=eyJ...
SUPABASE_ANON_KEY=eyJ...

# Redis (Upstash)
REDIS_URL=rediss://default:...@xxx.upstash.io:6379

# Docker
DOCKER_HOST=unix:///var/run/docker.sock

# Railway
RAILWAY_SERVICE_NAME=testing-agent

# Slack (optional, for admin notifications)
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/...
```

### 6.3 Docker Image

**Base Image:** `mcr.microsoft.com/playwright/python:v1.40.0-jammy`

**Dockerfile:**
```dockerfile
FROM mcr.microsoft.com/playwright/python:v1.40.0-jammy

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install -r requirements.txt

# Install Playwright browsers
RUN playwright install chromium

# Copy test scripts
COPY test_runner.py .
COPY rating_agent.py .

# Run test
CMD ["python", "test_runner.py"]
```

### 6.4 Database Migrations

**Run migrations:**
```bash
cd supabase/migrations
supabase db push
```

**Migrations required:**
- `002_create_ratings_table.sql` (Story 2.2)
- `003_create_test_logs_table.sql` (Story 2.2)
- `004_create_reviews_table.sql` (Story 2.7)

### 6.5 Celery Configuration

**Start Celery worker:**
```bash
celery -A app.celery worker --loglevel=info -c 3
```

**Start Celery Beat (scheduler):**
```bash
celery -A app.celery beat --loglevel=info
```

**Celery config (`celeryconfig.py`):**
```python
broker_url = os.getenv("REDIS_URL")
result_backend = os.getenv("REDIS_URL")
task_serializer = 'json'
accept_content = ['json']
timezone = 'UTC'
enable_utc = True

# Task routes
task_routes = {
    'app.tasks.run_tool_test': {'queue': 'testing'},
    'app.tasks.generate_deep_review': {'queue': 'reviews'}
}
```

---

## 7. Definition of Done

**Sprint 2 is COMPLETE when:**

✅ **All 12 stories completed** (100% acceptance criteria met)  
✅ **All E2E tests passing** (80%+ code coverage)  
✅ **Docker containers working** (spawn, test, cleanup in <15 min)  
✅ **Traffic-light ratings accurate** (90%+ correct on test set)  
✅ **Deep reviews generated** (1,200-1,800 words, 13 sections)  
✅ **Admin dashboard functional** (approve/reject/edit workflows)  
✅ **Test logs publicly accessible** (transparency requirement)  
✅ **Celery orchestration running** (daily automated pipeline)  
✅ **Documentation complete** (1,500-2,000 words system guide)  
✅ **Production deployment successful** (Railway + Supabase)  
✅ **20-30 tools tested in production** (validation run)  
✅ **5 deep reviews generated** (validation run)

---

## 8. Sprint Risks

### Risk 1: Docker Resource Limits 🔴 HIGH
**Issue:** Railway free tier limits containers to 2GB RAM, 2 vCPU — may not be enough for complex web apps (Chrome + Playwright can use 1.5GB+).

**Likelihood:** Medium (60% chance of hitting limits)  
**Impact:** High (failed tests → no ratings → empty newsletter)

**Mitigation:**
- Set hard timeout: 10 minutes per test (fail fast)
- Monitor container memory usage (alert if >90%)
- Upgrade to Railway Pro ($20/mo) if needed (4GB RAM, 4 vCPU)
- Implement graceful degradation: Mark untestable tools as "complex_setup" instead of failing
- Test 5 real tools in Docker before Sprint 2 completion

---

### Risk 2: LLM Rating Accuracy 🟡 MEDIUM
**Issue:** GPT-4 may assign incorrect ratings (e.g., rate broken tool as Green) due to hallucination or misinterpretation.

**Likelihood:** Medium (30% error rate without tuning)  
**Impact:** High (incorrect ratings → user distrust → product failure)

**Mitigation:**
- Human-in-the-loop: Admin reviews all ratings before publish (Story 2.8)
- Confidence scoring: Flag ratings <70 confidence for manual review
- Test on 50 real tools before launch (measure accuracy)
- Prompt engineering: Include 3 examples per rating tier (few-shot learning)
- User feedback: "Flag incorrect rating" button (post-MVP)

---

### Risk 3: Playwright Test Fragility 🟡 MEDIUM
**Issue:** Web apps have diverse UIs — Playwright scripts may fail on unconventional layouts (e.g., no signup button, custom auth flows).

**Likelihood:** High (40% of tools have non-standard flows)  
**Impact:** Medium (failed tests, but recoverable via manual review)

**Mitigation:**
- Graceful error handling: Try 3 signup strategies (button text, URL pattern, LLM detection)
- LLM-assisted DOM navigation: Use GPT-4V to identify buttons/forms from screenshots
- Timeout quickly: 10-second per-action timeout (don't wait forever)
- Manual fallback: If test fails, mark as "needs_manual_review"
- Iteratively improve scripts based on failure patterns (collect error logs)

---

### Risk 4: OpenAI API Cost Overrun 💰 MEDIUM
**Issue:** GPT-4 Turbo costs $0.05 per rating + $0.75 per review. At 30 ratings + 5 reviews/day, that's $5.25/day = $157.50/month. If volume increases, costs escalate.

**Likelihood:** Low (costs predictable at current volume)  
**Impact:** Medium (budget constraint, but manageable)

**Mitigation:**
- Token optimization: Truncate test logs >10K tokens (keep errors + first/last steps)
- Cache common responses: If tool tested before, reuse rating (skip LLM call)
- Use cheaper model for ratings: Try GPT-4o-mini ($0.01 per call) for traffic-light ratings
- Monitor spend: Set OpenAI billing alert at $200/month
- Alternative: Test Claude Sonnet 3.5 ($0.03 per call, cheaper)

---

### Risk 5: Admin Review Bottleneck 👤 MEDIUM
**Issue:** If human editor must review 30 ratings + 5 deep reviews daily (1-2 hours), this becomes unsustainable at scale (100+ tools/day Year 2).

**Likelihood:** High (will hit this by Month 6)  
**Impact:** Medium (delays publication, but quality maintained)

**Mitigation:**
- Auto-approve high-confidence ratings: If confidence >90%, skip human review (pilot in Month 3)
- Sampling: Review 20% of ratings randomly (spot-checks)
- Community moderation: Let premium users flag incorrect ratings (crowdsourced QA)
- Hire editor: Budget for part-time editor ($1,000/month) by Month 6
- Improve LLM accuracy: Better prompts → fewer errors → less review time

---

### Risk 6: Celery Job Queue Failures 🔧 LOW
**Issue:** Celery worker crashes, Redis connection drops, or tasks get stuck in queue.

**Likelihood:** Low (Celery is mature, but infrastructure issues happen)  
**Impact:** Medium (delayed testing, but recoverable)

**Mitigation:**
- Health checks: Monitor Celery worker heartbeat (alert if down >5 min)
- Retry logic: Auto-retry failed tasks 1x after 10 minutes
- Dead letter queue: Move permanently failed tasks to separate queue for manual review
- Monitoring: Celery Flower dashboard (visualize task status)
- Backup: Manual task trigger via admin dashboard ("Re-test this tool" button)

---

## 9. Success Metrics

**Sprint 2 is successful if:**

✅ **Testing throughput:** 20-30 tools tested/day (10-15 min each, 3 parallel)  
✅ **Rating accuracy:** 90%+ correct ratings (validated on 50 test tools)  
✅ **Deep review quality:** 1,200-1,800 words, 13 sections, <5% errors  
✅ **Admin review time:** <90 minutes/day (review 30 ratings + 5 reviews)  
✅ **Test log transparency:** 100% of ratings have public test logs  
✅ **Container success rate:** >95% (no more than 1 Docker failure per 20 tests)  
✅ **LLM cost:** <$200/month for OpenAI API (within budget)  
✅ **Documentation:** 1,500-2,000 word system guide + QUICKSTART  

---

## 10. Next Steps (Post-Sprint 2)

**Sprint 3 Scope (Epic 3 - Newsletter Delivery):**
- Email composition (free + premium tiers)
- Resend integration (deliverability, tracking)
- Subscription management (double opt-in, unsubscribe)
- Scheduled sending (6 AM premium, 7 AM free)

**Sprint 4 Scope (Epic 4 - Web Archive):**
- Tool archive page (search, filters, pagination)
- Individual tool pages (SEO optimized)
- Premium paywall (deep review access control)
- Export functionality (Markdown, Notion, JSON)

**Launch Checklist:**
- Sprints 1-6 complete (12 weeks)
- 20 tools tested + rated (validation data)
- 5 deep reviews published (content seeded)
- Email deliverability >95%
- Admin trained on dashboard workflows

---

## Sprint 2 Summary

**Sprint 2 delivers the core intelligence layer of AI Weekly:** Automated Docker-based tool testing, LLM-powered traffic-light ratings (🟢🟡🔴), Wirecutter-level deep reviews (1,500 words, 13 sections), transparent test logs, and human editorial oversight. The pipeline processes 20-30 tools daily, generates 5 deep reviews, and publishes curated content with 90%+ accuracy — all orchestrated via Celery job queues and monitored via admin dashboard.

**12 stories, 38 points, 5 days, up to 4 parallel agents.**

---

**Sprint 2 plan complete. Ready for execution.**
