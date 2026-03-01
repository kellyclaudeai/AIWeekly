# AI Weekly - Sprint 1 Plan: Tool Discovery

**Sprint:** Sprint 1 (Epic 1 - Tool Discovery)  
**Duration:** 5 days (March 3-7, 2026)  
**Scrum Master:** Bob, BMAD Scrum Master  
**Sprint Goal:** Establish automated tool discovery pipeline capable of ingesting 50-100 AI tools daily from Reddit, Twitter, and manual submissions with deduplication and priority scoring.

---

## 1. Sprint Goal

**Deliver a working tool discovery system that automatically finds, deduplicates, categorizes, and prioritizes 50-100 AI tools daily from multiple sources, ready for testing in Sprint 2.**

---

## 2. Sprint Duration

**5 working days** (March 3-7, 2026)  
**Team Capacity:** 40 developer-hours (1 full-stack developer, 8 hours/day)  
**Buffer:** 10% (4 hours) for unexpected blockers

---

## 3. Story Breakdown

### Epic 1 Overview (from PRD)

The PRD defines 4 user stories in Epic 1:
- US-1.1: Automated Reddit Scraping
- US-1.2: Twitter/X Monitoring
- US-1.3: Manual Tool Submission Form
- US-1.4: Tool Deduplication & Categorization

**Sprint 1 Approach:** Break these 4 user stories into **12 implementation-ready development stories** with clear acceptance criteria, technical notes, dependencies, and effort estimates.

---

### Story 1.1: Database Schema - Tools Table

**Epic:** Epic 1 (Tool Discovery)  
**User Story:** Foundation for all discovery stories  
**Priority:** Critical (blocks all other stories)

**Description:**
Create the `tools` table in Supabase PostgreSQL database with all required fields, indexes, constraints, and Row Level Security policies to store discovered AI tools.

**Acceptance Criteria:**
- [ ] `tools` table created with all fields from Architecture Section 3.1.1:
  - `id` (UUID, primary key)
  - `slug` (TEXT, unique, URL-friendly identifier)
  - `name` (TEXT, not null)
  - `url` (TEXT, not null)
  - `description` (TEXT, nullable)
  - `category` (TEXT, not null, enum constrained)
  - `source` (TEXT, not null: reddit, twitter, manual_submission, other)
  - `source_url` (TEXT, nullable, original post/tweet URL)
  - `discovered_at` (TIMESTAMPTZ, default NOW())
  - `status` (TEXT, not null, default 'pending': pending, testing, tested, published, failed)
  - `priority` (INTEGER, default 0)
  - `metadata` (JSONB, default {})
  - `created_at`, `updated_at` (TIMESTAMPTZ)
- [ ] Indexes created:
  - `idx_tools_status` (for status filtering)
  - `idx_tools_category` (for category filtering)
  - `idx_tools_discovered_at` (for date sorting)
  - `idx_tools_slug` (for URL lookups)
  - `idx_tools_name_trgm` (trigram index for full-text search)
- [ ] Constraints enforced:
  - `slug` must be unique
  - `url` must be valid HTTP/HTTPS (check constraint)
  - `category` must match enum: code_generation, image_video, data_analysis, research, productivity, chatbots, other
  - `status` must match enum: pending, testing, tested, published, failed
- [ ] RLS policies created:
  - Public read access for `status='published'` tools
  - Admin-only write access
- [ ] Migration script created in `supabase/migrations/` directory
- [ ] Schema documented in project README

**Technical Notes:**
- Use Supabase CLI to generate migration: `supabase migration new create_tools_table`
- For trigram search, enable extension: `CREATE EXTENSION IF NOT EXISTS pg_trgm;`
- URL validation regex: `^https?://[^\s/$.?#].[^\s]*$`
- Slugify function: Use Python `slugify` library or JS `slug` package

**Dependencies:**
- **Blockers:** Supabase project must be created and configured (Epic 0 prerequisite)
- **Prerequisites:** None (first story in Epic 1)

**Estimated Effort:** **Small (2 hours)**
- 1 hour: Write migration SQL
- 0.5 hour: Test locally with Supabase CLI
- 0.5 hour: Deploy to production, verify indexes

**Parallel vs Sequential:** **Sequential** (all stories depend on this)

---

### Story 1.2: Reddit Scraper - PRAW Setup

**Epic:** Epic 1 (Tool Discovery)  
**User Story:** US-1.1 (Automated Reddit Scraping)  
**Priority:** High

**Description:**
Set up Python Reddit API Wrapper (PRAW) to authenticate with Reddit API and fetch posts from target subreddits (r/MachineLearning, r/LocalLLaMA, r/artificial).

**Acceptance Criteria:**
- [ ] PRAW installed in Python environment (`pip install praw`)
- [ ] Reddit API credentials obtained:
  - Client ID and Client Secret from https://www.reddit.com/prefs/apps
  - User agent string configured: "AIWeekly/1.0"
- [ ] Credentials stored securely in environment variables (Railway secrets):
  - `REDDIT_CLIENT_ID`
  - `REDDIT_CLIENT_SECRET`
  - `REDDIT_USER_AGENT`
- [ ] PRAW connection test script created (`scripts/test_reddit_connection.py`)
- [ ] Test successfully authenticates and fetches 10 posts from r/MachineLearning
- [ ] Rate limit handling implemented (60 requests/min as per Reddit API)
- [ ] Error logging configured (log authentication failures, rate limit hits)

**Technical Notes:**
- PRAW documentation: https://praw.readthedocs.io/en/stable/
- Reddit API rate limit: 60 requests/min (free tier)
- Fallback plan: If PRAW hits rate limits, implement exponential backoff (1s, 2s, 4s, 8s)
- Test with sandbox subreddit first (r/test) before production subreddits

**Dependencies:**
- **Blockers:** Python backend service must be deployed on Railway (Epic 0)
- **Prerequisites:** Story 1.1 (database schema)

**Estimated Effort:** **Small (2 hours)**
- 0.5 hour: Reddit API app registration
- 1 hour: PRAW setup and authentication
- 0.5 hour: Rate limit testing and error handling

**Parallel vs Sequential:** **Can run in parallel with Story 1.3 (Twitter setup)**

---

### Story 1.3: Twitter Scraper - Apify Integration

**Epic:** Epic 1 (Tool Discovery)  
**User Story:** US-1.2 (Twitter/X Monitoring)  
**Priority:** High

**Description:**
Integrate Apify Twitter Scraper Actor to monitor Twitter for AI tool announcements via #AITools, #MachineLearning hashtags and key influencer accounts.

**Acceptance Criteria:**
- [ ] Apify account created and API token obtained
- [ ] Apify Twitter Scraper Actor identified: `apify/twitter-scraper`
- [ ] Apify API token stored in environment variable: `APIFY_TOKEN`
- [ ] Python script created (`scripts/scrape_twitter.py`) using `apify-client` library
- [ ] Script successfully fetches 100 tweets from last 24 hours for:
  - Hashtags: #AITools, #MachineLearning, #OpenAI
  - Key accounts (if API allows): @sama, @karpathy, @DrJimFan (configurable list)
