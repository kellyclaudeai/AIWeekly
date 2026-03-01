-- AI Weekly - Reviews Table Migration
-- Story 2.7: Review Content Storage
-- Created: 2026-02-28
-- Description: Table for storing deep review content (1,500-word evaluations) with metadata
--              for publication management, including RLS policies for public read access
--              and admin-only write access.

-- ============================================================================
-- TABLES
-- ============================================================================

-- ============================================================================
-- Table: reviews
-- Purpose: Stores deep review content (1,500-word evaluations) for AI tools
-- ============================================================================

CREATE TABLE reviews (
  -- Primary key
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  
  -- Foreign key to tools table
  tool_id UUID NOT NULL REFERENCES tools(id) ON DELETE CASCADE,
  
  -- Review content
  content_markdown TEXT NOT NULL,
  content_html TEXT,
  word_count INTEGER,
  
  -- Authorship
  author TEXT NOT NULL DEFAULT 'ai_agent',
  
  -- Publishing workflow
  is_published BOOLEAN DEFAULT FALSE,
  published_at TIMESTAMPTZ,
  
  -- Timestamps
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  
  -- ============================================================================
  -- CONSTRAINTS
  -- ============================================================================
  
  -- Content markdown constraint: Should have meaningful content (at least 100 characters)
  CONSTRAINT valid_content_markdown CHECK (
    LENGTH(content_markdown) >= 100
  ),
  
  -- Word count constraint: Must be positive if set
  CONSTRAINT valid_word_count CHECK (
    word_count IS NULL OR word_count > 0
  ),
  
  -- Author constraint: Must be 'ai_agent' or a valid username
  CONSTRAINT valid_author CHECK (
    author IS NOT NULL AND LENGTH(author) > 0
  ),
  
  -- Published at constraint: Can only be set if is_published is true
  CONSTRAINT valid_published_at CHECK (
    (is_published = FALSE AND published_at IS NULL) OR
    (is_published = TRUE AND published_at IS NOT NULL)
  )
);

-- ============================================================================
-- INDEXES
-- ============================================================================

-- Index for tool lookups (find review for a specific tool)
CREATE INDEX idx_reviews_tool_id ON reviews(tool_id);

-- Index for published reviews (public archive, newsletter composition)
CREATE INDEX idx_reviews_published ON reviews(is_published, published_at DESC);

-- Index for published date sorting (recent reviews first)
CREATE INDEX idx_reviews_published_at ON reviews(published_at DESC) WHERE published_at IS NOT NULL;

-- ============================================================================
-- ROW LEVEL SECURITY (RLS) POLICIES
-- ============================================================================

-- Enable RLS on reviews table
ALTER TABLE reviews ENABLE ROW LEVEL SECURITY;

-- Policy 1: Public can view published reviews
-- Anyone can read reviews that have been published (for public archive)
CREATE POLICY "Public can view published reviews"
  ON reviews
  FOR SELECT
  USING (is_published = TRUE);

-- Policy 2: Authenticated users can view all reviews
-- Logged-in users (premium subscribers, admins) can see all reviews including drafts
CREATE POLICY "Authenticated users can view all reviews"
  ON reviews
  FOR SELECT
  TO authenticated
  USING (true);

-- Policy 3: Service role has full access (admin-only write)
-- Only the service role (backend API with admin privileges) can INSERT, UPDATE, DELETE
CREATE POLICY "Service role has full access to reviews"
  ON reviews
  FOR ALL
  TO service_role
  USING (true)
  WITH CHECK (true);

-- ============================================================================
-- TRIGGERS
-- ============================================================================

-- Attach trigger to reviews table for auto-updating updated_at timestamp
CREATE TRIGGER set_updated_at_reviews
  BEFORE UPDATE ON reviews
  FOR EACH ROW
  EXECUTE FUNCTION update_updated_at_column();

-- Trigger function to automatically set published_at when is_published changes to true
CREATE OR REPLACE FUNCTION set_published_at_reviews()
RETURNS TRIGGER AS $$
BEGIN
  IF NEW.is_published = TRUE AND OLD.is_published = FALSE THEN
    NEW.published_at = NOW();
  ELSIF NEW.is_published = FALSE THEN
    NEW.published_at = NULL;
  END IF;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Attach trigger to reviews table
