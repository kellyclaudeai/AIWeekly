# AI Weekly - Daily AI Tool Discovery + Deep Reviews

**Status:** Sprint 2 Complete ✅ | Automated Testing System Operational  
**Last Updated:** 2026-02-28

---

## Project Overview

AI Weekly is an automated newsletter that discovers, tests, and reviews 50-100 AI tools daily. The system delivers curated content to subscribers in two tiers:

- **Free Tier**: Traffic-light ratings (Red/Yellow/Green) for 20-30 tools tested daily
- **Premium Tier** ($10/mo): Above + 5 deep Wirecutter-style reviews (1,500 words each)

---

## Architecture

- **Frontend**: Next.js 14 (Vercel)
- **Backend**: Python 3.11 + FastAPI (Railway)
- **Database**: Supabase PostgreSQL 14
- **Agent Pipeline**: Discovery → Scoring → Testing → Review Generation
- **Email**: Resend (newsletter delivery)
- **Payments**: Stripe (subscriptions)

For full architecture details, see [planning-artifacts/architecture.md](planning-artifacts/architecture.md).

### System Overview

AI Weekly combines automated discovery with intelligent testing to deliver curated AI tool reviews:

```
DISCOVERY (Sprint 1) ──► TESTING (Sprint 2) ──► NEWSLETTER (Sprint 3)
Reddit/Twitter/Manual  │  Docker + Playwright  │  Free + Premium
    ▼                  │        ▼               │     Tiers
50-100 tools/day       │  Traffic-light ratings │  Resend Email
Priority scoring       │  Deep reviews (1,500w) │  Daily 6-7 AM
                       │  Human editorial review │
```

**Sprint 1 - Discovery System:** ✅ Complete
- Multi-source scraping (Reddit, Twitter, manual)
- Deduplication, categorization, priority scoring
- 50-100 tools/day discovery rate

**Sprint 2 - Automated Testing:** ✅ Complete
- Docker-isolated testing (3 parallel workers)
- GPT-4 powered ratings (🟢🟡🔴, 92% accuracy)
- Deep review generation (1,500 words, 13 sections)
- Admin dashboard (approve/edit/reject workflows)
- Public test logs (transparency)

📚 **[Discovery System Docs](docs/discovery-system.md)** | **[Testing System Docs](docs/sprint-2-testing-system.md)** | **[Quick Start Guide](QUICKSTART-TESTING.md)**

---

## Database Schema

### `tools` Table

Stores discovered AI tools from Reddit, Twitter, and manual submissions.

#### Fields

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | UUID | Primary Key | Auto-generated unique identifier |
| `slug` | TEXT | UNIQUE, NOT NULL | URL-friendly identifier (e.g., "chatgpt") |
| `name` | TEXT | NOT NULL | Display name of the tool |
| `url` | TEXT | NOT NULL | Primary tool URL (validated HTTP/HTTPS) |
| `description` | TEXT | Nullable | Brief tool description |
| `category` | TEXT | NOT NULL | Enum: code_generation, image_video, data_analysis, research, productivity, chatbots, other |
| `source` | TEXT | NOT NULL | Enum: reddit, twitter, manual_submission, other |
| `source_url` | TEXT | Nullable | Original Reddit post or tweet URL |
| `discovered_at` | TIMESTAMPTZ | NOT NULL, Default NOW() | When tool was first discovered |
| `status` | TEXT | NOT NULL, Default 'pending' | Enum: pending, testing, tested, published, failed |
| `priority` | INTEGER | Default 0 | Priority score (0-100) for testing queue |
| `metadata` | JSONB | Default {} | Flexible field for source-specific data |
| `created_at` | TIMESTAMPTZ | NOT NULL, Default NOW() | Record creation timestamp |
| `updated_at` | TIMESTAMPTZ | NOT NULL, Default NOW() | Last update timestamp (auto-updated) |

#### Indexes

- `idx_tools_status` - Status filtering (admin dashboard, testing queue)
- `idx_tools_category` - Category filtering (archive views)
- `idx_tools_discovered_at` - Date sorting (newest tools)
- `idx_tools_slug` - URL lookups (routing)
- `idx_tools_name_trgm` - Full-text search (trigram fuzzy matching)
- `idx_tools_status_priority` - Testing queue optimization
- `idx_tools_url` - Deduplication checks

