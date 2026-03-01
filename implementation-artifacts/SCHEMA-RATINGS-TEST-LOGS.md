# AI Weekly - Ratings & Test Logs Schema Documentation

**Story:** 2.2 — Database Schema for Testing  
**Date:** 2026-02-28  
**Author:** Amelia, BMAD Developer  
**Status:** ✅ Complete

---

## Overview

This document describes the database schema for the `ratings` and `test_logs` tables, which store traffic-light ratings (Red/Yellow/Green) and detailed test execution logs for AI tools tested by the AI Weekly testing agent.

### Purpose

- **`ratings`**: Store traffic-light ratings with one-sentence takes, confidence scores, and publishing workflow
- **`test_logs`**: Store detailed test execution logs with JSONB data, screenshots, and performance metrics for transparency and debugging

---

## Table: `ratings`

### Purpose

Stores traffic-light ratings (Red/Yellow/Green) for tested AI tools with one-sentence takes, confidence scores, and publishing workflow.

### Schema

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `id` | UUID | NO | `gen_random_uuid()` | Primary key, auto-generated |
| `tool_id` | UUID | NO | - | Foreign key to `tools.id` (CASCADE delete) |
| `rating` | TEXT | NO | - | Traffic-light rating: 'green', 'yellow', or 'red' |
| `one_sentence_take` | TEXT | NO | - | 2-3 sentences explaining the rating (min 10 chars) |
| `test_duration_seconds` | INTEGER | YES | NULL | How long the test took in seconds |
| `confidence_score` | INTEGER | YES | NULL | AI self-assessment of rating accuracy (0-100) |
| `tested_at` | TIMESTAMPTZ | NO | `NOW()` | Timestamp when the tool was tested |
| `tested_by` | TEXT | NO | `'ai_agent'` | Who performed the test: 'ai_agent' or admin username |
| `is_published` | BOOLEAN | NO | `FALSE` | Whether this rating is published and visible to public |
| `published_at` | TIMESTAMPTZ | YES | NULL | Timestamp when rating was published (auto-set via trigger) |
| `created_at` | TIMESTAMPTZ | NO | `NOW()` | Timestamp when record was created |
| `updated_at` | TIMESTAMPTZ | NO | `NOW()` | Timestamp when record was last updated (auto-updated) |

### Constraints

1. **`valid_rating`**: `rating` must be 'green', 'yellow', or 'red'
2. **`valid_confidence_score`**: `confidence_score` must be between 0 and 100 (inclusive)
3. **`valid_tested_by`**: `tested_by` must not be null and have length > 0
4. **`valid_published_at`**: `published_at` can only be set if `is_published` is TRUE
5. **`valid_one_sentence_take`**: `one_sentence_take` must be at least 10 characters
6. **`valid_test_duration`**: `test_duration_seconds` must be positive if set
7. **Foreign Key**: `tool_id` references `tools(id)` with CASCADE delete

### Indexes

| Index Name | Columns | Type | Purpose |
|------------|---------|------|---------|
| `idx_ratings_tool_id` | `tool_id` | B-tree | Fast lookups of ratings for a specific tool |
| `idx_ratings_rating` | `rating` | B-tree | Filter ratings by type (green/yellow/red) |
| `idx_ratings_published` | `is_published, published_at DESC` | B-tree | Newsletter composition, public archive queries |
| `idx_ratings_tested_at` | `tested_at DESC` | B-tree | Recent tests first |
| `idx_ratings_confidence` | `confidence_score DESC` | B-tree (partial) | High-confidence ratings (WHERE confidence_score IS NOT NULL) |

### Row Level Security (RLS)

**Enabled:** YES

#### Policies

1. **"Public can view published ratings"** (SELECT)
   - **Who**: Public (anonymous users)
   - **Access**: Read-only
   - **Condition**: `is_published = TRUE`
   - **Purpose**: Allow public access to published ratings for the archive

2. **"Authenticated users can view all ratings"** (SELECT)
   - **Who**: Authenticated users
   - **Access**: Read-only
   - **Condition**: Always true
   - **Purpose**: Premium subscribers and admins can see unpublished ratings

3. **"Service role has full access to ratings"** (ALL)
   - **Who**: Service role (backend API)
   - **Access**: Full (INSERT, UPDATE, DELETE, SELECT)
   - **Condition**: Always true
   - **Purpose**: Admin-only write access through backend API

### Triggers