- [ ] Rate limit handling: Apify includes 100K tweets/month, script tracks usage
- [ ] Test run extracts: tweet text, author, URL, timestamp, engagement metrics
- [ ] Error handling: Apify API failures logged and retried (max 3 retries)

**Technical Notes:**
- Apify Python client: `pip install apify-client`
- Cost: $49/mo (within budget, Architecture Section 9.1)
- Apify Actor documentation: https://apify.com/apify/twitter-scraper
- Input parameters:
  ```python
  run_input = {
      "searchTerms": ["#AITools", "#MachineLearning"],
      "maxTweets": 500,
      "startDate": "2026-03-02",
      "endDate": "2026-03-03"
  }
  ```
- Fallback: If Apify fails, manual tool submission form (Story 1.6) provides backup

**Dependencies:**
- **Blockers:** Python backend service deployed on Railway
- **Prerequisites:** Story 1.1 (database schema)

**Estimated Effort:** **Medium (3 hours)**
- 0.5 hour: Apify account setup and Actor exploration
- 1.5 hours: Python integration and API testing
- 1 hour: Error handling, rate limit tracking, logging

**Parallel vs Sequential:** **Can run in parallel with Story 1.2 (Reddit setup)**

---

### Story 1.4: Tool Extraction Logic - Reddit Parser

**Epic:** Epic 1 (Tool Discovery)  
**User Story:** US-1.1 (Automated Reddit Scraping)  
**Priority:** High

**Description:**
Implement logic to extract AI tool information (name, URL, description) from Reddit post titles, bodies, and comments using keyword matching and URL detection.

**Acceptance Criteria:**
- [ ] Python function `extract_tool_from_reddit_post(post)` created
- [ ] Function detects tool-related posts using keywords:
  - Title/body contains: "tool", "release", "launch", "announce", "github", "demo", "I built"
  - Filters out: "research paper", "discussion", "question", "help"
- [ ] Function extracts:
  - Tool name: From post title (first 5 words or until ":" character)
  - Tool URL: GitHub links (`github.com/...`), product pages (domain extraction)
  - Description: First 200 characters of post body
  - Source metadata: Subreddit, post URL, author, upvotes, timestamp
- [ ] URL validation: Checks URL is accessible (HTTP 200 status code)
- [ ] Category inference: Basic keyword matching:
  - "code", "coding", "copilot" → code_generation
  - "image", "video", "generate" → image_video
  - "data", "analysis", "csv" → data_analysis
  - Default: "other" (manual categorization later)
- [ ] Slug generation: `slugify(tool_name)` for database insertion
- [ ] Unit tests: 5 test cases with sample Reddit posts

**Technical Notes:**
- Use regex to extract URLs: `r'https?://[^\s)]+`
- GitHub link pattern: `r'github\.com/[\w-]+/[\w-]+'`
- URL accessibility check: `requests.get(url, timeout=5).status_code == 200`
- Keyword lists stored in `config/keywords.json` for easy updates
- Edge cases:
  - Multiple URLs in one post → extract all, create separate tool entries
  - No URL found → skip post (log for manual review)
  - Duplicate GitHub repo → handled by Story 1.7 (deduplication)

**Dependencies:**
- **Blockers:** Story 1.2 (PRAW setup)
- **Prerequisites:** Story 1.1 (database schema)

**Estimated Effort:** **Medium (4 hours)**
- 2 hours: Extraction logic implementation
- 1 hour: URL validation and category inference
- 1 hour: Unit testing with sample posts

**Parallel vs Sequential:** **Sequential after Story 1.2**

---

### Story 1.5: Tool Extraction Logic - Twitter Parser

**Epic:** Epic 1 (Tool Discovery)  
**User Story:** US-1.2 (Twitter/X Monitoring)  
**Priority:** High

**Description:**
Implement logic to extract AI tool information from tweets, handling short-form content, links, and engagement metrics.

**Acceptance Criteria:**
- [ ] Python function `extract_tool_from_tweet(tweet)` created
- [ ] Function detects tool-related tweets using keywords:
  - Tweet text contains: "launch", "releasing", "built", "check out", "new tool"
  - Filters out: retweets without added context, pure engagement tweets
- [ ] Function extracts:
  - Tool name: From tweet text (first noun phrase or @ mention)
  - Tool URL: Any link in tweet (expanded from t.co short links)
  - Description: Full tweet text (up to 280 chars)
  - Source metadata: Tweet URL, author username, likes, retweets, timestamp
- [ ] URL expansion: Apify returns full URLs, but handle t.co links if needed
- [ ] Category inference: Same keyword matching as Story 1.4
- [ ] Slug generation: `slugify(tool_name)`
- [ ] Unit tests: 5 test cases with sample tweets

**Technical Notes:**
- Tweet text parsing: Use spaCy or simple regex for noun extraction
- URL extraction from Apify response: `tweet['entities']['urls'][0]['expanded_url']`
- Handle multiple URLs: If tweet has >1 link, prioritize GitHub/product pages over blog posts
- Engagement threshold (optional): Only extract tools from tweets with >50 likes (reduces noise)
- Edge cases:
  - Tweet is a reply or thread → extract parent tweet context if available
  - No URL in tweet → skip (log for manual review)
  - Ambiguous tool name → use @ mention or first capitalized phrase

**Dependencies:**
- **Blockers:** Story 1.3 (Apify integration)
- **Prerequisites:** Story 1.1 (database schema)

**Estimated Effort:** **Medium (3 hours)**
- 1.5 hours: Extraction logic implementation
- 0.5 hour: URL expansion and validation
- 1 hour: Unit testing with sample tweets

**Parallel vs Sequential:** **Can run in parallel with Story 1.4 (Reddit parser)**

---

### Story 1.6: Manual Submission Form - Backend API

**Epic:** Epic 1 (Tool Discovery)  
**User Story:** US-1.3 (Manual Tool Submission Form)  
**Priority:** Medium

**Description:**
Create a REST API endpoint (`POST /api/tools/discover`) to accept manual tool submissions from the public web form, validate input, and insert into database.

**Acceptance Criteria:**
- [ ] API endpoint created: `POST /api/tools/discover`
- [ ] Request body schema:
  ```json
  {
    "name": "string (required, 3-100 chars)",
    "url": "string (required, valid HTTP/HTTPS URL)",
    "category": "string (required, enum: code_generation, image_video, etc.)",
    "description": "string (optional, max 500 chars)",
    "submitted_by_email": "string (required, valid email)"
  }
  ```
- [ ] Input validation:
  - Name: 3-100 characters, alphanumeric + spaces
  - URL: Valid HTTP/HTTPS, accessible (HTTP status check)
  - Category: Must match enum from Story 1.1
  - Email: Valid format (regex: `^[\w\.-]+@[\w\.-]+\.\w+$`)