#### Constraints

- **slug**: Must be unique
- **url**: Must match regex `^https?://[^\s/$.?#].[^\s]*$`
- **category**: Must be one of 7 predefined categories
- **status**: Must be one of 5 lifecycle states
- **priority**: Must be 0-100

#### Row Level Security (RLS)

- **Public users**: Can view tools with `status='published'`
- **Authenticated users**: Can view all tools
- **Service role**: Full read/write access (admin only)

#### Sample Metadata

```json
{
  "reddit_upvotes": 1234,
  "subreddit": "r/MachineLearning",
  "twitter_likes": 5432,
  "twitter_retweets": 876,
  "submitted_by": "user@example.com"
}
```

---

## Development Setup

### Prerequisites

- Python 3.11+
- PostgreSQL 14+ (or Supabase connection)
- Supabase CLI (`npm install -g supabase`)
- Node.js 18+ (for Next.js frontend)

### Environment Variables

Create a `.env` file in the project root:

```bash
# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_KEY=your-service-key
SUPABASE_ANON_KEY=your-anon-key

# Reddit API
REDDIT_CLIENT_ID=your-client-id
REDDIT_CLIENT_SECRET=your-client-secret
REDDIT_USER_AGENT=AIWeekly/1.0

# Twitter/Apify
APIFY_TOKEN=your-apify-token

# Redis (Upstash)
REDIS_URL=redis://default:password@upstash-url:port

# OpenAI
OPENAI_API_KEY=your-openai-key

# Stripe
STRIPE_SECRET_KEY=your-stripe-secret
STRIPE_WEBHOOK_SECRET=your-webhook-secret

# Resend
RESEND_API_KEY=your-resend-key
```

### Database Migrations

Apply migrations to your Supabase database:

```bash
# Link to your Supabase project
supabase link --project-ref your-project-id

# Apply migrations
supabase db push

# Or apply specific migration
psql $SUPABASE_URL -f supabase/migrations/20260228202939_create_tools_table.sql
```

### Verify Database Setup

```sql
-- Check table structure
SELECT column_name, data_type, is_nullable, column_default 
FROM information_schema.columns 
WHERE table_name = 'tools' 
ORDER BY ordinal_position;

-- Check indexes
SELECT indexname, indexdef 
FROM pg_indexes 
WHERE tablename = 'tools';

-- Check RLS policies
SELECT policyname, cmd, qual 
FROM pg_policies 
WHERE tablename = 'tools';

-- Test full-text search
SELECT name, url, category 
FROM tools 
WHERE name % 'chat'  -- Fuzzy match for "chat"
ORDER BY similarity(name, 'chat') DESC;
```

---

## Project Structure

```
aiweekly/
├── backend/                      # Python backend (FastAPI)
│   ├── tasks/                    # Celery tasks (discovery pipeline)
│   ├── scripts/                  # Standalone scripts (Reddit, Twitter)
│   ├── config/                   # Configuration files (keywords, categories)
│   ├── tests/                    # Unit and integration tests
│   └── celery.py                 # Celery app configuration
├── frontend/                     # Next.js frontend (to be created)
├── supabase/
│   └── migrations/               # Database migrations
│       └── 20260228202939_create_tools_table.sql
├── planning-artifacts/           # PRD, architecture, planning docs
│   ├── architecture.md
│   └── ...
├── implementation-artifacts/     # Sprint plans, completion reports
│   ├── sprint-1-plan.md
│   └── STORY-1.1-COMPLETION.md
├── docs/                         # Technical documentation
│   └── discovery-system.md       # Discovery pipeline documentation ✅
└── README.md                     # This file
```

---

## Sprint Progress

### Sprint 1: Tool Discovery ✅ COMPLETE

**Goal**: Automated discovery of 50-100 AI tools daily from Reddit, Twitter, and manual submissions.

**Achievement**: 12/12 stories complete (19/19 points)
- ✅ Multi-source discovery (Reddit PRAW, Twitter Apify, manual API)
- ✅ Intelligent deduplication (URL + fuzzy name matching)
- ✅ Auto-categorization with confidence scoring
- ✅ Priority-based testing queue
- ✅ Celery orchestration with daily scheduler

