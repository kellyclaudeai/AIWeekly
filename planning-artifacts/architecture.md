# AI Weekly - System Architecture Document

**Project:** AI Weekly  
**Version:** 1.0  
**Date:** 2026-02-28  
**Architect:** Winston, BMAD System Architect  
**Status:** Ready for Implementation

---

## 1. System Overview

AI Weekly is a distributed microservices application that automates AI tool discovery, testing, rating, and newsletter delivery. The system operates on a daily cycle: discovering 50-100 new tools, testing 20-30 of them, generating 5 deep reviews, and delivering curated content to 50K-400K subscribers.

### 1.1 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER LAYER                              │
│  Web Browser  │  Email Client  │  Mobile Browser  │  API Client │
└───────┬────────────────┬─────────────────┬────────────────┬─────┘
        │                │                 │                │
        v                v                 v                │
┌─────────────────────────────────────────────────────────┐      │
│              EDGE LAYER (Cloudflare CDN)                 │      │
│  • Static Assets   • DDoS Protection   • SSL/TLS        │      │
└────────────────────────┬─────────────────────────────────┘      │
                         v                                        │
┌─────────────────────────────────────────────────────────┐      │
│           APPLICATION LAYER (Next.js on Vercel)         │      │
│  • Homepage/Archive (SSR)   • Tool Pages (SSG)          │      │
│  • Authentication (Magic Links)   • Paywall Logic       │◄─────┘
│  • Admin Dashboard   • API Routes                       │
└────────┬────────────────────┬──────────────────────┬────┘
         │                    │                      │
         v                    v                      v
┌────────────────┐  ┌─────────────────────┐  ┌──────────────┐
│   SUPABASE     │  │  BACKEND SERVICES   │  │   STRIPE     │
│   POSTGRES     │  │  (Python on Railway)│  │  PAYMENTS    │
│                │  │                     │  │              │
│ • Tools        │  │ • Discovery Agent   │  │ • Checkout   │
│ • Reviews      │  │ • Testing Agent     │  │ • Webhooks   │
│ • Users        │  │ • Scoring Agent     │  │ • Billing    │
│ • Subscriptions│  │ • Email Queue       │  └──────────────┘
│ • Test Logs    │  │ • Job Orchestrator  │
└────────────────┘  └──────────┬──────────┘
                               │
                    ┌──────────┴──────────┐
                    v                     v
         ┌──────────────────┐  ┌──────────────────┐
         │  DOCKER ISOLATED  │  │  EMAIL SERVICE   │
         │  TEST CONTAINERS  │  │     (Resend)     │
         │                   │  │                  │
         │ • Fresh VM/Test   │  │ • Newsletter Send│
         │ • Playwright Auto │  │ • Transactional  │
         │ • Screenshot Cap  │  │ • Deliverability │
         └──────────────────┘  └──────────────────┘
                    │
                    v
         ┌──────────────────┐
         │  EXTERNAL APIS   │
         │                  │
         │ • Reddit API     │
         │ • Twitter/Apify  │
         │ • OpenAI GPT-4   │
         │ • Cloud Storage  │
         └──────────────────┘