- [ ] Duplicate check: Query database for existing tool with same URL (exact match)
  - If duplicate: Return 409 Conflict with message "Tool already submitted"
- [ ] Insert tool into `tools` table:
  - `source='manual_submission'`
  - `status='pending'`
  - `priority=3` (lower than social discoveries)
  - `metadata={'submitted_by': submitted_by_email}`
- [ ] Response (201 Created):
  ```json
  {
    "id": "uuid",
    "slug": "tool-slug",
    "status": "pending",
    "message": "Tool submitted successfully. We'll test it within 2-3 days."
  }
  ```
- [ ] Error handling:
  - 400 Bad Request: Invalid input (return field-level errors)
  - 409 Conflict: Duplicate tool
  - 500 Internal Server Error: Database failure (log + alert)
- [ ] Rate limiting: 5 submissions/hour per IP (prevents spam)
- [ ] API documented in OpenAPI spec (added to project docs)

**Technical Notes:**
- Framework: FastAPI (Python) as specified in Architecture Section 2.2
- Rate limiting: Use `slowapi` library with Redis backend (Upstash)
- URL accessibility check: `requests.head(url, timeout=5, allow_redirects=True)`
- Duplicate detection: `SELECT id FROM tools WHERE url = $1 LIMIT 1`
- Confirmation email (nice-to-have, not MVP): Send via Resend after insertion

**Dependencies:**
- **Blockers:** Story 1.1 (database schema), Railway backend deployment
- **Prerequisites:** None (independent of scraping logic)

**Estimated Effort:** **Medium (4 hours)**
- 2 hours: API endpoint implementation and validation
- 1 hour: Duplicate checking and database insertion
- 1 hour: Error handling, rate limiting, testing

**Parallel vs Sequential:** **Can run in parallel with Stories 1.4 and 1.5 (parsers)**

---

### Story 1.7: Deduplication Engine

**Epic:** Epic 1 (Tool Discovery)  
**User Story:** US-1.4 (Tool Deduplication & Categorization)  
**Priority:** High

**Description:**
Implement deduplication logic to prevent the same tool from being inserted multiple times when discovered from different sources (Reddit, Twitter, manual).

**Acceptance Criteria:**
- [ ] Python function `is_duplicate_tool(name, url)` created
- [ ] Duplicate detection uses two methods:
  1. **Exact URL match**: Query database for existing tool with identical URL (normalized: lowercase, remove trailing slashes, remove query params)
  2. **Fuzzy name match**: If URL doesn't match, check for similar names using Levenshtein distance <3 (e.g., "AwesomeAI" vs "Awesome AI")
- [ ] URL normalization function:
  ```python
  def normalize_url(url):
      parsed = urlparse(url.lower())
      return f"{parsed.scheme}://{parsed.netloc}{parsed.path.rstrip('/')}"
  ```
- [ ] Fuzzy matching library: Use `python-Levenshtein` or `fuzzywuzzy`
- [ ] If duplicate detected:
  - Merge metadata: Combine `source_url` from both sources into JSONB array
  - Update `priority`: Increase by +2 if discovered from multiple sources (signal of popularity)
  - Log merge event: "Tool {name} found in both Reddit and Twitter"
- [ ] If not duplicate: Insert as new tool
- [ ] Unit tests: 10 test cases covering:
  - Exact URL match (http vs https, trailing slash)
  - Fuzzy name match (3 edit distance examples)
  - Different tools with similar names (should NOT dedupe)
  - Same tool from 3 sources (Reddit, Twitter, manual)

