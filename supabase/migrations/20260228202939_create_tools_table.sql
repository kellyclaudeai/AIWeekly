-- AI Weekly - Tools Table Migration
-- Story 1.1: Database Schema - Tools Table
-- Created: 2026-02-28
-- Description: Core table for storing discovered AI tools with full-text search,
--              constraints, and Row Level Security policies.

-- ============================================================================
-- EXTENSIONS
-- ============================================================================

-- Enable trigram extension for full-text search
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- ============================================================================
-- ENUMS (using CHECK constraints for PostgreSQL compatibility)
-- ============================================================================

-- Categories: Define valid tool categories
-- Enum values: code_generation, image_video, data_analysis, research, 
--              productivity, chatbots, other

-- Sources: Define valid discovery sources
-- Enum values: reddit, twitter, manual_submission, other

-- Status: Define tool processing lifecycle
-- Enum values: pending, testing, tested, published, failed

-- ============================================================================
-- TABLES
-- ============================================================================

CREATE TABLE tools (
  -- Primary key
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  
  -- Core identifiers
  slug TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  url TEXT NOT NULL,
  
  -- Tool information
  description TEXT,
  category TEXT NOT NULL,
  
  -- Discovery metadata
  source TEXT NOT NULL,
  source_url TEXT,
  discovered_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  
  -- Processing status
  status TEXT NOT NULL DEFAULT 'pending',
  priority INTEGER DEFAULT 0,
  
  -- Flexible metadata storage
  metadata JSONB DEFAULT '{}'::jsonb,
  
  -- Timestamps
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  
  -- ============================================================================
  -- CONSTRAINTS
  -- ============================================================================
  
  -- Category constraint: Must match predefined enum values
  CONSTRAINT valid_category CHECK (
    category IN (
      'code_generation',
      'image_video',
      'data_analysis',
      'research',
      'productivity',
      'chatbots',
      'other'
    )
  ),
  
  -- Source constraint: Must match predefined enum values
  CONSTRAINT valid_source CHECK (
    source IN (
      'reddit',
      'twitter',
      'manual_submission',
      'other'
    )
  ),
  
  -- Status constraint: Must match predefined enum values
  CONSTRAINT valid_status CHECK (
    status IN (
      'pending',
      'testing',
      'tested',
      'published',
      'failed'
    )
  ),
  
  -- URL validation: Must be valid HTTP or HTTPS URL
  CONSTRAINT valid_url CHECK (
    url ~ '^https?://[^\s/$.?#].[^\s]*$'
  ),
  
  -- Priority constraint: Reasonable range for priority scoring
  CONSTRAINT valid_priority CHECK (
    priority >= 0 AND priority <= 100
  )
);

-- ============================================================================
-- INDEXES
-- ============================================================================

-- Index for status filtering (used heavily in admin dashboard and testing queue)
CREATE INDEX idx_tools_status ON tools(status);

-- Index for category filtering (used in archive views and analytics)
CREATE INDEX idx_tools_category ON tools(category);

-- Index for date sorting (newest tools, discovery timeline)
CREATE INDEX idx_tools_discovered_at ON tools(discovered_at DESC);

-- Index for slug lookups (URL routing, direct access)
CREATE INDEX idx_tools_slug ON tools(slug);

-- Trigram index for full-text search on tool names
-- Enables fuzzy search like: SELECT * FROM tools WHERE name % 'search term'
CREATE INDEX idx_tools_name_trgm ON tools USING gin(name gin_trgm_ops);

-- Composite index for common queries (status + priority for testing queue)
CREATE INDEX idx_tools_status_priority ON tools(status, priority DESC);

-- Index for URL lookups (deduplication checks)
CREATE INDEX idx_tools_url ON tools(url);

-- ============================================================================
-- ROW LEVEL SECURITY (RLS) POLICIES
-- ============================================================================

-- Enable RLS on the tools table
ALTER TABLE tools ENABLE ROW LEVEL SECURITY;

-- Policy 1: Public read access for published tools
-- Anyone can view tools that have been tested and published
CREATE POLICY "Public can view published tools"
  ON tools
  FOR SELECT
  USING (status = 'published');

-- Policy 2: Authenticated users can view all tools
-- Logged-in users (premium subscribers, admins) can see all tools regardless of status
CREATE POLICY "Authenticated users can view all tools"
  ON tools
  FOR SELECT
  TO authenticated
  USING (true);

-- Policy 3: Service role can do everything (admin-only write access)
-- Only the service role (backend API with admin privileges) can INSERT, UPDATE, DELETE
CREATE POLICY "Service role has full access"
  ON tools
  FOR ALL
  TO service_role
  USING (true)
  WITH CHECK (true);

-- ============================================================================
-- TRIGGERS
-- ============================================================================

-- Trigger function to automatically update the updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Attach trigger to tools table
CREATE TRIGGER set_updated_at
  BEFORE UPDATE ON tools
  FOR EACH ROW
  EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- HELPER FUNCTIONS
-- ============================================================================