CREATE TRIGGER auto_set_published_at_reviews
  BEFORE UPDATE ON reviews
  FOR EACH ROW
  EXECUTE FUNCTION set_published_at_reviews();

-- Trigger function to calculate word count from markdown content
CREATE OR REPLACE FUNCTION calculate_word_count()
RETURNS TRIGGER AS $$
BEGIN
  -- Calculate word count by splitting on whitespace
  NEW.word_count = array_length(regexp_split_to_array(trim(NEW.content_markdown), '\s+'), 1);
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Attach trigger to reviews table to auto-calculate word count on INSERT and UPDATE
CREATE TRIGGER auto_calculate_word_count
  BEFORE INSERT OR UPDATE OF content_markdown ON reviews
  FOR EACH ROW
  EXECUTE FUNCTION calculate_word_count();

-- ============================================================================
-- HELPER FUNCTIONS
-- ============================================================================

-- Function to get published reviews for a specific tool
CREATE OR REPLACE FUNCTION get_published_reviews_by_tool(p_tool_id UUID)
RETURNS SETOF reviews AS $$
BEGIN
  RETURN QUERY
  SELECT *
  FROM reviews
  WHERE tool_id = p_tool_id
    AND is_published = TRUE
  ORDER BY published_at DESC;
END;
$$ LANGUAGE plpgsql STABLE;

-- Function to get the latest review for a tool (published or not)
CREATE OR REPLACE FUNCTION get_latest_review(p_tool_id UUID)
RETURNS reviews AS $$
DECLARE
  latest_review reviews;
BEGIN
  SELECT * INTO latest_review
  FROM reviews
  WHERE tool_id = p_tool_id
  ORDER BY created_at DESC
  LIMIT 1;
  
  RETURN latest_review;
END;
$$ LANGUAGE plpgsql STABLE;

-- ============================================================================
-- COMMENTS (Documentation)
-- ============================================================================

COMMENT ON TABLE reviews IS 'Stores deep review content (1,500-word evaluations) for AI tools with markdown/HTML content, word count tracking, and publishing workflow.';

COMMENT ON COLUMN reviews.id IS 'UUID primary key, auto-generated';
COMMENT ON COLUMN reviews.tool_id IS 'Foreign key to tools table (CASCADE delete)';
COMMENT ON COLUMN reviews.content_markdown IS 'Full review content in Markdown format (1,500 words)';
COMMENT ON COLUMN reviews.content_html IS 'Rendered HTML version of the review (can be generated from markdown)';
COMMENT ON COLUMN reviews.word_count IS 'Auto-calculated word count from content_markdown';
COMMENT ON COLUMN reviews.author IS 'Author of the review: "ai_agent" or admin username';
COMMENT ON COLUMN reviews.is_published IS 'Whether this review is published and visible to public';
COMMENT ON COLUMN reviews.published_at IS 'Timestamp when review was published (auto-set via trigger)';
COMMENT ON COLUMN reviews.created_at IS 'Timestamp when record was created';
COMMENT ON COLUMN reviews.updated_at IS 'Timestamp when record was last updated (auto-updated via trigger)';

-- ============================================================================
-- VERIFICATION QUERIES
-- ============================================================================

-- Verify reviews table was created correctly
-- SELECT column_name, data_type, is_nullable, column_default 
-- FROM information_schema.columns 
-- WHERE table_name = 'reviews' 
-- ORDER BY ordinal_position;

-- Verify indexes were created
-- SELECT indexname, indexdef 
-- FROM pg_indexes 
-- WHERE tablename = 'reviews'
-- ORDER BY indexname;

-- Verify RLS policies were created
-- SELECT policyname, cmd, qual, with_check 
-- FROM pg_policies 
-- WHERE tablename = 'reviews'
-- ORDER BY policyname;

-- Test helper function
-- SELECT * FROM get_published_reviews_by_tool((SELECT id FROM tools WHERE slug = 'chatgpt'));

-- View reviews with tool info
-- SELECT t.name, t.url, r.author, r.word_count, r.is_published, r.published_at
-- FROM reviews r
-- JOIN tools t ON r.tool_id = t.id
-- ORDER BY r.created_at DESC;