```

### 1.2 Key Components

1. **Web Application**: Next.js SSR/SSG frontend with API routes
2. **Backend Services**: Python microservices for agent orchestration
3. **Database Layer**: Supabase Postgres with RLS (Row Level Security)
4. **Testing Infrastructure**: Docker-isolated containers for tool testing
5. **Email System**: Resend for newsletter delivery and transactional emails
6. **Payment Processing**: Stripe for subscriptions and billing
7. **Agent Pipeline**: Discovery → Scoring → Testing → Review Generation
8. **Content Delivery**: Cloudflare CDN for global edge caching

### 1.3 Data Flow

**Daily Operational Cycle:**

1. **00:00-06:00 (Overnight)**: Discovery agents scrape Reddit, Twitter (50-100 tools found)
2. **06:00-12:00 (Morning)**: Testing agents process 20-30 tools in parallel, generate ratings
3. **12:00-16:00 (Afternoon)**: Deep review generation for top 5 tools (30-40 min each)
4. **16:00-17:00 (Late Afternoon)**: Admin review and approval in dashboard
5. **17:00-05:00 (Evening)**: Newsletter composition and queuing
6. **06:00 (Next Day)**: Premium email send
7. **07:00 (Next Day)**: Free tier email send

---

## 2. Technology Stack

### 2.1 Frontend

| Component | Technology | Rationale |
|-----------|-----------|-----------|
| Framework | **Next.js 14** (App Router) | SSR for SEO, SSG for tool pages, API routes for backend |
| UI Library | **React 18** | Industry standard, strong ecosystem |
| Styling | **Tailwind CSS 3** | Utility-first, fast prototyping, small bundle size |
| Component Library | **shadcn/ui** | Accessible, customizable, copy-paste components |
| State Management | **React Context + SWR** | Simple state for auth, SWR for data fetching/caching |
| Forms | **React Hook Form + Zod** | Type-safe validation, performance optimized |
| Analytics | **Vercel Analytics + Plausible** | Privacy-friendly, GDPR compliant |

### 2.2 Backend

| Component | Technology | Rationale |
|-----------|-----------|-----------|
| Language | **Python 3.11** | AI/ML ecosystem, Playwright support, LLM SDKs |
| Framework | **FastAPI** | Async support, automatic OpenAPI docs, type hints |
| Job Queue | **BullMQ** (Node.js) or **Celery** (Python) | Reliable background job processing |
| Agent Framework | **LangChain + OpenAI SDK** | LLM orchestration, prompt management |
| Browser Automation | **Playwright** | Headless browser, screenshot capture, cross-browser |
| Containerization | **Docker + Docker Compose** | Test isolation, reproducible environments |
| Caching | **Redis** (via Upstash) | Job queue backend, rate limiting, session storage |

### 2.3 Database & Storage

| Component | Technology | Rationale |
|-----------|-----------|-----------|
| Primary Database | **Supabase Postgres 14** | Managed PostgreSQL, RLS, Auth built-in, real-time subscriptions |
| Object Storage | **Supabase Storage** (S3-compatible) | Screenshots, exports, static assets |
| Backup | **Supabase daily backups** + **weekly exports** | 30-day retention, disaster recovery |
| Search | **PostgreSQL Full-Text Search** (pg_trgm) | Built-in, no external service needed (Year 1-2) |
| Search (Scale) | **Typesense** (Year 3+) | Typo-tolerant, fast, self-hosted option |

### 2.4 Infrastructure & Hosting

| Component | Technology | Cost (Month 1 → Month 12) |
|-----------|-----------|---------------------------|
| Frontend Hosting | **Vercel Pro** | $20/mo (fixed) |
| Backend Hosting | **Railway** (Hobby → Pro) | $5/mo → $20/mo |
| Database | **Supabase Pro** | $25/mo (fixed, includes 8GB DB + 100GB storage) |
| Email Service | **Resend** (Free → Scale) | $0/mo → $20/mo (50K emails free, then $1/10K) |
| Cache/Queue | **Upstash Redis** (Free tier) | $0/mo (10K requests/day free) |
| CDN | **Cloudflare Free** | $0/mo |
| Monitoring | **Maxim AI** (Free tier) | $0/mo |
| LLM API | **OpenAI GPT-4 Turbo** | $200/mo → $400/mo (scales with volume) |

**Total Infrastructure Cost:** $250/mo (Month 1) → $485/mo (Month 12)

### 2.5 Third-Party Integrations

| Service | Purpose | Cost Structure |
|---------|---------|----------------|
| **Stripe** | Payment processing | 2.9% + $0.30 per transaction |
| **Resend** | Email delivery | $0-20/mo (50K free, then $1/10K) |
| **Reddit API** | Tool discovery (PRAW) | Free (60 req/min limit) |
| **Twitter/Apify** | Social scraping | $49/mo (Apify Twitter Scraper) |
| **OpenAI API** | LLM for reviews/ratings | $0.01/1K input tokens, $0.03/1K output |
| **Supabase Auth** | Magic link authentication | Included in Pro plan |
| **Cloudflare** | CDN + DDoS protection | Free tier sufficient |

---

## 3. Data Models

### 3.1 Database Schema

#### 3.1.1 `tools` Table

Stores discovered AI tools awaiting testing or already tested.

```sql
CREATE TABLE tools (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  slug TEXT UNIQUE NOT NULL,  -- URL-friendly identifier
  name TEXT NOT NULL,
  url TEXT NOT NULL,
  description TEXT,
  category TEXT NOT NULL,  -- enum: code_generation, image_video, data_analysis, research, productivity, chatbots, other
  source TEXT NOT NULL,  -- enum: reddit, twitter, manual_submission, other
  source_url TEXT,  -- original post/tweet URL
  discovered_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  status TEXT NOT NULL DEFAULT 'pending',  -- enum: pending, testing, tested, published, failed
  priority INTEGER DEFAULT 0,  -- higher = test sooner
  metadata JSONB DEFAULT '{}',  -- flexible field for scraper-specific data
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_tools_status ON tools(status);
CREATE INDEX idx_tools_category ON tools(category);
CREATE INDEX idx_tools_discovered_at ON tools(discovered_at DESC);
CREATE INDEX idx_tools_slug ON tools(slug);  -- for URL lookups
CREATE INDEX idx_tools_name_trgm ON tools USING gin(name gin_trgm_ops);  -- full-text search
```

**Constraints:**
- `slug`: Must be unique, auto-generated from name (slugify)
- `url`: Must be valid HTTP/HTTPS URL
- `category`: Must match predefined enum
- `status`: Tracks testing lifecycle

#### 3.1.2 `ratings` Table

Stores traffic-light ratings (Red/Yellow/Green) for tested tools.

```sql
CREATE TABLE ratings (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tool_id UUID NOT NULL REFERENCES tools(id) ON DELETE CASCADE,
  rating TEXT NOT NULL,  -- enum: green, yellow, red
  one_sentence_take TEXT NOT NULL,  -- 2-3 sentences explaining rating
  test_duration_seconds INTEGER,  -- how long the test took
  confidence_score INTEGER CHECK (confidence_score >= 0 AND confidence_score <= 100),  -- AI self-assessment 0-100
  tested_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  tested_by TEXT DEFAULT 'ai_agent',  -- 'ai_agent' or admin username
  is_published BOOLEAN DEFAULT FALSE,
  published_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_ratings_tool_id ON ratings(tool_id);
CREATE INDEX idx_ratings_rating ON ratings(rating);
CREATE INDEX idx_ratings_published ON ratings(is_published, published_at DESC);
CREATE INDEX idx_ratings_tested_at ON ratings(tested_at DESC);
```

**Constraints:**
- One active rating per tool (enforced in application layer)
- `rating`: Must be 'green', 'yellow', or 'red'
- `confidence_score`: AI-generated quality metric

#### 3.1.3 `test_logs` Table

Stores detailed test execution logs for transparency and debugging.

```sql
CREATE TABLE test_logs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  rating_id UUID NOT NULL REFERENCES ratings(id) ON DELETE CASCADE,
  log_data JSONB NOT NULL,  -- structured log: steps, observations, errors
  screenshots TEXT[],  -- array of storage URLs
  execution_time_ms INTEGER,
  container_id TEXT,  -- Docker container identifier
  exit_code INTEGER,
  error_message TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_test_logs_rating_id ON test_logs(rating_id);
CREATE INDEX idx_test_logs_created_at ON test_logs(created_at DESC);
```

**Log Structure (JSONB):**
```json
{
  "steps": [
    {"timestamp": "2026-02-28T14:32:01Z", "action": "navigate_to_url", "url": "https://tool.com", "duration_ms": 234},
    {"timestamp": "2026-02-28T14:32:05Z", "action": "click_signup", "selector": "#signup-btn", "duration_ms": 123},
    {"timestamp": "2026-02-28T14:32:10Z", "action": "fill_form", "fields": {"email": "test@example.com"}, "duration_ms": 456}
  ],
  "observations": ["Page loaded successfully", "Form submission worked", "Dashboard rendered"],
  "errors": ["Rate limit warning appeared", "Some images failed to load"],
  "screenshots": ["/storage/test-logs/abc123-step1.png", "/storage/test-logs/abc123-step2.png"]
}
```

#### 3.1.4 `reviews` Table

Stores deep reviews (1,500-word Wirecutter-style analysis).

```sql
CREATE TABLE reviews (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tool_id UUID NOT NULL REFERENCES tools(id) ON DELETE CASCADE,
  rating_id UUID NOT NULL REFERENCES ratings(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  content JSONB NOT NULL,  -- structured review sections (13-part framework)
  word_count INTEGER,
  reading_time_minutes INTEGER,
  author TEXT DEFAULT 'ai_agent',  -- 'ai_agent' or admin username
  is_published BOOLEAN DEFAULT FALSE,
  published_at TIMESTAMPTZ,
  seo_meta JSONB DEFAULT '{}',  -- title, description, keywords
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_reviews_tool_id ON reviews(tool_id);
CREATE INDEX idx_reviews_published ON reviews(is_published, published_at DESC);
CREATE INDEX idx_reviews_rating_id ON reviews(rating_id);
```

**Content Structure (JSONB):**
```json
{
  "quick_take": "2-sentence summary",
  "what_it_does": "Product description...",
  "installation_timeline": ["Step 1: Sign up (1 min)", "Step 2: Install CLI (2 min)"],
  "use_cases": ["Use case 1...", "Use case 2..."],
  "benchmarks": {"speed": "2.3s average", "accuracy": "94%"},
  "strengths": ["Fast", "Easy to use"],
  "weaknesses": ["Limited free tier", "No API"],
  "gotchas": ["Requires Python 3.10+", "Mac only"],
  "competitor_comparison": {"vs_tool_x": "Faster but less accurate", "vs_tool_y": "More expensive"},
  "pricing_analysis": "Free tier: 100 requests/mo. Pro: $10/mo for unlimited.",
  "who_should_use": "Developers building AI apps who need...",
  "who_should_skip": "Non-technical users, teams needing...",
  "verdict": "Recommended with caveats..."
}
```

#### 3.1.5 `users` Table

Stores user accounts and authentication.

```sql
CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  email TEXT UNIQUE NOT NULL,
  email_verified BOOLEAN DEFAULT FALSE,
  full_name TEXT,
  subscription_tier TEXT NOT NULL DEFAULT 'free',  -- enum: free, premium
  subscription_status TEXT DEFAULT 'active',  -- enum: active, cancelled, expired, payment_failed
  stripe_customer_id TEXT UNIQUE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  last_login_at TIMESTAMPTZ
);

-- Indexes
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_subscription_tier ON users(subscription_tier);
CREATE INDEX idx_users_stripe_customer_id ON users(stripe_customer_id);
```

**Constraints:**
- Email must be unique and valid
- Supabase Auth handles magic link generation
- `subscription_tier` synced from Stripe via webhooks

#### 3.1.6 `subscriptions` Table

Tracks Stripe subscription lifecycle and billing.

```sql
CREATE TABLE subscriptions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  stripe_subscription_id TEXT UNIQUE NOT NULL,
  stripe_price_id TEXT NOT NULL,
  status TEXT NOT NULL,  -- enum: active, canceled, past_due, unpaid, trialing
  billing_period TEXT NOT NULL,  -- enum: monthly, annual
  amount_cents INTEGER NOT NULL,
  currency TEXT DEFAULT 'usd',
  current_period_start TIMESTAMPTZ NOT NULL,
  current_period_end TIMESTAMPTZ NOT NULL,
  cancel_at_period_end BOOLEAN DEFAULT FALSE,
  canceled_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_subscriptions_user_id ON subscriptions(user_id);
CREATE INDEX idx_subscriptions_stripe_id ON subscriptions(stripe_subscription_id);
CREATE INDEX idx_subscriptions_status ON subscriptions(status);
CREATE INDEX idx_subscriptions_period_end ON subscriptions(current_period_end);
```

**Stripe Webhook Synchronization:**
- `customer.subscription.created` → Insert new subscription
- `customer.subscription.updated` → Update status/period
- `customer.subscription.deleted` → Mark as canceled
- `invoice.payment_succeeded` → Confirm renewal
- `invoice.payment_failed` → Update to `past_due`, trigger retry email

#### 3.1.7 `newsletters` Table

Tracks daily newsletter sends and engagement.

```sql
CREATE TABLE newsletters (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  send_date DATE NOT NULL UNIQUE,
  tier TEXT NOT NULL,  -- enum: free, premium
  subject_line TEXT NOT NULL,
  content_html TEXT NOT NULL,
  content_text TEXT NOT NULL,
  tool_ids UUID[] NOT NULL,  -- array of tools included
  review_ids UUID[],  -- array of reviews included (premium only)
  scheduled_send_at TIMESTAMPTZ NOT NULL,
  sent_at TIMESTAMPTZ,
  recipient_count INTEGER,
  delivered_count INTEGER,
  opened_count INTEGER DEFAULT 0,
  clicked_count INTEGER DEFAULT 0,
  bounced_count INTEGER DEFAULT 0,
  unsubscribed_count INTEGER DEFAULT 0,
  status TEXT NOT NULL DEFAULT 'draft',  -- enum: draft, scheduled, sending, sent, failed
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_newsletters_send_date ON newsletters(send_date DESC);
CREATE INDEX idx_newsletters_tier ON newsletters(tier);
CREATE INDEX idx_newsletters_status ON newsletters(status);
```

**Engagement Tracking:**
- Email service (Resend) sends webhooks for opens, clicks, bounces
- Aggregated metrics updated in real-time via webhook handler

### 3.2 Entity Relationships

```
users (1) ─────< (many) subscriptions
                     └─> Stripe subscription lifecycle

tools (1) ─────< (many) ratings
                     └─> One rating per test run

ratings (1) ────< (many) test_logs
                     └─> Detailed execution logs

ratings (1) ────< (1) reviews
                     └─> Deep reviews for top-rated tools

newsletters (many) >─────< (many) tools
                     └─> Many-to-many via tool_ids array

newsletters (many) >─────< (many) reviews
                     └─> Many-to-many via review_ids array
```

---

## 4. API Design

### 4.1 RESTful Endpoints

#### 4.1.1 Tool Discovery API

**POST /api/tools/discover**  
Submit a tool for review (public endpoint).

**Request:**
```json
{
  "name": "AwesomeAI",
  "url": "https://awesomeai.com",
  "category": "code_generation",
  "description": "AI pair programming tool",
  "submitted_by_email": "user@example.com"
}
```

**Response (201 Created):**
```json
{
  "id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
  "slug": "awesomeai",
  "status": "pending",
  "estimated_test_date": "2026-03-01",
  "message": "Tool submitted successfully. You'll be notified when testing is complete."
}
```

**GET /api/tools**  
List all tools with filtering and search.

**Query Parameters:**
- `category` (optional): Filter by category
- `rating` (optional): Filter by rating (green, yellow, red)
- `search` (optional): Full-text search on name/description
- `page` (default: 1): Pagination page
- `limit` (default: 25): Items per page

**Response (200 OK):**
```json
{
  "tools": [
    {
      "id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
      "slug": "awesomeai",
      "name": "AwesomeAI",
      "url": "https://awesomeai.com",
      "category": "code_generation",
      "rating": "green",
      "one_sentence_take": "Fast, accurate code completion with minimal setup.",
      "tested_at": "2026-02-28T14:30:00Z",
      "has_deep_review": true
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 25,
    "total": 127,
    "total_pages": 6
  }
}
```

**GET /api/tools/:slug**  
Get detailed tool information including rating and test log.

**Response (200 OK):**
```json
{
  "id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
  "slug": "awesomeai",
  "name": "AwesomeAI",
  "url": "https://awesomeai.com",
  "description": "AI pair programming tool",
  "category": "code_generation",
  "rating": {
    "rating": "green",
    "one_sentence_take": "Fast, accurate code completion with minimal setup.",
    "confidence_score": 92,
    "tested_at": "2026-02-28T14:30:00Z",
    "test_log_url": "/api/test-logs/abc123"
  },
  "review": {
    "id": "def456",
    "title": "AwesomeAI Review: The Fastest Code Assistant We've Tested",
    "reading_time_minutes": 8,
    "published_at": "2026-02-28T16:00:00Z",
    "preview": "AwesomeAI delivers on its promise...",  // First 200 chars
    "is_premium": true  // Paywall indicator
  }
}
```

#### 4.1.2 Testing Queue API (Internal)

**POST /api/internal/testing/enqueue**  
Add tool to testing queue (called by discovery agents).

**Request (Authenticated - API Key):**
```json
{
  "tool_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
  "priority": 5  // 0-10, higher = test sooner
}
```

**Response (202 Accepted):**
```json
{
  "job_id": "job_123",
  "status": "queued",
  "estimated_start": "2026-02-28T15:00:00Z"
}
```

**GET /api/internal/testing/status/:job_id**  
Check testing job status.

**Response (200 OK):**
```json
{
  "job_id": "job_123",
  "tool_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
  "status": "completed",  // queued, running, completed, failed
  "started_at": "2026-02-28T15:05:00Z",
  "completed_at": "2026-02-28T15:12:34Z",
  "rating": {
    "rating": "green",
    "one_sentence_take": "Fast, accurate code completion with minimal setup."
  }
}
```

#### 4.1.3 Newsletter Composition API (Internal)

**POST /api/internal/newsletters/compose**  
Generate newsletter content for a specific date and tier.

**Request (Authenticated - API Key):**
```json
{
  "send_date": "2026-03-01",
  "tier": "premium",  // free or premium
  "tool_ids": ["f47ac10b-...", "a23bc45d-..."],  // 20-30 tools
  "review_ids": ["def456", "ghi789"]  // 5 reviews (premium only)
}
```

**Response (201 Created):**
```json
{
  "newsletter_id": "xyz789",
  "subject_line": "AI Weekly: 25 Tools Tested | 5 Deep Dives",
  "scheduled_send_at": "2026-03-01T06:00:00Z",
  "preview_url": "/api/newsletters/xyz789/preview",
  "recipient_count": 2500
}
```

**POST /api/internal/newsletters/:id/send**  
Trigger newsletter send (manual or scheduled).

**Response (202 Accepted):**
```json
{
  "newsletter_id": "xyz789",
  "status": "sending",
  "started_at": "2026-03-01T06:00:05Z"
}
```

#### 4.1.4 User Management API

**POST /api/auth/magic-link**  
Request magic link login.

**Request:**
```json
{
  "email": "user@example.com",
  "redirect_to": "/dashboard"
}
```

**Response (200 OK):**
```json
{
  "message": "Magic link sent to user@example.com. Check your inbox."
}
```

**GET /api/user/subscription**  
Get current user's subscription status (authenticated).

**Response (200 OK):**
```json
{
  "tier": "premium",
  "status": "active",
  "billing_period": "annual",
  "amount": "$80/year",
  "current_period_end": "2027-02-28T23:59:59Z",
  "cancel_at_period_end": false
}
```

**POST /api/user/subscription/cancel**  
Cancel subscription (effective at period end).

**Response (200 OK):**
```json
{
  "message": "Subscription will cancel on 2027-02-28.",
  "refund_policy": "No refunds for remaining time."
}
```

#### 4.1.5 Stripe Webhook Endpoint

**POST /api/webhooks/stripe**  
Handle Stripe subscription events.

**Request (Signed with Stripe Secret):**
```json
{
  "type": "customer.subscription.updated",
  "data": {
    "object": {
      "id": "sub_123",
      "customer": "cus_456",
      "status": "active",
      "current_period_end": 1709164799
    }
  }
}
```

**Response (200 OK):**
```json
{
  "received": true
}
```

**Handled Events:**
- `customer.subscription.created`
- `customer.subscription.updated`
- `customer.subscription.deleted`
- `invoice.payment_succeeded`
- `invoice.payment_failed`

---

## 5. Agent Pipeline

### 5.1 Discovery Agent

**Purpose:** Scrape Reddit, Twitter, and manual submissions to discover new AI tools.

**Technology:** Python + PRAW (Reddit) + Apify (Twitter) + FastAPI

**Schedule:** Every 6 hours (4x daily)

**Workflow:**
1. **Reddit Scraping** (r/MachineLearning, r/LocalLLaMA, r/artificial):
   - Fetch top 100 posts from last 24 hours
   - Filter posts containing GitHub links, product launches, demo videos
   - Extract tool name, URL, description from post title/body
   - Check for duplicates in database (URL exact match + fuzzy name match)
   - Insert new tools with `status=pending`, `source=reddit`, `priority=5`

2. **Twitter Monitoring** (via Apify Twitter Scraper):
   - Monitor #AITools, #MachineLearning hashtags
   - Track key influencers (e.g., @sama, @karpathy, @DrJimFan)
   - Extract tweets with tool links in last 12 hours
   - Same deduplication and insertion logic

3. **Manual Submissions**:
   - Process submissions from `/api/tools/discover` endpoint
   - Validate URL accessibility (HTTP 200 check)
   - Assign `priority=3` (lower than social discoveries)

**Output:** 50-100 tools discovered daily → `tools` table with `status=pending`

### 5.2 Scoring Agent

**Purpose:** Prioritize tools for testing based on community interest and category balance.

**Technology:** Python + LangChain + GPT-4

**Schedule:** Every 12 hours (2x daily, after discovery runs)

**Workflow:**
1. Fetch all `pending` tools from last 24 hours
2. Score each tool 0-10 based on:
   - Reddit upvotes (weight: 40%)
   - Twitter engagement (likes + retweets, weight: 30%)
   - Category diversity (prioritize underrepresented categories, weight: 20%)
   - Manual submission requests (weight: 10%)
3. Update `priority` field in `tools` table
4. Enqueue top 25 tools (highest priority) to testing queue

**Output:** Top 25 tools queued for testing with priority scores

### 5.3 Testing Agent

**Purpose:** Automated hands-on testing of tools to generate Red/Yellow/Green ratings.

**Technology:** Python + Playwright + Docker + GPT-4

**Execution:** Background jobs via BullMQ (Node.js) or Celery (Python)

**Workflow (per tool):**

1. **Environment Setup** (30 seconds):
   - Spin up fresh Docker container (Ubuntu 22.04 + Chrome + Playwright)
   - Mount testing scripts and LLM API credentials
   - Set 10-minute timeout

2. **Automated Testing** (5-8 minutes):
   - Navigate to tool URL via Playwright
   - Follow installation steps (detect via DOM analysis or README scraping)
   - Execute basic functionality test:
     - Code tools: Generate sample code snippet
     - Image tools: Generate test image
     - Data tools: Upload sample CSV, run analysis
     - API tools: Send test API request
   - Capture screenshots at each step
   - Log observations, errors, warnings

3. **Rating Generation** (1-2 minutes):
   - LLM analyzes test log and screenshots
   - Assigns rating based on criteria:
     - **Green**: Setup <5 min, core functionality works, no blocking errors
     - **Yellow**: Setup >5 min OR friction points OR limited use cases
     - **Red**: Broken, inaccessible, vaporware, or not functional
   - Generates one-sentence take explaining rating
   - Self-assesses confidence score (0-100)

4. **Storage**:
   - Insert into `ratings` table with `is_published=false`
   - Insert into `test_logs` table with JSONB log data
   - Upload screenshots to Supabase Storage
   - Update tool status to `tested`

5. **Container Cleanup**:
   - Terminate Docker container
   - Free resources for next test

**Parallelization:** Run 3-5 containers in parallel (limited by Railway CPU/RAM)

**Output:** 20-30 traffic-light ratings generated daily

### 5.4 Deep Review Agent

**Purpose:** Generate Wirecutter-style 1,500-word reviews for top 5 tools.

**Technology:** Python + LangChain + GPT-4 Turbo (128K context)

**Schedule:** After testing agent completes (12:00-16:00 daily)

**Workflow (per tool):**

1. **Tool Selection**:
   - Fetch all `green` ratings from last 24 hours
   - Prioritize by: confidence score, category diversity, community interest
   - Select top 5 tools

2. **Extended Testing** (30-40 minutes per tool):
   - Re-run testing agent with extended timeout (40 minutes)
   - Test 5+ use cases (vs. 1 in traffic-light test)
   - Run benchmarks where applicable (speed, accuracy, cost)
   - Compare against 2-3 competitor tools
   - Document edge cases, gotchas, compatibility issues

3. **Review Generation** (5-10 minutes):
   - LLM generates 13-section review (see PRD section 3.2.2):
     1. Quick Take
     2. What It Does
     3. Installation Timeline
     4. Use Cases (5+ scenarios)
     5. Benchmarks
     6. Strengths
     7. Weaknesses
     8. Gotchas
     9. Competitor Comparison
     10. Pricing Analysis
     11. Who Should Use This
     12. Who Should Skip This
     13. Verdict
   - Target: 1,200-1,800 words
   - Include: screenshots, code examples, test outputs

4. **Storage**:
   - Insert into `reviews` table with `is_published=false`
   - Generate SEO metadata (meta title, description, keywords)
   - Calculate word count and reading time

**Output:** 5 deep reviews generated daily, ready for editorial review

### 5.5 Agent Monitoring

**Metrics Tracked:**
- Discovery agent: Tools discovered per run, duplicates filtered
- Scoring agent: Average priority score, category distribution
- Testing agent: Success rate, average test duration, container failures
- Deep review agent: Average word count, generation time, error rate

**Alerting (via Maxim AI):**
- Discovery agent failure (no tools discovered in 12 hours)
- Testing agent failure rate >20%
- Deep review agent timeout (>60 minutes per review)
- Container resource exhaustion (CPU >90%, RAM >90%)

---

## 6. Integration Points

### 6.1 Reddit API (PRAW)

**Purpose:** Scrape AI tool announcements from r/MachineLearning, r/LocalLLaMA, r/artificial

**Authentication:** OAuth2 (client ID + secret)

**Rate Limits:** 60 requests/minute (free tier)

**Implementation:**
```python
import praw

reddit = praw.Reddit(
    client_id=os.getenv("REDDIT_CLIENT_ID"),
    client_secret=os.getenv("REDDIT_SECRET"),
    user_agent="AIWeekly/1.0"
)

# Fetch top posts from last 24 hours
for post in reddit.subreddit("MachineLearning").top(time_filter="day", limit=100):
    if any(keyword in post.title.lower() for keyword in ["tool", "release", "launch", "github"]):
        extract_tool_from_post(post)
```

**Fallback:** HTTP scraping if API rate limits hit (less reliable, requires proxy rotation)

### 6.2 Twitter/Apify Scraper

**Purpose:** Monitor Twitter for AI tool announcements

**Service:** Apify Twitter Scraper Actor

**Cost:** $49/mo (includes 100K tweets/month)

**Implementation:**
```python
from apify_client import ApifyClient

client = ApifyClient(token=os.getenv("APIFY_TOKEN"))

run_input = {
    "searchTerms": ["#AITools", "#MachineLearning"],
    "maxTweets": 500,
    "startDate": "2026-02-27",
    "endDate": "2026-02-28"
}

run = client.actor("apify/twitter-scraper").call(run_input=run_input)
for item in client.dataset(run["defaultDatasetId"]).iterate_items():
    extract_tool_from_tweet(item)
```

**Fallback:** Manual curation if Apify fails (admin submits tools via dashboard)

### 6.3 Resend Email API

**Purpose:** Send daily newsletters and transactional emails

**Authentication:** API key

**Rate Limits:** 50K emails/month free, then $1 per 10K emails

**Implementation:**
```python
import resend

resend.api_key = os.getenv("RESEND_API_KEY")

# Send newsletter
response = resend.Emails.send({
    "from": "AI Weekly <newsletter@aiweekly.com>",
    "to": ["user@example.com"],
    "subject": "AI Weekly: 25 Tools Tested Today",
    "html": newsletter_html,
    "tags": [{"name": "campaign", "value": "daily-newsletter"}]
})
```

**Deliverability Setup:**
- DKIM, SPF, DMARC configured via Resend dashboard
- Dedicated IP (optional, $50/mo, only if >50K subscribers)
- Bounce handling: Resend webhook → update user status
- Open/click tracking: Enabled via Resend settings

### 6.4 Stripe Integration

**Purpose:** Subscription billing, checkout, and customer portal

**Authentication:** API key (secret) + webhook signing secret

**Products & Prices:**
- Product: "AI Weekly Premium"
- Price 1: $10/month (monthly)
- Price 2: $80/year (annual, 33% discount)

**Checkout Flow:**
```javascript
// Frontend: Redirect to Stripe Checkout
const response = await fetch('/api/checkout/create-session', {
  method: 'POST',
  body: JSON.stringify({ priceId: 'price_monthly' })
});
const { sessionId } = await response.json();
const stripe = await loadStripe(process.env.NEXT_PUBLIC_STRIPE_KEY);
stripe.redirectToCheckout({ sessionId });
```

```python
# Backend: Create Checkout Session
import stripe

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

session = stripe.checkout.Session.create(
    payment_method_types=["card"],
    line_items=[{
        "price": "price_monthly",  # or price_annual
        "quantity": 1
    }],
    mode="subscription",
    success_url="https://aiweekly.com/welcome?session_id={CHECKOUT_SESSION_ID}",
    cancel_url="https://aiweekly.com/pricing",
    customer_email=user_email,
    metadata={"user_id": user_id}
)
```

**Webhook Handling:**
```python
@app.post("/api/webhooks/stripe")
async def stripe_webhook(request: Request):
    payload = await request.body()
    sig = request.headers.get("stripe-signature")
    
    event = stripe.Webhook.construct_event(
        payload, sig, os.getenv("STRIPE_WEBHOOK_SECRET")
    )
    
    if event["type"] == "customer.subscription.updated":
        subscription = event["data"]["object"]
        update_user_subscription(subscription["customer"], subscription["status"])
    
    return {"received": True}
```

**Customer Portal:**
- Stripe-hosted portal for managing subscriptions
- Link: `stripe.billing_portal.Session.create(customer=customer_id)`

### 6.5 Supabase Auth

**Purpose:** Magic link authentication (passwordless login)

**Flow:**
1. User enters email on login page
2. Frontend calls Supabase Auth API: `supabase.auth.signInWithOtp({ email })`
3. Supabase sends magic link email
4. User clicks link → redirected to app with session token
5. Frontend stores session in cookie/localStorage
6. Backend validates session via Supabase Auth API

**Implementation:**
```typescript
// Frontend: Request magic link
import { createClient } from '@supabase/supabase-js'

const supabase = createClient(
  process.env.NEXT_PUBLIC_SUPABASE_URL,
  process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY
)

const { error } = await supabase.auth.signInWithOtp({
  email: 'user@example.com',
  options: {
    emailRedirectTo: 'https://aiweekly.com/dashboard'
  }
})
```

```python
# Backend: Validate session
from supabase import create_client, Client

supabase: Client = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_SERVICE_KEY")
)

user = supabase.auth.get_user(access_token)
if user:
    # User authenticated
    pass
```

---

## 7. Deployment Architecture

### 7.1 Production Environment

```
┌──────────────────────────────────────────────────────────┐
│                    CLOUDFLARE CDN                         │
│  • Global edge caching (200+ locations)                  │
│  • DDoS protection (free, unlimited)                     │
│  • SSL/TLS termination                                   │
│  • Static asset caching (images, CSS, JS)                │
└────────────────────┬─────────────────────────────────────┘
                     │
                     v
┌──────────────────────────────────────────────────────────┐
│               VERCEL (Next.js Frontend)                   │
│  • Edge Functions (auth middleware, API routes)          │
│  • SSR for homepage, archive, tool pages                 │
│  • SSG for static tool pages (regenerate on publish)     │
│  • Auto-scaling (handles 10K concurrent users)           │
│  • Deployment: Git push → auto-deploy (CI/CD)            │
└────────┬──────────────────────────┬──────────────────────┘
         │                          │
         v                          v
┌────────────────────┐    ┌────────────────────────────────┐
│  SUPABASE (DB)     │    │  RAILWAY (Backend Services)    │
│                    │    │                                │
│ • Postgres 14      │    │ • Docker containers:           │
│ • 8GB RAM          │    │   - Discovery Agent (Python)   │
│ • 100GB storage    │    │   - Scoring Agent (Python)     │
│ • Connection pool  │    │   - Testing Agent (Docker)     │
│ • Daily backups    │    │   - Deep Review Agent (Python) │
│ • RLS enabled      │    │   - Email Queue (Node.js)      │
│                    │    │ • Auto-scaling: 1-4 containers │
│ • Supabase Storage │    │ • Deployment: Dockerfile       │
│   (S3-compatible)  │    └────────────────────────────────┘
│   - Screenshots    │
│   - Exports        │
└────────────────────┘
```

### 7.2 Scaling Strategy

**Year 1 (50K users, 2.5K premium):**
- Vercel Pro: $20/mo (handles 100K requests/day easily)
- Railway Hobby: $5/mo (1GB RAM, 1 vCPU, sufficient for MVP)
- Supabase Pro: $25/mo (8GB DB, 100GB storage, 500GB bandwidth)
- No CDN upgrades needed (Cloudflare Free tier sufficient)

**Year 3 (400K users, 20K premium):**
- Vercel Pro: $20/mo (no change, auto-scales)
- Railway Pro: $20/mo (4GB RAM, 4 vCPU for agent parallelization)
- Supabase Team: $599/mo (32GB DB, 500GB storage, 5TB bandwidth)
- Upstash Redis Pro: $50/mo (for caching and rate limiting)
- Typesense Cloud: $29/mo (dedicated search, faster than pg_trgm)

**Horizontal Scaling:**
- Testing agents: Add more Docker containers (Railway supports up to 10)
- Database: Supabase handles read replicas automatically on Team plan
- API: Vercel Edge Functions auto-scale globally

### 7.3 Monitoring & Observability

**Application Monitoring: Maxim AI (Free Tier)**
- Real-time error tracking
- Performance monitoring (API response times, page load times)
- Custom metrics (tools tested/day, ratings published, newsletter send rate)
- Alert rules:
  - API response time >2s for 5 minutes → Slack alert
  - Error rate >5% → Slack alert
  - Email delivery rate <90% → Slack alert

**Infrastructure Monitoring:**
- Vercel Analytics: Built-in (Web Vitals, page views, geo distribution)
- Railway Metrics: CPU, RAM, network usage per service
- Supabase Dashboard: Database size, connection count, query performance
- Uptime Monitoring: UptimeRobot (free, checks every 5 minutes)

**Log Aggregation:**
- Vercel: Edge function logs streamed to Datadog (optional, $15/mo)
- Railway: Container logs accessible via dashboard
- Supabase: Postgres logs retained 7 days (Pro plan)

### 7.4 CI/CD Pipeline

**Frontend (Vercel):**
1. Push to `main` branch → triggers Vercel deployment
2. Vercel runs: `npm run build` (Next.js build)
3. Run tests: `npm test` (unit tests via Jest)
4. Deploy to production (automatic)
5. Run Lighthouse CI for performance check

**Backend (Railway):**
1. Push to `main` branch → triggers Railway deployment
2. Railway builds Docker image from `Dockerfile`
3. Run tests: `pytest tests/` (unit + integration tests)
4. Deploy to production (automatic)
5. Health check: `/health` endpoint must return 200 within 30 seconds

**Database Migrations:**
- Supabase Migrations: Managed via Supabase CLI
- Migrations stored in `supabase/migrations/` directory
- Applied automatically on Railway service startup

---

## 8. Security & Scalability

### 8.1 Authentication & Authorization

**User Authentication:**
- Magic link login via Supabase Auth (no passwords stored)
- Session tokens: JWT with 30-day expiration
- Refresh tokens: Automatic renewal via Supabase SDK
- Session storage: HTTP-only cookies (XSS protection)

**API Authentication:**
- Public endpoints: Rate-limited by IP (100 req/min per IP)
- Internal endpoints: API key required (stored in environment variables)
- Admin endpoints: Supabase RLS (Row Level Security) + role check

**Row Level Security (RLS) Policies:**
```sql
-- Users can only read their own data
CREATE POLICY "Users can view own profile"
ON users FOR SELECT
USING (auth.uid() = id);

-- Premium users can access full reviews
CREATE POLICY "Premium users can view reviews"
ON reviews FOR SELECT
USING (
  is_published = true AND
  (auth.jwt() ->> 'subscription_tier')::text = 'premium'
);

-- Free users can view review previews only
CREATE POLICY "Free users can view review previews"
ON reviews FOR SELECT
USING (is_published = true);
```

### 8.2 Rate Limiting

**Implementation:** Upstash Redis + `express-rate-limit` (Node.js) or `slowapi` (Python)

**Limits:**
- Public API: 100 requests/min per IP
- Tool submission: 5 submissions/day per IP
- Magic link requests: 3 requests/hour per email
- Admin API: 1000 requests/min (internal only)

**Enforcement:**
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.get("/api/tools")
@limiter.limit("100/minute")
async def list_tools():
    # Fetch tools from database
    pass
```

### 8.3 Data Protection

**Encryption:**
- In transit: TLS 1.3 (enforced by Cloudflare + Vercel)
- At rest: AES-256 (Supabase default)
- Backups: Encrypted (Supabase automatic backups)

**PII Handling:**
- Email addresses: Encrypted in database (Supabase Vault)
- Payment data: Never stored (handled by Stripe)
- GDPR compliance: Data deletion API (`DELETE /api/user/delete-account`)

**Secrets Management:**
- Environment variables stored in Vercel/Railway dashboards
- API keys rotated quarterly
- Stripe webhook secret verified on every request

### 8.4 Database Indexing

**Indexes Created (see Section 3):**
- `idx_tools_status` → Fast filtering by test status
- `idx_tools_name_trgm` → Full-text search (trigram)
- `idx_ratings_published` → Newsletter composition queries
- `idx_subscriptions_period_end` → Renewal reminders

**Query Optimization:**
- Connection pooling: Supabase default (100 connections)
- Prepared statements: Prevent SQL injection + faster execution
- `EXPLAIN ANALYZE` run on all slow queries (>500ms)

### 8.5 Caching Strategy

**CDN Caching (Cloudflare):**
- Static assets: 1 year TTL (images, CSS, JS)
- Homepage: 5 minutes TTL (stale-while-revalidate)
- Tool pages: 1 hour TTL (regenerate on publish)

**Application Caching (Upstash Redis):**
- Tool archive queries: 5 minutes TTL
- User subscription status: 1 hour TTL
- Newsletter preview: 10 minutes TTL

**Database Caching:**
- PostgreSQL query cache: Enabled by default
- Materialized views: For analytics dashboard (refresh daily)

### 8.6 Scalability Targets

| Metric | Year 1 | Year 3 | Strategy |
|--------|--------|--------|----------|
| **Users** | 50K free, 2.5K premium | 400K free, 20K premium | Vercel auto-scales, DB connection pooling |
| **Daily Email Volume** | 50K emails/day | 400K emails/day | Resend scales automatically, batch sending |
| **Tools in Database** | 3,650 (10/day × 365) | 10,950 (30/day × 365) | PostgreSQL handles 10M+ rows easily |
| **API Requests** | 500K/month | 10M/month | Vercel Edge Functions auto-scale |
| **Storage (Screenshots)** | 50GB | 500GB | Supabase Storage scales automatically |
| **Testing Agent Throughput** | 30 tools/day | 100 tools/day | Horizontal scaling (10 Docker containers) |

---

## 9. Cost Estimation

### 9.1 Infrastructure Breakdown

| Service | Month 1 | Month 3 | Month 12 | Notes |
|---------|---------|---------|----------|-------|
| **Vercel Pro** | $20 | $20 | $20 | Fixed cost, auto-scales |
| **Railway** | $5 | $10 | $20 | Hobby → Pro as agent load increases |
| **Supabase Pro** | $25 | $25 | $25 | 8GB DB, 100GB storage, 500GB bandwidth |
| **Resend** | $0 | $20 | $20 | 50K emails free, then $1/10K |
| **Upstash Redis** | $0 | $0 | $10 | Free tier sufficient until Month 10 |
| **Apify (Twitter)** | $49 | $49 | $49 | Fixed cost for Twitter scraping |
| **OpenAI API** | $150 | $250 | $400 | Scales with review volume |
| **Domain + SSL** | $12 | $12 | $12 | Annual domain + Cloudflare Free SSL |
| **Monitoring (Maxim)** | $0 | $0 | $0 | Free tier sufficient Year 1 |
| **Stripe Fees** | -$145 | -$725 | -$7,250 | 2.9% + $0.30 per transaction (deducted from revenue) |
| **Total (excl. Stripe)** | **$261** | **$386** | **$556** | |
| **Revenue (Gross)** | $500 | $2,500 | $25,000 | MRR from premium subscriptions |
| **Net Margin** | **$94** | **$1,389** | **$17,194** | Revenue - Infrastructure - Stripe Fees |

### 9.2 Scaling Thresholds

**When to Upgrade:**
- **Railway Hobby → Pro ($5 → $20):** When testing agent queue exceeds 6 hours (Month 3)
- **Supabase Pro → Team ($25 → $599):** When database size >50GB or >10K connections/hour (Year 2)
- **Resend Free → Paid ($0 → $20):** When subscriber count >50K (Month 6-9)
- **Upstash Free → Pro ($0 → $10):** When Redis requests >10K/day (Month 10-12)

**Cost-Saving Measures:**
- Use Cloudflare Free tier indefinitely (sufficient for 1M+ page views/month)
- Leverage Supabase Storage instead of S3 (included in Pro plan)
- Optimize LLM API costs: Use GPT-4 Turbo (cheaper than GPT-4) and cache prompt responses
- Batch email sends (reduce API calls to Resend)

---

## 10. Technical Risks

### 10.1 API Dependencies

**Risk:** Reddit, Twitter, or OpenAI APIs become unavailable or rate-limited.

**Likelihood:** Medium (Reddit API has unstable history, Twitter API expensive)

**Impact:** High (blocks tool discovery or review generation)

**Mitigation:**
- **Reddit**: Implement HTTP scraping fallback (use rotating proxies if needed)
- **Twitter**: Use Apify (more reliable than direct API), manual curation as last resort
- **OpenAI**: Use Anthropic Claude as fallback LLM, pre-generate prompts to reduce API calls
- **Monitoring**: Alert if API error rate >5% for 10 minutes
- **Cache**: Store discovered tools locally for 7 days to survive API outages

### 10.2 Scraping Reliability

**Risk:** Reddit/Twitter change HTML structure, breaking scrapers.

**Likelihood:** Medium (happens 1-2x per year)

**Impact:** Medium (discovery pipeline stalled until fixed)

**Mitigation:**
- Use official APIs as primary source (PRAW for Reddit, Apify for Twitter)
- Implement scraper health checks (run test scrape every 6 hours, alert on failures)
- Maintain manual submission queue as backup (users can submit tools directly)
- Document scraper logic for fast debugging (README with HTML structure notes)

### 10.3 Docker Resource Limits

**Risk:** Testing agent containers exceed Railway's CPU/RAM limits, causing timeouts.

**Likelihood:** Medium (complex web apps can use >2GB RAM)

**Impact:** High (failed tests → no ratings published → newsletter empty)

**Mitigation:**
- Set hard limits per container: 2GB RAM, 2 vCPU, 60-minute timeout
- Implement retry logic: If test fails, retry 1x with higher timeout (90 minutes)
- Monitor resource usage: Alert if containers exceed 90% CPU/RAM for 5 minutes
- Graceful degradation: If container fails, mark tool as "untestable" and skip in newsletter
- Scale horizontally: Add more containers (Railway supports up to 10) instead of increasing per-container limits

### 10.4 Email Deliverability

**Risk:** Emails land in spam, reducing open rates below 20% (target: 30%).

**Likelihood:** Medium (common problem for new senders)

**Impact:** High (low engagement → poor product perception → churn)

**Mitigation:**
- **Domain Authentication**: DKIM, SPF, DMARC configured on Day 1
- **Warm-Up Period**: Gradually increase send volume (start 500/day, add 20%/day)
- **Content Quality**: Avoid spammy keywords ("free money", "click here"), use plain-text alternatives
- **Engagement Monitoring**: Track open rates daily, investigate drops >5%
- **Unsubscribe Hygiene**: Remove bounced emails immediately, honor unsubscribes within 24 hours
- **Dedicated IP** (if needed): Upgrade to dedicated IP ($50/mo) if open rates <25% after 30 days
- **Testing**: Send test emails to Gmail, Outlook, Yahoo before each newsletter

### 10.5 LLM Output Quality

**Risk:** AI-generated ratings/reviews contain errors, hallucinations, or inappropriate content.

**Likelihood:** Medium (LLMs occasionally hallucinate or misinterpret tool functionality)

**Impact:** High (incorrect ratings → user distrust → product failure)

**Mitigation:**
- **Human-in-the-Loop**: Admin reviews all ratings/reviews before publish (Epic 6)
- **Confidence Scoring**: LLM self-assesses confidence (0-100), flag ratings <70 for manual review
- **Test Log Transparency**: Publish full test logs so users can verify methodology
- **User Feedback**: "Flag incorrect rating" button on every tool page
- **Prompt Engineering**: Iteratively improve prompts based on failure analysis
- **Fallback to Manual**: If error rate >10%, pause automation and switch to manual curation

### 10.6 Database Performance

**Risk:** Slow queries as database grows (10K+ tools, 5K+ reviews).

**Likelihood:** Low (PostgreSQL handles millions of rows efficiently with proper indexing)

**Impact:** Medium (slow page loads → poor UX)

**Mitigation:**
- **Indexing**: Create indexes on all foreign keys and frequently queried columns (see Section 3)
- **Query Optimization**: Run `EXPLAIN ANALYZE` on slow queries, add indexes as needed
- **Connection Pooling**: Use Supabase's built-in pooling (100 connections)
- **Caching**: Cache tool archive queries in Redis (5-minute TTL)
- **Pagination**: Limit results to 25 per page (prevents full table scans)
- **Archival**: Soft-delete old test logs after 90 days (reduce table size)

### 10.7 Payment Failures

**Risk:** Stripe payment failures (expired cards, insufficient funds) → churn.

**Likelihood:** High (industry average: 10-15% of renewals fail)

**Impact:** Medium (revenue loss, but recoverable via retries)

**Mitigation:**
- **Automatic Retries**: Stripe retries failed payments 3x (every 3 days)
- **Dunning Emails**: Send reminder emails on payment failure (Day 1, Day 5, Day 9)
- **Graceful Downgrade**: After 9 days of failed retries, downgrade to free tier (don't delete account)
- **Update Payment Method**: Provide easy self-service portal (Stripe Customer Portal)
- **Monitoring**: Track payment failure rate, alert if >20%

---

## 11. Summary & Next Steps

### 11.1 Architecture Highlights

✅ **Microservices Design**: Decoupled frontend, backend, and agent services for independent scaling  
✅ **Cost-Conscious**: Leverages free tiers (Cloudflare, Upstash, Resend) and scales gradually  
✅ **Production-Ready**: Designed for 50K users Year 1, 400K Year 3 with horizontal scaling  
✅ **AI-Native**: LLM-powered discovery, testing, and review generation with human oversight  
✅ **Transparent**: Public test logs and rating methodology build user trust  
✅ **Secure**: Magic link auth, RLS, encrypted data, GDPR compliant  
✅ **Observable**: Monitoring, alerting, and logging at every layer  

### 11.2 Implementation Roadmap

**Phase 1 (Weeks 1-4): Foundation**
- Set up Vercel + Railway + Supabase accounts
- Create database schema (all 7 tables + indexes)
- Build Next.js homepage, tool archive, and tool detail pages
- Implement Supabase Auth (magic link login)

**Phase 2 (Weeks 5-8): Agent Pipeline**
- Build discovery agent (Reddit + manual submissions)
- Build testing agent (Docker + Playwright + GPT-4)
- Build scoring agent (priority calculation)
- Build deep review agent (extended testing + 13-section generation)

**Phase 3 (Weeks 9-10): Newsletter & Payments**
- Integrate Resend email service
- Build newsletter composition logic (free + premium tiers)
- Integrate Stripe (checkout + webhooks + customer portal)
- Implement paywall on deep reviews

**Phase 4 (Weeks 11-12): Admin & Launch**
- Build admin dashboard (ratings review, deep review editor)
- Populate database with 20 test tools + 5 deep reviews
- Beta testing (10 users, 7 days)
- Launch on May 21, 2026 (Wednesday, 7 AM ET)

### 11.3 Open Technical Decisions

1. **Testing Agent Implementation**: LLM-based (flexible) vs. rule-based (predictable)  
   **Recommendation**: LLM-based with human review (balances flexibility + quality)

2. **Job Queue**: BullMQ (Node.js) vs. Celery (Python)  
   **Recommendation**: Celery (better Python ecosystem integration, simpler deployment)

3. **Search**: PostgreSQL pg_trgm vs. Typesense  
   **Recommendation**: pg_trgm for Year 1-2, migrate to Typesense if search becomes bottleneck

4. **LLM Provider**: OpenAI GPT-4 vs. Anthropic Claude  
   **Recommendation**: GPT-4 Turbo (better function calling, proven track record)

---

**Architecture complete.** Document written to: `/Users/austenallred/clawd/bmad-factory/projects/aiweekly/planning-artifacts/architecture.md`

**Word Count**: 3,487 words

**Status**: Ready for development sprint planning.