-- Function to normalize URLs for deduplication (lowercase, remove trailing slash, remove query params)
CREATE OR REPLACE FUNCTION normalize_url(input_url TEXT)
RETURNS TEXT AS $$
DECLARE
  normalized TEXT;
BEGIN
  -- Convert to lowercase
  normalized := LOWER(input_url);
  
  -- Remove trailing slash
  normalized := REGEXP_REPLACE(normalized, '/$', '');
  
  -- Remove common query parameters (optional - can be removed if we want to keep params)
  -- normalized := REGEXP_REPLACE(normalized, '\?.*$', '');
  
  RETURN normalized;
END;
$$ LANGUAGE plpgsql IMMUTABLE;

-- ============================================================================
-- COMMENTS (Documentation)
-- ============================================================================

COMMENT ON TABLE tools IS 'Core table for storing discovered AI tools from Reddit, Twitter, and manual submissions. Includes full-text search, status tracking, and priority scoring for testing queue.';

COMMENT ON COLUMN tools.id IS 'UUID primary key, auto-generated';
COMMENT ON COLUMN tools.slug IS 'URL-friendly identifier for routing (e.g., "awesome-ai-tool")';
COMMENT ON COLUMN tools.name IS 'Display name of the tool';
COMMENT ON COLUMN tools.url IS 'Primary URL of the tool (product page, GitHub repo, etc.)';
COMMENT ON COLUMN tools.description IS 'Brief description of the tool (extracted from source or manual submission)';
COMMENT ON COLUMN tools.category IS 'Tool category: code_generation, image_video, data_analysis, research, productivity, chatbots, other';
COMMENT ON COLUMN tools.source IS 'Discovery source: reddit, twitter, manual_submission, other';
COMMENT ON COLUMN tools.source_url IS 'Original Reddit post URL or tweet URL where tool was discovered';
COMMENT ON COLUMN tools.discovered_at IS 'Timestamp when tool was first discovered';
COMMENT ON COLUMN tools.status IS 'Processing status: pending, testing, tested, published, failed';
COMMENT ON COLUMN tools.priority IS 'Priority score (0-100) for testing queue. Higher = test sooner.';
COMMENT ON COLUMN tools.metadata IS 'Flexible JSONB field for source-specific data (upvotes, engagement metrics, etc.)';
COMMENT ON COLUMN tools.created_at IS 'Timestamp when record was created';
COMMENT ON COLUMN tools.updated_at IS 'Timestamp when record was last updated (auto-updated via trigger)';

-- ============================================================================
-- SAMPLE DATA (for testing - can be removed in production)
-- ============================================================================

-- Insert a few sample tools for testing
INSERT INTO tools (slug, name, url, description, category, source, source_url, status, priority, metadata) VALUES
  (
    'chatgpt',
    'ChatGPT',
    'https://chat.openai.com',
    'Conversational AI assistant powered by GPT-4',
    'chatbots',
    'manual_submission',
    NULL,
    'published',
    95,
    '{"submitted_by": "admin@aiweekly.com", "test_date": "2026-02-20"}'::jsonb
  ),
  (
    'github-copilot',
    'GitHub Copilot',
    'https://github.com/features/copilot',
    'AI pair programmer that suggests code completions',
    'code_generation',
    'reddit',
    'https://reddit.com/r/programming/comments/example',
    'published',
    90,
    '{"reddit_upvotes": 1234, "subreddit": "r/programming"}'::jsonb
  ),
  (
    'midjourney',
    'Midjourney',
    'https://www.midjourney.com',
    'AI image generation tool',
    'image_video',
    'twitter',
    'https://twitter.com/example/status/123456',
    'tested',
    85,
    '{"twitter_likes": 5432, "twitter_retweets": 876}'::jsonb
  ),
  (
    'new-ai-tool',
    'New AI Tool',
    'https://example.com/new-tool',
    'Recently discovered tool pending testing',
    'other',
    'reddit',
    'https://reddit.com/r/MachineLearning/comments/example2',
    'pending',
    50,
    '{"reddit_upvotes": 42, "subreddit": "r/MachineLearning"}'::jsonb
  );

-- ============================================================================
-- VERIFICATION QUERIES
-- ============================================================================

-- Verify table was created correctly
-- SELECT column_name, data_type, is_nullable, column_default 
-- FROM information_schema.columns 
-- WHERE table_name = 'tools' 
-- ORDER BY ordinal_position;

-- Verify indexes were created
-- SELECT indexname, indexdef 
-- FROM pg_indexes 
-- WHERE tablename = 'tools';

-- Verify RLS policies were created
-- SELECT policyname, cmd, qual, with_check 
-- FROM pg_policies 
-- WHERE tablename = 'tools';

-- Test full-text search (trigram)
-- SELECT name, url, category 
-- FROM tools 
-- WHERE name % 'chat'  -- Fuzzy match for "chat"
-- ORDER BY similarity(name, 'chat') DESC;

-- Test category filtering
-- SELECT name, category, status 
-- FROM tools 
-- WHERE category = 'code_generation' AND status = 'published';