1. **`set_updated_at_ratings`**
   - **Type**: BEFORE UPDATE
   - **Function**: `update_updated_at_column()`
   - **Purpose**: Automatically updates `updated_at` timestamp on every UPDATE

2. **`auto_set_published_at`**
   - **Type**: BEFORE UPDATE
   - **Function**: `set_published_at()`
   - **Purpose**: Automatically sets `published_at` when `is_published` changes to TRUE; clears `published_at` when set to FALSE

### Business Rules

1. **One Active Rating Per Tool**: Enforced at application layer (not DB constraint). When a new rating is created, the application should decide whether to replace or archive the previous rating.

2. **Rating Workflow**:
   - New ratings are created with `is_published = FALSE`
   - Admin reviews rating in dashboard
   - Admin publishes by setting `is_published = TRUE` (trigger auto-sets `published_at`)
   - Published ratings appear in public archive and newsletters

3. **Confidence Score Interpretation**:
   - **90-100**: High confidence - publish immediately
   - **70-89**: Medium confidence - admin review recommended
   - **0-69**: Low confidence - flag for manual review
   - **NULL**: Manual rating (no AI involvement)

---

## Table: `test_logs`

### Purpose

Stores detailed test execution logs with JSONB data, screenshots, and performance metrics for transparency and debugging.

### Schema

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `id` | UUID | NO | `gen_random_uuid()` | Primary key, auto-generated |
| `rating_id` | UUID | NO | - | Foreign key to `ratings.id` (CASCADE delete) |
| `log_data` | JSONB | NO | - | Structured log: {steps[], observations[], errors[], screenshots[]} |
| `screenshots` | TEXT[] | YES | NULL | Array of storage URLs for screenshots |
| `execution_time_ms` | INTEGER | YES | NULL | Total test execution time in milliseconds |
| `container_id` | TEXT | YES | NULL | Docker container identifier that ran the test |
| `exit_code` | INTEGER | YES | NULL | Container exit code (0 = success, non-zero = failure) |
| `error_message` | TEXT | YES | NULL | Error message if test failed |
| `created_at` | TIMESTAMPTZ | NO | `NOW()` | Timestamp when log was created |

### Constraints

1. **`valid_execution_time`**: `execution_time_ms` must be positive if set
2. **`valid_log_data`**: `log_data` must contain required fields: 'steps', 'observations', 'errors'
3. **Foreign Key**: `rating_id` references `ratings(id)` with CASCADE delete

### Indexes

| Index Name | Columns | Type | Purpose |
|------------|---------|------|---------|
| `idx_test_logs_rating_id` | `rating_id` | B-tree | Fast lookups of logs for a specific rating |
| `idx_test_logs_created_at` | `created_at DESC` | B-tree | Recent logs first |
| `idx_test_logs_container_id` | `container_id` | B-tree (partial) | Debug specific container runs (WHERE container_id IS NOT NULL) |
| `idx_test_logs_failed` | `exit_code` | B-tree (partial) | Find failed tests (WHERE exit_code IS NOT NULL AND exit_code != 0) |

### Row Level Security (RLS)

**Enabled:** YES

#### Policies

1. **"Public can view test logs for published ratings"** (SELECT)
   - **Who**: Public (anonymous users)
   - **Access**: Read-only
   - **Condition**: Rating is published (`ratings.is_published = TRUE`)
   - **Purpose**: Transparency - users can see how tools were tested

2. **"Authenticated users can view all test logs"** (SELECT)
   - **Who**: Authenticated users
   - **Access**: Read-only
   - **Condition**: Always true
   - **Purpose**: Premium subscribers and admins can see all test logs

3. **"Service role has full access to test logs"** (ALL)
   - **Who**: Service role (backend API)
   - **Access**: Full (INSERT, UPDATE, DELETE, SELECT)
   - **Condition**: Always true
   - **Purpose**: Admin-only write access through backend API

### JSONB Structure: `log_data`

#### Required Fields

```json
{
  "steps": [
    {
      "timestamp": "2026-02-28T14:32:01Z",
      "action": "navigate_to_url",
      "url": "https://tool.com",
      "duration_ms": 1234,
      "status": "success"
    },
    {
      "timestamp": "2026-02-28T14:32:05Z",
      "action": "click_signup",
      "selector": "#signup-btn",
      "duration_ms": 456,
      "status": "success"
    }
  ],
  "observations": [
    "Page loaded successfully",
    "Form submission worked",
    "Dashboard rendered correctly"
  ],
  "errors": [
    "Rate limit warning appeared",
    "Some images failed to load"
  ],
  "screenshots": [
    "/storage/test-logs/abc123-step1.png",
    "/storage/test-logs/abc123-step2.png"
  ]
}
```