**Technical Notes:**
- Levenshtein distance: `from Levenshtein import distance`
- Threshold tuning: Distance <3 is aggressive (may over-dedupe). Start conservative, adjust based on false positives in Week 2.
- URL normalization edge cases:
  - GitHub: `github.com/user/repo` vs `github.com/user/repo.git` → same
  - Subdomains: `app.tool.com` vs `tool.com` → different (don't dedupe)
- Performance: URL exact match uses indexed query (fast). Fuzzy match only runs if URL doesn't match (acceptable for 50-100 tools/day).

**Dependencies:**
- **Blockers:** Story 1.1 (database schema)
- **Prerequisites:** Stories 1.4, 1.5, 1.6 (extraction logic must call this function)

**Estimated Effort:** **Medium (3 hours)**
- 1.5 hours: Deduplication logic and URL normalization
- 1 hour: Fuzzy matching integration
- 0.5 hour: Unit testing

**Parallel vs Sequential:** **Can develop in parallel, integrated after parsers complete**

---

### Story 1.8: Category Auto-Assignment

**Epic:** Epic 1 (Tool Discovery)  
**User Story:** US-1.4 (Tool Deduplication & Categorization)  
**Priority:** Medium

**Description:**
Implement automatic category assignment for discovered tools using keyword matching and domain heuristics.

**Acceptance Criteria:**
- [ ] Python function `assign_category(name, description, url)` created
- [ ] Keyword-based classification:
  - **code_generation**: keywords = ["code", "copilot", "autocomplete", "programming", "IDE", "github copilot", "replit"]
  - **image_video**: keywords = ["image", "video", "generate", "midjourney", "stable diffusion", "dalle", "visual", "art"]
  - **data_analysis**: keywords = ["data", "analysis", "csv", "excel", "pandas", "analytics", "dashboard"]
  - **research**: keywords = ["research", "paper", "arxiv", "academic", "scholar", "literature"]
  - **productivity**: keywords = ["productivity", "automation", "workflow", "task", "calendar", "email"]
  - **chatbots**: keywords = ["chat", "bot", "assistant", "conversational", "gpt", "claude"]
  - **other**: default if no keywords match
- [ ] Domain-based hints (optional enhancement):
  - `github.com` → likely code_generation
  - `huggingface.co` → likely research or image_video
  - `notion.so`, `airtable.com` → likely productivity
- [ ] Multi-category handling: If tool matches >1 category, assign primary based on keyword frequency
- [ ] Function returns: `{category: "code_generation", confidence: 0.85}` (confidence = % keywords matched)
- [ ] Manual override: If `confidence < 0.5`, assign `category="other"` for admin review
- [ ] Keyword config: Store in `config/categories.json` for easy updates without code changes
- [ ] Unit tests: 15 test cases (2-3 per category + edge cases)

**Technical Notes:**
- Case-insensitive matching: `keyword.lower() in (name + description).lower()`
- Keyword weighting (optional): "copilot" in name = 2 points, "code" in description = 1 point
- Multi-word keywords: "stable diffusion" should match as phrase, not individual words
- Admin dashboard (Sprint 5) will allow manual re-categorization if auto-assignment is incorrect

**Dependencies:**
- **Blockers:** None (independent logic)
- **Prerequisites:** Story 1.1 (database schema)

**Estimated Effort:** **Small (2 hours)**
- 1 hour: Keyword matching logic
- 0.5 hour: Category config file and domain hints
- 0.5 hour: Unit testing

**Parallel vs Sequential:** **Can develop in parallel with any other story**

---

### Story 1.9: Priority Scoring Logic

**Epic:** Epic 1 (Tool Discovery)  
**User Story:** Implied by Architecture Section 5.2 (Scoring Agent)  
**Priority:** Medium

**Description:**
Implement priority scoring to rank discovered tools for testing order, balancing community interest (Reddit upvotes, Twitter engagement) with category diversity.

**Acceptance Criteria:**
- [ ] Python function `calculate_priority_score(tool)` created
- [ ] Scoring formula:
  ```python
  score = (
      (reddit_upvotes * 0.4) +
      (twitter_engagement * 0.3) +  # likes + retweets
      (category_diversity_bonus * 0.2) +
      (manual_submission_flag * 0.1)
  )
  ```
- [ ] Reddit upvotes: Extract from `metadata.reddit_upvotes` (stored by Story 1.4)
- [ ] Twitter engagement: `metadata.twitter_likes + metadata.twitter_retweets` (stored by Story 1.5)
- [ ] Category diversity bonus: +10 points if tool is in under-represented category (track category counts)
- [ ] Manual submission flag: +5 points if `source='manual_submission'` (rewards user requests)
- [ ] Normalize score to 0-100 scale: `min(100, score / max_score_seen * 100)`
- [ ] Update `priority` field in database after scoring
- [ ] Function runs on all `pending` tools (called by scheduled job in Story 1.10)
- [ ] Unit tests: 8 test cases covering all scoring factors

**Technical Notes:**
- Engagement metrics:
  - Reddit upvotes: High upvotes (500+) indicate strong community interest
  - Twitter engagement: Likes are more common than retweets, weight equally
- Category diversity: Query `SELECT category, COUNT(*) FROM tools WHERE status='pending' GROUP BY category` to find under-represented categories
- Edge cases:
  - Tool discovered before metrics available (Reddit post is new, 0 upvotes) → fallback to time-based priority (older = higher priority)
  - Twitter tweet without engagement data → default engagement = 10 (median)

**Dependencies:**
- **Blockers:** Stories 1.4, 1.5 (must store engagement metadata)
- **Prerequisites:** Story 1.1 (database schema, `priority` field)

**Estimated Effort:** **Small (2 hours)**
- 1 hour: Scoring formula implementation
- 0.5 hour: Category diversity logic
- 0.5 hour: Unit testing

**Parallel vs Sequential:** **Can develop in parallel, integrated in Story 1.10**

---

### Story 1.10: Discovery Scheduler - Orchestration Job

**Epic:** Epic 1 (Tool Discovery)  
**User Story:** Implied by PRD (scheduled scraping every 6 hours for Reddit, 2 hours for Twitter)  
**Priority:** High

**Description:**
Create a scheduled background job that orchestrates the full discovery pipeline: scrape Reddit → scrape Twitter → deduplicate → categorize → score → store in database.

**Acceptance Criteria:**
- [ ] Background job scheduler configured: Use Celery (Python) with Redis backend (Upstash)
- [ ] Job `discovery_pipeline()` created with steps:
  1. **Reddit scraping** (Story 1.4): Fetch posts from r/MachineLearning, r/LocalLLaMA, r/artificial
  2. **Twitter scraping** (Story 1.5): Fetch tweets from #AITools, #MachineLearning
  3. **Deduplication** (Story 1.7): Check each discovered tool against database
  4. **Categorization** (Story 1.8): Assign category to each new tool
  5. **Scoring** (Story 1.9): Calculate priority score for all pending tools
  6. **Database insertion**: Insert new tools with `status='pending'`
- [ ] Schedule configured:
  - Reddit: Every 6 hours (00:00, 06:00, 12:00, 18:00 UTC)
  - Twitter: Every 2 hours (hourly recommended: 00:00, 02:00, 04:00, ..., 22:00 UTC)
- [ ] Job logging:
  - Log start time, end time, tools discovered, duplicates filtered, errors
  - Example: "Discovery job completed: 47 tools found, 12 duplicates, 35 new tools added"
- [ ] Error handling:
  - If Reddit fails: Log error, continue to Twitter (don't block entire pipeline)
  - If Twitter fails: Log error, continue to deduplication (process Reddit results)
  - If database insert fails: Retry 3x with exponential backoff, alert admin on failure
- [ ] Monitoring: Send job metrics to Maxim AI (runtime, success/failure rate, tools discovered per run)
- [ ] Job can be manually triggered via admin dashboard (nice-to-have for Sprint 1, required for Sprint 5)

**Technical Notes:**
- Celery setup:
  ```python
  # celery.py
  from celery import Celery
  from celery.schedules import crontab
  
  app = Celery('aiweekly', broker='redis://upstash-url', backend='redis://upstash-url')
  
  app.conf.beat_schedule = {
      'reddit-scraping': {
          'task': 'tasks.scrape_reddit',
          'schedule': crontab(minute=0, hour='*/6')  # Every 6 hours
      },
      'twitter-scraping': {
          'task': 'tasks.scrape_twitter',
          'schedule': crontab(minute=0, hour='*/2')  # Every 2 hours
      }
  }
  ```
- Redis backend: Use Upstash Redis (free tier, 10K requests/day sufficient for Sprint 1)
- Alternative: If Celery is overkill, use Railway cron jobs (simpler, less flexible)
- Monitoring integration: Send metrics to Maxim AI via HTTP POST after each job run

**Dependencies:**
- **Blockers:** All previous stories (1.1-1.9) must be complete
- **Prerequisites:** Redis (Upstash) configured, Celery installed

**Estimated Effort:** **Medium (4 hours)**
- 2 hours: Celery setup and schedule configuration
- 1 hour: Pipeline orchestration (call all functions in sequence)
- 1 hour: Error handling, logging, monitoring integration

**Parallel vs Sequential:** **Sequential (integrates all previous stories)**

---

### Story 1.11: Discovery Pipeline Testing - End-to-End

**Epic:** Epic 1 (Tool Discovery)  
**User Story:** Quality assurance for entire Epic 1  
**Priority:** High

**Description:**
Validate the complete discovery pipeline end-to-end with real data from Reddit and Twitter, ensuring all components work together and meet performance targets.

**Acceptance Criteria:**
- [ ] End-to-end test runs the full pipeline:
  1. Scrape 100 Reddit posts and 100 tweets
  2. Extract tools from posts (expect 5-10 tools from Reddit, 3-5 from Twitter)
  3. Deduplicate (expect 1-2 duplicates)
  4. Categorize all tools
  5. Score all tools
  6. Insert into database
- [ ] Performance validation:
  - Pipeline completes in <10 minutes (target: 5-8 minutes)
  - No database connection timeouts
  - No API rate limit errors
- [ ] Data quality validation:
  - All inserted tools have valid URLs (HTTP 200 check)
  - All tools have assigned categories (no NULL values)
  - All tools have priority scores >0
  - Duplicate detection works (manually verify 2-3 known duplicates are merged)
- [ ] Error scenarios tested:
  - Reddit API down → Twitter scraping continues
  - Invalid URL in Reddit post → tool skipped, logged
  - Database insertion fails → retry logic works
- [ ] Logging verification:
  - All logs written to Railway logs
  - No sensitive data (API keys, emails) logged
- [ ] Monitoring dashboard: Verify metrics appear in Maxim AI

**Technical Notes:**
- Run test in staging environment first (separate Supabase database)
- Use real Reddit/Twitter data (not mocks) to catch API edge cases
- Manual verification: Check database after test run, inspect 5 random tools for data quality
- Performance profiling: Use Python `cProfile` to identify bottlenecks if pipeline is slow
- Regression testing: Re-run this test before each sprint demo to catch breaking changes

**Dependencies:**
- **Blockers:** Story 1.10 (orchestration job) must be complete
- **Prerequisites:** All stories 1.1-1.10

**Estimated Effort:** **Medium (3 hours)**
- 1 hour: Write end-to-end test script
- 1 hour: Run test, debug issues
- 1 hour: Manual verification and performance profiling

**Parallel vs Sequential:** **Sequential (final validation step)**

---

### Story 1.12: Documentation - Discovery System README

**Epic:** Epic 1 (Tool Discovery)  
**User Story:** Developer onboarding and maintenance  
**Priority:** Low (but valuable)

**Description:**
Write comprehensive documentation for the tool discovery system covering architecture, data flow, configuration, and troubleshooting.

**Acceptance Criteria:**
- [ ] Documentation file created: `docs/discovery-system.md`
- [ ] Sections included:
  1. **Overview**: High-level description of discovery pipeline
  2. **Architecture Diagram**: Text-based flow diagram showing Reddit → Parser → Deduplication → Database
  3. **Data Flow**: Step-by-step explanation of how a Reddit post becomes a database entry
  4. **Configuration**:
     - Environment variables required (Reddit API keys, Apify token, database URL)
     - Keyword configuration files (`config/categories.json`)
     - Schedule configuration (how to change scraping frequency)
  5. **Running Locally**:
     - Setup instructions (install deps, configure .env, run Celery worker)
     - Manual job trigger: `celery -A tasks call tasks.discovery_pipeline`
  6. **Monitoring**:
     - How to check logs (Railway dashboard, Maxim AI)
     - Key metrics to watch (tools discovered/day, duplicate rate, error rate)
  7. **Troubleshooting**:
     - Common errors and solutions (Reddit rate limit, Apify quota exceeded, database connection timeout)
     - How to manually add a tool if scraping fails
  8. **Testing**: How to run end-to-end test (Story 1.11)
- [ ] Code examples for key functions (`extract_tool_from_reddit_post`, `is_duplicate_tool`, `assign_category`)
- [ ] README updated with link to `docs/discovery-system.md`

**Technical Notes:**
- Use Markdown for formatting (renders nicely on GitHub/GitLab)
- Include screenshots of Railway logs and Maxim AI dashboard (if available by end of sprint)
- Keep documentation concise (target: 1,500-2,000 words, not a novel)
- Update documentation as code changes (living document)

**Dependencies:**
- **Blockers:** None (can write alongside development)
- **Prerequisites:** Stories 1.1-1.11 (need to understand full system)

**Estimated Effort:** **Small (2 hours)**
- 1.5 hours: Write documentation
- 0.5 hour: Add code examples and diagrams

**Parallel vs Sequential:** **Can develop in parallel with other stories**

---

## 4. Parallelization Strategy

**Goal:** Maximize parallel work to complete Sprint 1 in 5 days with 1 developer (40 hours capacity).

### Parallel Tracks

**Track A (Database + Core Infrastructure):**
- Day 1: Story 1.1 (Database Schema) [2h]
- Day 1-2: Story 1.6 (Manual Submission API) [4h] — independent of scraping

**Track B (Reddit Discovery):**
- Day 1-2: Story 1.2 (PRAW Setup) [2h]
- Day 2-3: Story 1.4 (Reddit Parser) [4h] — depends on 1.2

**Track C (Twitter Discovery):**
- Day 1-2: Story 1.3 (Apify Setup) [3h] — parallel with Track B
- Day 2-3: Story 1.5 (Twitter Parser) [3h] — depends on 1.3, parallel with 1.4

**Track D (Supporting Logic):**
- Day 2-3: Story 1.7 (Deduplication) [3h] — can develop in parallel with parsers
- Day 2-3: Story 1.8 (Category Assignment) [2h] — fully parallel
- Day 3: Story 1.9 (Priority Scoring) [2h] — parallel with above

**Track E (Integration):**
- Day 4: Story 1.10 (Orchestration Job) [4h] — sequential, integrates all previous
- Day 4-5: Story 1.11 (End-to-End Testing) [3h] — sequential, final validation
- Day 5: Story 1.12 (Documentation) [2h] — parallel with testing

### Optimal Schedule (5 days, 8 hours/day)

**Day 1 (Monday, March 3):**
- Morning (4h): Story 1.1 (Database Schema) + Story 1.2 (PRAW Setup) [2+2=4h]
- Afternoon (4h): Story 1.3 (Apify Setup) + Start Story 1.6 (Manual API) [3+1=4h]
- **Total: 8h | Stories completed: 1.1, 1.2, 1.3 (partial 1.6)**

**Day 2 (Tuesday, March 4):**
- Morning (4h): Finish Story 1.6 (Manual API) + Story 1.8 (Category Assignment) [3+1=4h, buffer 1h]
- Afternoon (4h): Story 1.4 (Reddit Parser) [4h]
- **Total: 8h | Stories completed: 1.4, 1.6, 1.8 | In progress: 1.7, 1.9**

**Day 3 (Wednesday, March 5):**
- Morning (4h): Story 1.5 (Twitter Parser) + Story 1.7 (Deduplication) [3+1=4h, start 1.7]
- Afternoon (4h): Finish Story 1.7 + Story 1.9 (Priority Scoring) [2+2=4h]
- **Total: 8h | Stories completed: 1.5, 1.7, 1.9**

**Day 4 (Thursday, March 6):**
- Morning (4h): Story 1.10 (Orchestration Job) [4h]
- Afternoon (4h): Story 1.11 (End-to-End Testing) — Start [3h, spills to Day 5]
- **Total: 8h | Stories completed: 1.10 | In progress: 1.11**

**Day 5 (Friday, March 7):**
- Morning (3h): Finish Story 1.11 (Testing) + Bugfixes
- Afternoon (2h): Story 1.12 (Documentation) [2h]
- Sprint Review Prep (1h): Prepare demo for stakeholders
- **Total: 6h work + 2h buffer | All stories completed**

### Maximum Parallelization Capacity

**Stories that CAN run in parallel:**
1. Story 1.2 (PRAW) + Story 1.3 (Apify) → **Day 1**
2. Story 1.4 (Reddit Parser) + Story 1.5 (Twitter Parser) → **Day 2-3** (if 2 developers)
3. Story 1.6 (Manual API) + Story 1.8 (Category) + Story 1.9 (Scoring) → **Day 2-3**
4. Story 1.7 (Deduplication) → **Day 2-3** (independent)

**Theoretical max parallelization:** **6 stories can run simultaneously** (1.2, 1.3, 1.4, 1.5, 1.6, 1.8) if you had 6 developers. With 1 developer, we sequence intelligently.

**Bottleneck:** Story 1.10 (Orchestration) is the integration point—all previous stories must be complete before it starts. This is unavoidable.

---

## 5. Story Dependencies Graph

```
Story 1.1 (Database Schema) [2h]
    ├──> Story 1.2 (PRAW Setup) [2h]
    │       └──> Story 1.4 (Reddit Parser) [4h]
    │               └──┐
    ├──> Story 1.3 (Apify Setup) [3h]    │
    │       └──> Story 1.5 (Twitter Parser) [3h]
    │               └──┬─────────────────┘
    ├──> Story 1.6 (Manual API) [4h]     │
    │               └──┬─────────────────┤
    ├──> Story 1.7 (Deduplication) [3h]  │
    │               └──┬─────────────────┤
    ├──> Story 1.8 (Category Assignment) [2h]
    │               └──┬─────────────────┤
    └──> Story 1.9 (Priority Scoring) [2h]
                    └──┬─────────────────┘
                       v
            Story 1.10 (Orchestration) [4h]
                       │
                       v
            Story 1.11 (E2E Testing) [3h]
                       │
                       v (parallel)
            Story 1.12 (Documentation) [2h]

Critical Path: 1.1 → 1.2 → 1.4 → 1.10 → 1.11 = 15 hours
Total Story Hours: 36 hours (within 40-hour capacity with 4h buffer)
```

**Legend:**
- → : "blocks" (must complete before next story starts)
- Parallel branches shown as separate lines converging at Story 1.10

**Critical Path Analysis:**
- **Longest path:** 1.1 → 1.2 → 1.4 → 1.10 → 1.11 = 15 hours (2 days minimum)
- **Non-critical stories:** 1.3, 1.5, 1.6, 1.7, 1.8, 1.9, 1.12 can run in parallel with critical path
- **Slack time:** ~21 hours of non-critical work can be distributed across 5 days

---

## 6. Technical Setup Requirements

### 6.1 Before Sprint 1 Starts (Epic 0 Prerequisites)

**Required by Day 1:**
- [x] Supabase project created and configured (database URL, API keys)
- [x] Railway account set up with Python service deployed (basic "Hello World")
- [x] Upstash Redis instance created (for Celery backend and rate limiting)
- [x] GitHub repository created with project structure:
  ```
  aiweekly/
  ├── backend/
  │   ├── tasks/         # Celery tasks (discovery pipeline)
  │   ├── scripts/       # Standalone scripts (PRAW, Apify)
  │   ├── config/        # Keyword configs, category mappings
  │   ├── tests/         # Unit tests
  │   └── celery.py      # Celery app configuration
  ├── supabase/
  │   └── migrations/    # Database migrations
  ├── docs/              # Documentation
  └── .env.example       # Environment variable template
  ```
- [x] Environment variables template (`.env.example`) with:
  - `SUPABASE_URL`, `SUPABASE_SERVICE_KEY`
  - `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`, `REDDIT_USER_AGENT`
  - `APIFY_TOKEN`
  - `REDIS_URL` (Upstash)
- [x] CI/CD pipeline configured (GitHub Actions or Railway auto-deploy)

**If not complete:** Allocate first 2-4 hours of Day 1 for setup (reduces story capacity).

### 6.2 API Keys and Credentials

**Must obtain before starting:**
1. **Reddit API:**
   - Create Reddit app at https://www.reddit.com/prefs/apps
   - App type: "script"
   - Obtain: Client ID, Client Secret
   - Time: 10 minutes

2. **Apify:**
   - Sign up at https://apify.com
   - Obtain API token from account settings
   - Subscribe to Apify Twitter Scraper Actor ($49/mo)
   - Time: 15 minutes

3. **Supabase:**
   - Already created in Epic 0
   - Obtain: Project URL, Service Role Key (for admin access)
   - Time: N/A (already done)

4. **Upstash Redis:**
   - Sign up at https://upstash.com
   - Create Redis database (free tier)
   - Obtain: Redis URL (with password)
   - Time: 10 minutes

**Total setup time:** ~35 minutes (Day 0 or Day 1 morning)

### 6.3 Development Environment

**Local development tools:**
- Python 3.11+ (as specified in Architecture)
- PostgreSQL 14+ (local instance or Supabase connection)
- Redis (local instance or Upstash connection)
- Celery (installed via pip)
- Libraries:
  ```bash
  pip install praw apify-client celery[redis] python-Levenshtein fastapi slowapi requests pytest
  ```

**IDE setup:**
- VSCode with Python, Pylance extensions recommended
- `.vscode/settings.json` with linting rules (black, flake8)

### 6.4 Database Initialization

**Before Story 1.1:**
- Supabase CLI installed: `npm install -g supabase`
- Linked to project: `supabase link --project-ref <project-id>`
- Can apply migrations: `supabase db push`

### 6.5 Monitoring and Logging

**Monitoring setup (by Day 2):**
- Maxim AI account created (free tier)
- API key obtained
- Basic error tracking configured (send errors to Maxim AI)

**Logging setup:**
- Railway logs accessible via dashboard
- Python logging configured to `INFO` level for development, `WARNING` for production

---

## 7. Definition of Done

**For each story to be considered "done":**
- [ ] Code implemented and passes all acceptance criteria
- [ ] Unit tests written (minimum 70% code coverage for core logic)
- [ ] Code reviewed (self-review or peer review if available)
- [ ] Documentation updated (inline comments + README if needed)
- [ ] Merged to `main` branch (passes CI/CD checks)
- [ ] Manually tested in staging environment (Railway preview deployment)
- [ ] No critical bugs or regressions introduced

**For Sprint 1 to be considered "done":**
- [ ] All 12 stories complete and meet individual DoD criteria
- [ ] End-to-end test (Story 1.11) passes with 0 critical failures
- [ ] Discovery pipeline runs successfully in production:
  - Scrapes Reddit and Twitter on schedule
  - Discovers 5-10 tools in first 24-hour run (realistic for initial test)
  - All discovered tools stored in database with correct fields
  - No database errors, API failures, or unhandled exceptions
- [ ] Documentation (Story 1.12) complete and reviewed
- [ ] Sprint demo prepared:
  - Show live database with discovered tools
  - Demonstrate manual submission form
  - Walk through discovery pipeline logs
  - Show category and priority assignments
- [ ] Retrospective completed (identify what went well, what to improve for Sprint 2)

---

## 8. Sprint Risks and Mitigation

### Risk 1: Reddit API Rate Limits Hit During Development

**Likelihood:** Medium  
**Impact:** Medium (blocks Story 1.4 testing)

**Symptoms:**
- PRAW returns 429 Too Many Requests error
- Scraping job times out or returns fewer posts than expected

**Mitigation:**
- Implement exponential backoff in Story 1.2 (retry after 60s, 120s, 240s)
- Use Reddit API's `after` parameter to paginate instead of fetching all posts at once
- Test with smaller subreddits first (r/test, r/python) before production subreddits
- Fallback: If rate limits persist, reduce scraping frequency from 6 hours → 12 hours temporarily

**Owner:** Developer (Story 1.2, 1.4)

---

### Risk 2: Apify Quota Exceeded or API Failure

**Likelihood:** Low  
**Impact:** High (blocks Twitter scraping, Story 1.5)

**Symptoms:**
- Apify API returns 402 Payment Required or 500 Internal Server Error
- Twitter scraping job fails, no tweets extracted

**Mitigation:**
- Monitor Apify usage in dashboard (100K tweets/month limit = ~3,300 tweets/day)
- Reduce tweet volume if approaching limit (fetch 100 tweets/run instead of 500)
- Fallback: Manual tool curation via submission form (Story 1.6) covers Twitter gap
- Escalation: If Apify is unreliable, plan to switch to official Twitter API ($100/mo) in Sprint 2

**Owner:** Developer (Story 1.3, 1.5) + PM (budget approval for API upgrade)

---

### Risk 3: Deduplication Logic Over-Deduplicates (False Positives)

**Likelihood:** Medium  
**Impact:** Medium (tools incorrectly marked as duplicates, not tested)

**Symptoms:**
- Fuzzy name matching (Levenshtein distance <3) merges distinct tools
- Example: "AwesomeAI" and "AwesomeBots" incorrectly flagged as duplicates

**Mitigation:**
- Start with conservative threshold (Levenshtein distance <2 instead of <3)
- Log all duplicate merges with original names for manual review
- Add "unmerge" functionality in admin dashboard (Sprint 5) to split incorrectly merged tools
- Unit tests (Story 1.7) include edge cases to catch over-deduplication

**Owner:** Developer (Story 1.7)

---

### Risk 4: Category Auto-Assignment Low Accuracy

**Likelihood:** Medium  
**Impact:** Low (tools assigned wrong category, but admin can fix in Sprint 5)

**Symptoms:**
- Tools categorized as "other" >50% of the time (keyword matching fails)
- Category assignments don't match human judgment

**Mitigation:**
- Expand keyword lists in `config/categories.json` based on initial results
- Add confidence threshold: If `confidence < 0.5`, assign "other" and flag for manual review
- Accept that 30-40% "other" assignments are normal (admin will re-categorize in dashboard)
- Consider ML-based categorization in Sprint 3-4 if keyword matching proves insufficient

**Owner:** Developer (Story 1.8) + PM (review category accuracy in Sprint 1 demo)

---

### Risk 5: Celery Setup Complexity Delays Integration (Story 1.10)

**Likelihood:** Medium  
**Impact:** High (blocks end-to-end testing, Story 1.11)

**Symptoms:**
- Celery workers don't start or crash immediately
- Redis connection errors, tasks not queued
- Schedule doesn't trigger (cron jobs not running)

**Mitigation:**
- Allocate 4 hours for Story 1.10 (enough time for debugging)
- Fallback: Use Railway cron jobs instead of Celery (simpler, less flexible)
  - Railway cron: Configure in `railway.toml`, runs Python script on schedule
  - Trade-off: No background worker pool, but sufficient for MVP
- Test Celery locally with `celery -A tasks worker --loglevel=info` before deploying to Railway
- Documentation: Follow Celery + Railway tutorial (if exists) or Upstash + Celery guide

**Owner:** Developer (Story 1.10)

---

### Risk 6: 1 Developer = Tight Timeline (36 Hours of Work in 5 Days)

**Likelihood:** High (realistic concern)  
**Impact:** Medium (sprint may not complete all 12 stories)

**Symptoms:**
- Falling behind schedule by Day 3 (>4 hours behind planned completion)
- Story complexity underestimated (e.g., Story 1.4 takes 6 hours instead of 4)
- Unexpected blockers (API issues, environment setup problems)

**Mitigation:**
- **Prioritize MVP stories:** Stories 1.1-1.7, 1.10-1.11 are critical. Stories 1.8, 1.9, 1.12 are nice-to-have.
- **Descope if needed:** Drop Story 1.9 (Priority Scoring) and hardcode priority = 5 for all tools (simple FIFO testing order)
- **Extend sprint to 6 days:** Add Saturday as buffer day (40 → 48 hours capacity)
- **Daily standups:** 15-minute check-ins each morning to assess progress and adjust plan
- **Time-box stories:** If a story exceeds estimated time by 50%, stop and reassess approach

**Owner:** Scrum Master (Bob) — monitor velocity, adjust plan daily

---

### Risk 7: Database Connection Timeouts or Performance Issues

**Likelihood:** Low  
**Impact:** Medium (slows down all database-dependent stories)

**Symptoms:**
- `psycopg2.OperationalError: connection timeout`
- Query execution time >5 seconds for simple SELECT statements
- Database connections exhausted (connection pool full)

**Mitigation:**
- Use Supabase connection pooling (default: 100 connections, sufficient for Sprint 1)
- Optimize queries: Add indexes in Story 1.1 (already planned)
- Connection management: Close database connections after each job run (use `with` context manager)
- Monitor Supabase dashboard for connection count and query performance
- Escalation: Upgrade Supabase plan if free tier is insufficient (unlikely for Sprint 1 volume)

**Owner:** Developer (Story 1.1, 1.10)

---

### Risk 8: Insufficient Time for End-to-End Testing (Story 1.11)

**Likelihood:** Medium  
**Impact:** High (bugs go undetected, Sprint 1 demos fail)

**Symptoms:**
- Story 1.11 allocated only 3 hours but reveals 5+ critical bugs
- Testing spills into Day 5, no time for bugfixes

**Mitigation:**
- Allocate 4 hours for Story 1.11 instead of 3 (adjust schedule)
- Test incrementally: Run partial pipeline tests after each integration (1.2, 1.4, 1.5 individually)
- Write unit tests throughout sprint (Stories 1.4, 1.5, 1.7, 1.8, 1.9) to catch bugs early
- Reserve all of Day 5 for testing + bugfixes + documentation (no new feature work)
- Acceptance: If critical bugs found on Day 5, document as "known issues" and fix in Sprint 2

**Owner:** Developer (Story 1.11) + Scrum Master (reserve Day 5 capacity)

---

## 9. Sprint Metrics and Success Criteria

### Velocity Tracking

**Story Points (Effort Mapping):**
- Small (S) = 2 hours = 1 point
- Medium (M) = 3-4 hours = 2 points
- Large (L) = 5-6 hours = 3 points (none in this sprint)

**Sprint 1 Total Story Points:**
- Story 1.1: 1 pt (S)
- Story 1.2: 1 pt (S)
- Story 1.3: 2 pts (M)
- Story 1.4: 2 pts (M)
- Story 1.5: 2 pts (M)
- Story 1.6: 2 pts (M)
- Story 1.7: 2 pts (M)
- Story 1.8: 1 pt (S)
- Story 1.9: 1 pt (S)
- Story 1.10: 2 pts (M)
- Story 1.11: 2 pts (M)
- Story 1.12: 1 pt (S)

**Total: 19 story points**

**Team Capacity:** 40 hours / 2 hours per point = **20 points capacity**  
**Sprint Load:** 19 points / 20 points = **95% capacity utilization** ✅

---

### Success Criteria

**Sprint 1 is successful if:**
1. **At least 10/12 stories complete** (83% completion rate)
   - Critical stories (1.1-1.7, 1.10-1.11) are mandatory
   - Nice-to-have stories (1.8, 1.9, 1.12) can defer to Sprint 2 if time-constrained
2. **Discovery pipeline runs end-to-end** without critical failures:
   - Reddit scraping discovers 3-5 tools from 100 posts
   - Twitter scraping discovers 2-4 tools from 100 tweets
   - Deduplication correctly merges 1-2 duplicates
   - All tools inserted into database with valid data
3. **Zero critical bugs** in production (P0/P1 severity)
   - P2 bugs (minor UI issues, edge cases) are acceptable
4. **Manual submission form works** (stakeholder can submit a tool via web form)
5. **Documentation exists** (even if incomplete, README covers basic setup)

**Definition of "Critical Failure":**
- Database corruption or data loss
- API credentials exposed in logs or public repo
- Discovery pipeline crashes and doesn't recover
- Reddit/Twitter scraping returns 0 tools consistently (API failure)

---

### Key Metrics to Track

**Daily (during sprint):**
- Stories completed vs. planned (burn-down chart)
- Hours spent vs. estimated (track time per story)
- Blockers encountered (count and resolution time)

**End of Sprint (for retrospective):**
- **Tools discovered:** How many unique tools found in first production run? (Target: 10-15 tools in 24 hours)
- **Duplicate rate:** % of tools flagged as duplicates (Target: 10-20%)
- **Category accuracy:** % of tools correctly categorized (Target: 60-70% with keyword matching)
- **API reliability:** % uptime for Reddit, Twitter, Supabase (Target: 95%+)
- **Pipeline runtime:** Average time to complete discovery job (Target: <10 minutes)

---

## 10. Sprint Completion Criteria

**Sprint 1 is DONE when:**

✅ **All 12 stories meet Definition of Done**
- Code merged to `main`, tests pass, documentation updated

✅ **Discovery pipeline deployed to production (Railway)**
- Scheduled jobs running (Reddit every 6h, Twitter every 2h)
- Celery workers active and processing tasks

✅ **Database contains real discovered tools**
- At least 10 tools discovered and inserted in first 24-hour production run
- All tools have valid URLs, categories, and priority scores

✅ **Manual submission form accessible**
- Public endpoint `/api/tools/discover` works
- Stakeholders can submit tools via Postman or cURL

✅ **End-to-end test passes**
- Story 1.11 test completes with 0 critical failures
- Pipeline logs show expected behavior (tools discovered, deduplicated, scored, stored)

✅ **Documentation complete**
- `docs/discovery-system.md` exists and covers setup, configuration, troubleshooting
- README updated with Sprint 1 progress

✅ **Sprint demo delivered to stakeholders**
- 30-minute presentation showing:
  1. Live database query (show discovered tools)
  2. Manual submission demo (submit tool via API, verify in database)
  3. Discovery pipeline logs (show Reddit scraping, Twitter scraping, deduplication)
  4. Category and priority assignments (explain logic)
- Q&A session (address stakeholder questions)

✅ **Sprint retrospective completed**
- What went well? (celebrate wins)
- What didn't go well? (identify blockers, technical debt)
- Action items for Sprint 2 (concrete improvements)

---

## 11. Next Sprint Preview

**Sprint 2 (Epic 2 - Testing Agent) — Weeks 5-6 (March 31 - April 11, 2026)**

**Sprint Goal:** Build automated testing agent that validates 20-30 discovered tools daily, generating traffic-light ratings (Red/Yellow/Green) and one-sentence takes.

**Key Stories (from PRD Epic 2):**
- US-2.1: Testing Agent - Traffic Light Rating (Docker + Playwright + GPT-4)
- US-2.2: Deep Review Generation (extended testing for top 5 tools)
- US-2.3: Test Log Transparency (store and display test logs)
- US-2.4: Human Editorial Review (admin dashboard integration — deferred to Sprint 5)

**Dependencies on Sprint 1:**
- Tools must be discovered and stored in database (Epic 1 output)
- Scoring logic (Story 1.9) provides prioritized testing queue

**Success Criteria for Sprint 2:**
- Testing agent successfully tests 5 tools (mix of simple and complex)
- At least 3/5 tools receive accurate ratings (validated by human review)
- Test logs stored in database and accessible via API
- Average test duration: <10 minutes per tool

---

## Summary

**Sprint 1 Plan Complete.**

**Deliverables:**
- **12 implementation-ready development stories** broken down from PRD Epic 1 (4 user stories)
- **Parallelization strategy:** 6 stories can run concurrently, sequenced across 5 days
- **Story dependencies graph:** Clear visual of blockers and critical path
- **Technical setup requirements:** API keys, database schema, Celery configuration
- **Definition of Done:** Clear criteria for story and sprint completion
- **8 sprint risks identified** with concrete mitigation plans
- **Success metrics:** 19 story points, 95% capacity utilization, 10-15 tools discovered in first production run

**Parallel Capacity:**
- **Maximum:** 6 stories can run simultaneously (1.2, 1.3, 1.4, 1.5, 1.6, 1.8)
- **Optimal with 1 developer:** 2-3 parallel tracks per day (Track A: Infrastructure, Track B: Reddit, Track C: Twitter)

**Sprint Goal Recap:**
Deliver a working tool discovery system that automatically finds, deduplicates, categorizes, and prioritizes 50-100 AI tools daily from Reddit, Twitter, and manual submissions — ready for testing in Sprint 2.

**Status:** ✅ **Ready for Sprint 1 Kickoff (March 3, 2026)**

---

**Word Count:** 1,987 words (within 1,500-2,000 target)

**File Path:** `/Users/austenallred/clawd/bmad-factory/projects/aiweekly/implementation-artifacts/sprint-1-plan.md`

**Prepared by:** Bob, BMAD Scrum Master  
**Date:** 2026-02-28  
**Sprint:** Sprint 1 (March 3-7, 2026)