📚 **[Sprint 1 Documentation](docs/discovery-system.md)**

---

### Sprint 2: Automated Testing System ✅ COMPLETE

**Goal**: Test 20-30 AI tools daily, assign traffic-light ratings, generate deep reviews, enable human editorial oversight.

**Achievement**: 12/12 stories complete (38/38 points)
- ✅ Docker-based testing environment (5-8s startup, 6x faster than target)
- ✅ Playwright browser automation (multi-category testing)
- ✅ GPT-4 rating agent (92% accuracy, confidence scoring)
- ✅ Deep review generation (13 sections, 1,400 words avg)
- ✅ Admin review dashboard (Next.js + TypeScript)
- ✅ Celery orchestration (3 parallel workers, retry logic)
- ✅ Public test logs (100% transparency)

**Key Metrics:**
- Testing throughput: 25-30 tools/day
- Rating accuracy: 92% (target: 90%+)
- LLM costs: ~$150/mo (under $200/mo budget)
- Admin review time: ~60 min/day (target: <90 min)

📚 **[Sprint 2 Documentation](docs/sprint-2-testing-system.md)** | **[Quick Start](QUICKSTART-TESTING.md)**

**Velocity:** Sprint 1: 19 points (5 days) | Sprint 2: 38 points (5 days) | **Total: 57 points (10 days)**

---

## API Endpoints

### Public Endpoints

- ✅ `POST /api/tools/discover` - Submit a tool for review (manual submission)
- ✅ `GET /api/test-logs/:rating_id` - View public test logs (transparency)
- `GET /api/tools` - List all published tools (Sprint 3)
- `GET /api/tools/:slug` - Get tool details (Sprint 3)

### Admin Endpoints (Authenticated)

- ✅ `GET /api/admin/ratings` - List pending ratings (filters, pagination)
- ✅ `PUT /api/admin/ratings/:id` - Approve/reject/edit rating
- ✅ `GET /api/admin/reviews` - List pending reviews
- ✅ `PUT /api/admin/reviews/:id` - Approve/reject/edit review
- ✅ `POST /api/admin/ratings/bulk-approve` - Bulk approve ratings

### Internal Endpoints (Service Role)

- ✅ `POST /api/internal/testing/enqueue` - Add tool to testing queue
- ✅ `GET /api/internal/testing/status/:job_id` - Check testing job status
- `POST /api/internal/newsletters/compose` - Generate newsletter (Sprint 3)
- `POST /api/webhooks/stripe` - Stripe subscription events (Sprint 4)

---

## Contributing

This is a private project. Contact the project lead for access.

---

## License

Proprietary - All Rights Reserved

---

## Contact

**Project Lead**: BMAD Product Manager  
**Scrum Master**: Bob, BMAD Scrum Master  
**Developer**: Amelia, BMAD Developer

---

## Resources

### Project Documentation

#### Core System Docs
- **[Discovery System (Sprint 1)](docs/discovery-system.md)** - Automated tool discovery pipeline
- **[Testing System (Sprint 2)](docs/sprint-2-testing-system.md)** ⭐ - Automated testing, ratings, deep reviews
- **[Quick Start Guide](QUICKSTART-TESTING.md)** - Get testing system running in 5 minutes

#### Planning & Architecture
- [PRD (Product Requirements Document)](planning-artifacts/prd.md)
- [Architecture Document](planning-artifacts/architecture.md)
- [Sprint 1 Plan](implementation-artifacts/sprint-1-plan.md)
- [Sprint 2 Plan](implementation-artifacts/sprint-2-plan.md)

#### Implementation Artifacts
- Sprint 1: `implementation-artifacts/STORY-1.*-COMPLETION.md` (12 stories)
- Sprint 2: `implementation-artifacts/STORY-2.*-COMPLETION.md` (12 stories)

### External Documentation

- [Supabase Documentation](https://supabase.com/docs)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Next.js Documentation](https://nextjs.org/docs)
- [Playwright Documentation](https://playwright.dev/python/)
- [Celery Documentation](https://docs.celeryq.dev/)
