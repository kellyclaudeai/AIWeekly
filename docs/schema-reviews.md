# Reviews Table Schema Documentation

**Story:** 2.7 — Review Content Storage  
**Created:** 2026-02-28  
**Database:** Supabase (PostgreSQL)

## Overview

The `reviews` table stores deep review content (1,500-word evaluations) for AI tools. Each review contains markdown and optional HTML content, with automatic word count tracking and a publishing workflow. Reviews are linked to tools via foreign key and include Row Level Security (RLS) policies for public read access on published content and admin-only write access.

## Table Structure

### reviews

| Column | Type | Constraints | Default | Description |
|--------|------|-------------|---------|-------------|
| `id` | UUID | PRIMARY KEY | `gen_random_uuid()` | Unique identifier for the review |
| `tool_id` | UUID | NOT NULL, FOREIGN KEY | - | References `tools.id` (CASCADE delete) |
| `content_markdown` | TEXT | NOT NULL, CHECK (length >= 100) | - | Full review content in Markdown format |
| `content_html` | TEXT | - | - | Rendered HTML version (optional) |
| `word_count` | INTEGER | CHECK (> 0 or NULL) | - | Auto-calculated from content_markdown |
| `author` | TEXT | NOT NULL, CHECK (length > 0) | `'ai_agent'` | Author: "ai_agent" or admin username |
| `is_published` | BOOLEAN | - | `FALSE` | Publication status flag |
| `published_at` | TIMESTAMPTZ | - | - | Publication timestamp (auto-set via trigger) |
| `created_at` | TIMESTAMPTZ | NOT NULL | `NOW()` | Record creation timestamp |
| `updated_at` | TIMESTAMPTZ | NOT NULL | `NOW()` | Auto-updated on modification |

## Relationships

```
tools (1) ─────< (M) reviews
```

- **One-to-Many**: Each tool can have multiple reviews (though application layer enforces one review per tool)
- **CASCADE DELETE**: Deleting a tool automatically deletes associated reviews

## Indexes

| Index Name | Columns | Type | Purpose |
|------------|---------|------|---------|
| `idx_reviews_tool_id` | `tool_id` | B-tree | Fast lookups of reviews for a specific tool |
| `idx_reviews_published` | `is_published, published_at DESC` | B-tree | Filter published reviews, sorted by date |
| `idx_reviews_published_at` | `published_at DESC` WHERE `published_at IS NOT NULL` | Partial B-tree | Sort published reviews by date |

## Constraints

### Data Validation

1. **Content Length**: `content_markdown` must be at least 100 characters (ensures meaningful content)
2. **Word Count**: Must be positive if set (auto-calculated, should never be invalid)
3. **Author**: Cannot be empty string
4. **Published Consistency**: `published_at` can only be set when `is_published = TRUE`

### Foreign Keys

- `tool_id` → `tools.id` with `ON DELETE CASCADE`
  - Ensures referential integrity
  - Automatically removes reviews when parent tool is deleted

## Row Level Security (RLS)

RLS is **enabled** on the `reviews` table with three policies:

### 1. Public Read Access (Published Reviews)

```sql
CREATE POLICY "Public can view published reviews"
  ON reviews FOR SELECT
  USING (is_published = TRUE);
```

**Purpose**: Allow anonymous users to read published reviews (for public archive, newsletter)

### 2. Authenticated Read Access (All Reviews)

```sql
CREATE POLICY "Authenticated users can view all reviews"
  ON reviews FOR SELECT TO authenticated
  USING (true);
```

**Purpose**: Allow logged-in users (premium subscribers, admins) to see all reviews including drafts

### 3. Service Role Full Access (Admin Write)

```sql
CREATE POLICY "Service role has full access to reviews"
  ON reviews FOR ALL TO service_role
  USING (true) WITH CHECK (true);
```

**Purpose**: Only backend API with admin privileges can INSERT, UPDATE, DELETE reviews

## Triggers

### 1. Auto-Update `updated_at`

```sql
CREATE TRIGGER set_updated_at_reviews
  BEFORE UPDATE ON reviews
  FOR EACH ROW
  EXECUTE FUNCTION update_updated_at_column();
```

**Purpose**: Automatically set `updated_at` to current timestamp on every UPDATE

### 2. Auto-Set `published_at`

```sql
CREATE TRIGGER auto_set_published_at_reviews
  BEFORE UPDATE ON reviews
  FOR EACH ROW
  EXECUTE FUNCTION set_published_at_reviews();
```

**Purpose**: Automatically set `published_at` when `is_published` changes from FALSE to TRUE; clear it when reverting to draft

### 3. Auto-Calculate Word Count

```sql
CREATE TRIGGER auto_calculate_word_count
  BEFORE INSERT OR UPDATE OF content_markdown ON reviews
  FOR EACH ROW
  EXECUTE FUNCTION calculate_word_count();
```

**Purpose**: Automatically calculate and update `word_count` from `content_markdown` on INSERT or UPDATE

**Algorithm**: Splits content on whitespace using `regexp_split_to_array()` and counts elements

## Helper Functions

### get_published_reviews_by_tool(p_tool_id UUID)

Returns all published reviews for a specific tool, ordered by publication date (newest first).

**Returns**: `SETOF reviews`

**Example**:
```sql
SELECT * FROM get_published_reviews_by_tool(
  (SELECT id FROM tools WHERE slug = 'chatgpt')
);
```

### get_latest_review(p_tool_id UUID)

Returns the most recently created review for a tool (published or draft).