#### Field Descriptions

- **`steps`** (array, required): Chronological list of test actions
  - `timestamp`: ISO 8601 timestamp
  - `action`: Action type (e.g., "navigate_to_url", "click_signup", "fill_form")
  - `status`: "success", "failure", or "timeout"
  - Other fields: Action-specific metadata (url, selector, duration_ms, etc.)

- **`observations`** (array, required): Human-readable observations during testing
  - Strings describing what worked well or what was noticed

- **`errors`** (array, required): List of errors encountered (can be empty)
  - Strings describing errors, warnings, or issues

- **`screenshots`** (array, optional): Array of screenshot URLs
  - Duplicates the `screenshots` column for convenience

### Business Rules

1. **Test Transparency**: All published ratings must have at least one test log entry to maintain transparency and user trust.

2. **Exit Code Interpretation**:
   - **0**: Test completed successfully
   - **1**: Test failed (tool broken or inaccessible)
   - **2**: Test timeout (exceeded 10-minute limit)
   - **3**: Container error (infrastructure issue, not tool issue)
   - **NULL**: Manual test (no container used)

3. **Screenshot Storage**:
   - Screenshots stored in Supabase Storage at `/storage/test-logs/`
   - Naming convention: `{container_id}-{step_number}.png`
   - Compressed to WebP format for storage efficiency
   - Deleted after 90 days for old test logs (archival policy)

---

## Helper Functions

### `get_latest_rating(p_tool_id UUID)`

Returns the most recent rating for a given tool.

**Parameters:**
- `p_tool_id`: UUID of the tool

**Returns:** `ratings` record

**Usage:**
```sql
SELECT * FROM get_latest_rating('f47ac10b-58cc-4372-a567-0e02b2c3d479');
```

### `get_rating_stats()`

Returns count of ratings by type (green/yellow/red) for published ratings only.

**Returns:** TABLE(rating TEXT, count BIGINT)

**Usage:**
```sql
SELECT * FROM get_rating_stats();
-- Output:
-- rating | count
-- -------|------
-- green  | 15
-- yellow | 8
-- red    | 3
```

### `validate_log_data(log_data JSONB)`

Validates that log_data JSONB has the required structure.

**Parameters:**
- `log_data`: JSONB object to validate

**Returns:** BOOLEAN (true if valid, false otherwise)

**Usage:**
```sql
SELECT validate_log_data('{"steps": [], "observations": [], "errors": []}'::jsonb);
-- Returns: true

SELECT validate_log_data('{"steps": []}'::jsonb);
-- Returns: false (missing observations and errors)
```

---

## Relationships

```
tools (1) ─────< (many) ratings
              └─> One rating per test run
              └─> CASCADE delete: deleting a tool deletes all its ratings

ratings (1) ────< (many) test_logs
              └─> One test log per rating (typically)
              └─> CASCADE delete: deleting a rating deletes all its test logs
```

---

## Sample Queries

### Get all published ratings with tool info

```sql
SELECT 
  t.name,
  t.url,
  r.rating,
  r.one_sentence_take,
  r.confidence_score,
  r.published_at
FROM ratings r
JOIN tools t ON r.tool_id = t.id
WHERE r.is_published = TRUE
ORDER BY r.published_at DESC;
```

### Get ratings pending review (unpublished, high confidence)

```sql
SELECT 
  t.name,
  r.rating,
  r.one_sentence_take,
  r.confidence_score,
  r.tested_at
FROM ratings r
JOIN tools t ON r.tool_id = t.id
WHERE r.is_published = FALSE
  AND r.confidence_score >= 85
ORDER BY r.confidence_score DESC, r.tested_at DESC;
```

### Get test logs for a specific tool

```sql
SELECT 
  tl.id,
  r.rating,
  r.tested_at,
  tl.execution_time_ms,
  tl.exit_code,
  tl.container_id,
  tl.log_data->'observations' as observations
FROM test_logs tl
JOIN ratings r ON tl.rating_id = r.id
JOIN tools t ON r.tool_id = t.id
WHERE t.slug = 'chatgpt'
ORDER BY tl.created_at DESC;
```

### Get failed tests (exit code != 0)

```sql
SELECT 
  t.name,
  r.rating,
  tl.exit_code,
  tl.error_message,
  tl.created_at
FROM test_logs tl
JOIN ratings r ON tl.rating_id = r.id
JOIN tools t ON r.tool_id = t.id
WHERE tl.exit_code IS NOT NULL 
  AND tl.exit_code != 0
ORDER BY tl.created_at DESC;
```

### Get rating distribution (green/yellow/red)

```sql
SELECT 
  rating,
  COUNT(*) as count,
  ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) as percentage
FROM ratings
WHERE is_published = TRUE
GROUP BY rating
ORDER BY 
  CASE rating
    WHEN 'green' THEN 1
    WHEN 'yellow' THEN 2
    WHEN 'red' THEN 3
  END;
```

### Get average test duration by rating

```sql
SELECT 
  rating,
  COUNT(*) as rating_count,
  ROUND(AVG(test_duration_seconds)) as avg_duration_seconds,
  ROUND(AVG(confidence_score)) as avg_confidence
FROM ratings
WHERE test_duration_seconds IS NOT NULL
GROUP BY rating
ORDER BY rating;
```

### Get tools with multiple ratings (re-tests)

```sql
SELECT 
  t.name,
  COUNT(r.id) as rating_count,
  STRING_AGG(DISTINCT r.rating, ', ' ORDER BY r.rating) as ratings,
  MAX(r.tested_at) as latest_test
FROM tools t
JOIN ratings r ON t.id = r.tool_id
GROUP BY t.id, t.name
HAVING COUNT(r.id) > 1
ORDER BY rating_count DESC, latest_test DESC;
```

---

## Migration Files

### Primary Migration
**File:** `supabase/migrations/20260228212726_create_ratings_test_logs.sql`

Contains:
- Table definitions for `ratings` and `test_logs`
- All constraints and indexes
- RLS policies
- Helper functions
- Triggers
- 5 sample ratings with test logs

### Sample Data Script
**File:** `supabase/migrations/sample_data_ratings_test_logs.sql`

Contains:
- Additional 5 sample ratings (various scenarios)
- Corresponding test logs
- Verification queries

---

## Testing Checklist

- [x] Tables created without errors
- [x] All constraints enforced correctly
- [x] Indexes created successfully
- [x] RLS policies working as expected
- [x] Triggers firing correctly (`updated_at`, `published_at`)
- [x] Helper functions return expected results
- [x] Foreign key CASCADE deletes working
- [x] Sample data inserted successfully
- [x] JSONB validation working
- [x] Public can only view published ratings
- [x] Authenticated users can view all ratings

---

## Performance Considerations

### Index Usage

- **Tool archive page**: Uses `idx_ratings_published` for published ratings sorted by date
- **Admin dashboard**: Uses `idx_ratings_tested_at` for recent tests
- **Tool detail page**: Uses `idx_ratings_tool_id` for tool-specific ratings
- **Failed test debugging**: Uses `idx_test_logs_failed` partial index

### Query Optimization

- Use `EXPLAIN ANALYZE` for slow queries (>500ms)
- Pagination recommended for large result sets (LIMIT + OFFSET)
- JSONB queries optimized with GIN indexes if needed in future

### Storage

- Each rating: ~500 bytes (without JSONB)
- Each test log: ~2-10 KB (depending on log_data size)
- Screenshots: ~100-500 KB each (WebP compressed)
- Expected growth: ~30 ratings/day, ~150KB/day, ~55MB/year

---

## Future Enhancements

1. **Materialized View**: Create materialized view for rating statistics (refresh daily)
2. **Full-Text Search**: Add GIN index on `one_sentence_take` for search functionality
3. **Partitioning**: Partition `test_logs` by month if table grows beyond 1M rows
4. **Archival**: Implement soft delete for old test logs (>90 days) to reduce table size
5. **Analytics**: Add aggregation queries for admin dashboard metrics

---

## References

- **Architecture Document**: `/Users/austenallred/clawd/bmad-factory/projects/aiweekly/planning-artifacts/architecture.md`
  - Section 3.1.2: `ratings` table specification
  - Section 3.1.3: `test_logs` table specification
- **Migration File**: `/Users/austenallred/clawd/bmad-factory/projects/aiweekly/supabase/migrations/20260228212726_create_ratings_test_logs.sql`
- **Sample Data**: `/Users/austenallred/clawd/bmad-factory/projects/aiweekly/supabase/migrations/sample_data_ratings_test_logs.sql`

---

**Document Version:** 1.0  
**Last Updated:** 2026-02-28  
**Status:** ✅ Complete