**Returns**: `reviews` (single record)

**Example**:
```sql
SELECT * FROM get_latest_review(
  (SELECT id FROM tools WHERE slug = 'midjourney')
);
```

## Common Queries

### Get All Published Reviews with Tool Info

```sql
SELECT 
  t.name,
  t.url,
  r.author,
  r.word_count,
  r.published_at,
  r.content_markdown
FROM reviews r
JOIN tools t ON r.tool_id = t.id
WHERE r.is_published = TRUE
ORDER BY r.published_at DESC;
```

### Find Draft Reviews

```sql
SELECT 
  t.name,
  r.author,
  r.word_count,
  r.created_at
FROM reviews r
JOIN tools t ON r.tool_id = t.id
WHERE r.is_published = FALSE
ORDER BY r.created_at DESC;
```

### Get Review Statistics

```sql
SELECT 
  COUNT(*) as total_reviews,
  COUNT(*) FILTER (WHERE is_published = TRUE) as published,
  COUNT(*) FILTER (WHERE is_published = FALSE) as drafts,
  AVG(word_count) as avg_word_count,
  MAX(word_count) as max_word_count,
  MIN(word_count) as min_word_count
FROM reviews;
```

## Usage Guidelines

### Creating Reviews

1. Always provide meaningful `content_markdown` (minimum 100 characters)
2. `word_count` and `content_html` will be auto-calculated/generated
3. Set `author` to identify who wrote the review (defaults to 'ai_agent')
4. Leave `is_published = FALSE` for drafts
5. Use UPDATE to publish: set `is_published = TRUE` (triggers will handle `published_at`)

### Application Layer Enforcement

While the database schema allows multiple reviews per tool, the **application layer should enforce one review per tool**. Before inserting a new review, check if one already exists:

```sql
SELECT id FROM reviews WHERE tool_id = ? LIMIT 1;
```

If a review exists, UPDATE it instead of inserting a new one (or implement a replacement workflow).

### Word Count Accuracy

The word count trigger uses a simple whitespace-splitting algorithm:
- Counts words separated by any whitespace (spaces, tabs, newlines)
- Does not account for markdown syntax (counts `**bold**` as 1 word, not 2 with formatting)
- Should be accurate within ~5% for typical prose

For exact word counts, consider using a more sophisticated parser in application code.

### HTML Generation

The `content_html` field is optional. You can:
1. Leave it NULL and render markdown on-the-fly in the frontend
2. Pre-generate HTML using a markdown parser (e.g., marked.js, CommonMark) on insert/update
3. Store HTML in Supabase storage and reference the URL

## Migration Files

1. **Schema**: `supabase/migrations/20260228213600_create_reviews_table.sql`
2. **Sample Data**: `supabase/migrations/sample_data_reviews.sql`

## Testing

### Verify Table Structure

```sql
SELECT column_name, data_type, is_nullable, column_default 
FROM information_schema.columns 
WHERE table_name = 'reviews' 
ORDER BY ordinal_position;
```

### Verify Indexes

```sql
SELECT indexname, indexdef 
FROM pg_indexes 
WHERE tablename = 'reviews'
ORDER BY indexname;
```

### Verify RLS Policies

```sql
SELECT policyname, cmd, qual, with_check 
FROM pg_policies 
WHERE tablename = 'reviews'
ORDER BY policyname;
```

### Test Triggers

```sql
-- Test word count calculation
INSERT INTO reviews (tool_id, content_markdown, author)
VALUES (
  (SELECT id FROM tools LIMIT 1),
  'This is a test review with exactly ten words here.',
  'test_user'
);

-- Should show word_count = 10
SELECT word_count FROM reviews ORDER BY created_at DESC LIMIT 1;

-- Test publishing workflow
UPDATE reviews 
SET is_published = TRUE 
WHERE id = (SELECT id FROM reviews ORDER BY created_at DESC LIMIT 1);

-- Should show published_at is now set
SELECT is_published, published_at FROM reviews ORDER BY created_at DESC LIMIT 1;
```

## Security Considerations

1. **Content Validation**: While database enforces minimum length, application should validate markdown syntax and sanitize HTML if storing it
2. **RLS Enforcement**: Always use service_role credentials for admin operations; never expose these to client-side code
3. **Rate Limiting**: Consider rate limiting review creation to prevent spam
4. **Content Moderation**: AI-generated reviews should be reviewed by humans before publication

## Performance Considerations

1. **Indexes**: Current indexes support common queries (by tool, by published status)
2. **Full-Text Search**: For searching review content, consider adding a GIN index on `content_markdown`:
   ```sql
   CREATE INDEX idx_reviews_content_search ON reviews 
   USING gin(to_tsvector('english', content_markdown));
   ```
3. **Large Content**: Markdown content can be large (1,500+ words). Consider pagination when querying multiple reviews
4. **Caching**: Published reviews change infrequently; cache them aggressively in the application layer

## Future Enhancements

Potential future additions to the schema:

1. **Versioning**: Track review edits with a `review_versions` table
2. **SEO Metadata**: Add fields for `meta_title`, `meta_description`, `og_image`
3. **Tags**: Many-to-many relationship with a `review_tags` table
4. **Ratings Integration**: Foreign key to `ratings` table to link deep reviews with traffic-light ratings
5. **Analytics**: Track views, shares, and engagement metrics
6. **Multi-Language**: Support for translated review content

---

**Last Updated**: 2026-02-28  
**Author**: Amelia (BMAD Developer)  
**Story**: 2.7 — Review Content Storage
