-- AI Weekly - Ratings and Test Logs Tables Migration
-- Story 2.2: Database Schema for Testing
-- Created: 2026-02-28
-- Description: Tables for storing traffic-light ratings (Red/Yellow/Green) and detailed
--              test execution logs with screenshots, including RLS policies for public
--              read access and admin-only write access.

-- ============================================================================
-- TABLES
-- ============================================================================

-- ============================================================================
-- Table: ratings
-- Purpose: Stores traffic-light ratings (Red/Yellow/Green) for tested tools
-- ============================================================================

CREATE TABLE ratings (
  -- Primary key
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  
  -- Foreign key to tools table
  tool_id UUID NOT NULL REFERENCES tools(id) ON DELETE CASCADE,
  
  -- Rating information
  rating TEXT NOT NULL,
  one_sentence_take TEXT NOT NULL,
  
  -- Test execution metadata
  test_duration_seconds INTEGER,
  confidence_score INTEGER,
  
  -- Testing metadata
  tested_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  tested_by TEXT DEFAULT 'ai_agent',
  
  -- Publishing workflow
  is_published BOOLEAN DEFAULT FALSE,
  published_at TIMESTAMPTZ,
  
  -- Timestamps
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  
  -- ============================================================================
  -- CONSTRAINTS
  -- ============================================================================
  
  -- Rating constraint: Must be green, yellow, or red
  CONSTRAINT valid_rating CHECK (
    rating IN ('green', 'yellow', 'red')
  ),
  
  -- Confidence score constraint: Must be between 0 and 100
  CONSTRAINT valid_confidence_score CHECK (
    confidence_score >= 0 AND confidence_score <= 100
  ),
  
  -- Tested by constraint: Must be 'ai_agent' or a valid username
  CONSTRAINT valid_tested_by CHECK (
    tested_by IS NOT NULL AND LENGTH(tested_by) > 0
  ),
  
  -- Published at constraint: Can only be set if is_published is true
  CONSTRAINT valid_published_at CHECK (
    (is_published = FALSE AND published_at IS NULL) OR
    (is_published = TRUE AND published_at IS NOT NULL)
  ),
  
  -- One sentence take constraint: Should be at least 10 characters
  CONSTRAINT valid_one_sentence_take CHECK (
    LENGTH(one_sentence_take) >= 10
  ),
  
  -- Test duration constraint: Must be positive if set
  CONSTRAINT valid_test_duration CHECK (
    test_duration_seconds IS NULL OR test_duration_seconds > 0
  )
);

-- ============================================================================
-- Table: test_logs
-- Purpose: Stores detailed test execution logs for transparency and debugging
-- ============================================================================

CREATE TABLE test_logs (
  -- Primary key
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  
  -- Foreign key to ratings table
  rating_id UUID NOT NULL REFERENCES ratings(id) ON DELETE CASCADE,
  
  -- Test execution data
  log_data JSONB NOT NULL,
  screenshots TEXT[],
  
  -- Performance metrics
  execution_time_ms INTEGER,
  
  -- Container information
  container_id TEXT,
  exit_code INTEGER,
  error_message TEXT,
  
  -- Timestamps
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  
  -- ============================================================================
  -- CONSTRAINTS
  -- ============================================================================
  
  -- Execution time constraint: Must be positive if set
  CONSTRAINT valid_execution_time CHECK (
    execution_time_ms IS NULL OR execution_time_ms > 0
  ),
  
  -- Log data structure: Must contain required fields
  CONSTRAINT valid_log_data CHECK (
    log_data ? 'steps' AND
    log_data ? 'observations' AND
    log_data ? 'errors'
  )
);

-- ============================================================================
-- INDEXES
-- ============================================================================

-- Ratings table indexes

-- Index for tool lookups (find ratings for a specific tool)
CREATE INDEX idx_ratings_tool_id ON ratings(tool_id);

-- Index for rating filtering (green/yellow/red breakdown)
CREATE INDEX idx_ratings_rating ON ratings(rating);

-- Index for published ratings (newsletter composition, public archive)
CREATE INDEX idx_ratings_published ON ratings(is_published, published_at DESC);

-- Index for tested date sorting (recent tests first)
CREATE INDEX idx_ratings_tested_at ON ratings(tested_at DESC);

-- Index for confidence score filtering (high-confidence ratings)
CREATE INDEX idx_ratings_confidence ON ratings(confidence_score DESC) WHERE confidence_score IS NOT NULL;

-- Test logs table indexes

-- Index for rating lookups (find logs for a specific rating)
CREATE INDEX idx_test_logs_rating_id ON test_logs(rating_id);

-- Index for created date sorting (recent logs first)
CREATE INDEX idx_test_logs_created_at ON test_logs(created_at DESC);

-- Index for container lookups (debugging specific container runs)
CREATE INDEX idx_test_logs_container_id ON test_logs(container_id) WHERE container_id IS NOT NULL;

-- Index for failed tests (exit code != 0)
CREATE INDEX idx_test_logs_failed ON test_logs(exit_code) WHERE exit_code IS NOT NULL AND exit_code != 0;

-- ============================================================================
-- ROW LEVEL SECURITY (RLS) POLICIES
-- ============================================================================

-- Enable RLS on ratings table
ALTER TABLE ratings ENABLE ROW LEVEL SECURITY;

-- Enable RLS on test_logs table
ALTER TABLE test_logs ENABLE ROW LEVEL SECURITY;

-- ============================================================================
-- Ratings RLS Policies
-- ============================================================================

-- Policy 1: Public can view published ratings
-- Anyone can read ratings that have been published (for public archive)
CREATE POLICY "Public can view published ratings"
  ON ratings
  FOR SELECT
  USING (is_published = TRUE);

-- Policy 2: Authenticated users can view all ratings
-- Logged-in users (premium subscribers, admins) can see all ratings including unpublished
CREATE POLICY "Authenticated users can view all ratings"
  ON ratings
  FOR SELECT
  TO authenticated
  USING (true);

-- Policy 3: Service role has full access (admin-only write)
-- Only the service role (backend API with admin privileges) can INSERT, UPDATE, DELETE
CREATE POLICY "Service role has full access to ratings"
  ON ratings
  FOR ALL
  TO service_role
  USING (true)
  WITH CHECK (true);

-- ============================================================================
-- Test Logs RLS Policies
-- ============================================================================

-- Policy 1: Public can view test logs for published ratings
-- Anyone can read test logs for published ratings (transparency)
CREATE POLICY "Public can view test logs for published ratings"
  ON test_logs
  FOR SELECT
  USING (
    EXISTS (
      SELECT 1 FROM ratings
      WHERE ratings.id = test_logs.rating_id
      AND ratings.is_published = TRUE
    )
  );

-- Policy 2: Authenticated users can view all test logs
-- Logged-in users can see all test logs including unpublished
CREATE POLICY "Authenticated users can view all test logs"
  ON test_logs
  FOR SELECT
  TO authenticated
  USING (true);

-- Policy 3: Service role has full access (admin-only write)
-- Only the service role can INSERT, UPDATE, DELETE test logs
CREATE POLICY "Service role has full access to test logs"
  ON test_logs
  FOR ALL
  TO service_role
  USING (true)
  WITH CHECK (true);

-- ============================================================================
-- TRIGGERS
-- ============================================================================

-- Attach trigger to ratings table for auto-updating updated_at timestamp
CREATE TRIGGER set_updated_at_ratings
  BEFORE UPDATE ON ratings
  FOR EACH ROW
  EXECUTE FUNCTION update_updated_at_column();

-- Trigger function to automatically set published_at when is_published changes to true
CREATE OR REPLACE FUNCTION set_published_at()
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

-- Attach trigger to ratings table
CREATE TRIGGER auto_set_published_at
  BEFORE UPDATE ON ratings
  FOR EACH ROW
  EXECUTE FUNCTION set_published_at();

-- ============================================================================
-- HELPER FUNCTIONS
-- ============================================================================

-- Function to get the latest rating for a tool
CREATE OR REPLACE FUNCTION get_latest_rating(p_tool_id UUID)
RETURNS ratings AS $$
DECLARE
  latest_rating ratings;
BEGIN
  SELECT * INTO latest_rating
  FROM ratings
  WHERE tool_id = p_tool_id
  ORDER BY tested_at DESC
  LIMIT 1;
  
  RETURN latest_rating;
END;
$$ LANGUAGE plpgsql STABLE;

-- Function to get rating statistics (count by rating type)
CREATE OR REPLACE FUNCTION get_rating_stats()
RETURNS TABLE(rating TEXT, count BIGINT) AS $$
BEGIN
  RETURN QUERY
  SELECT r.rating, COUNT(*)::BIGINT
  FROM ratings r
  WHERE r.is_published = TRUE
  GROUP BY r.rating
  ORDER BY r.rating;
END;
$$ LANGUAGE plpgsql STABLE;

-- Function to validate log_data JSONB structure
CREATE OR REPLACE FUNCTION validate_log_data(log_data JSONB)
RETURNS BOOLEAN AS $$
BEGIN
  -- Check that required fields exist and are arrays
  IF NOT (log_data ? 'steps' AND jsonb_typeof(log_data->'steps') = 'array') THEN
    RETURN FALSE;
  END IF;
  
  IF NOT (log_data ? 'observations' AND jsonb_typeof(log_data->'observations') = 'array') THEN
    RETURN FALSE;
  END IF;
  
  IF NOT (log_data ? 'errors' AND jsonb_typeof(log_data->'errors') = 'array') THEN
    RETURN FALSE;
  END IF;
  
  RETURN TRUE;
END;
$$ LANGUAGE plpgsql IMMUTABLE;

-- ============================================================================
-- COMMENTS (Documentation)
-- ============================================================================

COMMENT ON TABLE ratings IS 'Stores traffic-light ratings (Red/Yellow/Green) for tested AI tools with one-sentence takes, confidence scores, and publishing workflow.';
COMMENT ON TABLE test_logs IS 'Stores detailed test execution logs with JSONB data, screenshots, and performance metrics for transparency and debugging.';

-- Ratings table column comments
COMMENT ON COLUMN ratings.id IS 'UUID primary key, auto-generated';
COMMENT ON COLUMN ratings.tool_id IS 'Foreign key to tools table (CASCADE delete)';
COMMENT ON COLUMN ratings.rating IS 'Traffic-light rating: green, yellow, or red';
COMMENT ON COLUMN ratings.one_sentence_take IS '2-3 sentences explaining the rating (minimum 10 characters)';
COMMENT ON COLUMN ratings.test_duration_seconds IS 'How long the test took in seconds';
COMMENT ON COLUMN ratings.confidence_score IS 'AI self-assessment of rating accuracy (0-100)';
COMMENT ON COLUMN ratings.tested_at IS 'Timestamp when the tool was tested';
COMMENT ON COLUMN ratings.tested_by IS 'Who performed the test: "ai_agent" or admin username';
COMMENT ON COLUMN ratings.is_published IS 'Whether this rating is published and visible to public';
COMMENT ON COLUMN ratings.published_at IS 'Timestamp when rating was published (auto-set via trigger)';
COMMENT ON COLUMN ratings.created_at IS 'Timestamp when record was created';
COMMENT ON COLUMN ratings.updated_at IS 'Timestamp when record was last updated (auto-updated via trigger)';

-- Test logs table column comments
COMMENT ON COLUMN test_logs.id IS 'UUID primary key, auto-generated';
COMMENT ON COLUMN test_logs.rating_id IS 'Foreign key to ratings table (CASCADE delete)';
COMMENT ON COLUMN test_logs.log_data IS 'Structured log data: {steps[], observations[], errors[], screenshots[]}';
COMMENT ON COLUMN test_logs.screenshots IS 'Array of storage URLs for screenshots captured during testing';
COMMENT ON COLUMN test_logs.execution_time_ms IS 'Total test execution time in milliseconds';
COMMENT ON COLUMN test_logs.container_id IS 'Docker container identifier that ran the test';
COMMENT ON COLUMN test_logs.exit_code IS 'Container exit code (0 = success, non-zero = failure)';
COMMENT ON COLUMN test_logs.error_message IS 'Error message if test failed';
COMMENT ON COLUMN test_logs.created_at IS 'Timestamp when log was created';

-- ============================================================================
-- SAMPLE DATA (for testing)
-- ============================================================================

-- Insert sample ratings for existing tools (references ChatGPT, GitHub Copilot, Midjourney from tools table)
INSERT INTO ratings (tool_id, rating, one_sentence_take, test_duration_seconds, confidence_score, tested_by, is_published, published_at) VALUES
  (
    (SELECT id FROM tools WHERE slug = 'chatgpt'),
    'green',
    'ChatGPT delivers exceptional conversational AI with minimal setup. The interface is intuitive and responses are consistently high-quality across various use cases.',
    180,
    95,
    'ai_agent',
    TRUE,
    NOW() - INTERVAL '2 days'
  ),
  (
    (SELECT id FROM tools WHERE slug = 'github-copilot'),
    'green',
    'GitHub Copilot provides fast and accurate code completions that significantly boost developer productivity. Installation is straightforward and integration with VS Code is seamless.',
    240,
    92,
    'ai_agent',
    TRUE,
    NOW() - INTERVAL '1 day'
  ),
  (
    (SELECT id FROM tools WHERE slug = 'midjourney'),
    'yellow',
    'Midjourney generates stunning AI images but requires Discord for access which adds friction. The learning curve for prompting is steeper than competitors.',
    420,
    78,
    'ai_agent',
    TRUE,
    NOW() - INTERVAL '12 hours'
  ),
  (
    (SELECT id FROM tools WHERE slug = 'new-ai-tool'),
    'red',
    'New AI Tool failed to load properly during testing and documentation is sparse. The signup process encountered multiple errors making it unusable.',
    90,
    85,
    'ai_agent',
    FALSE,
    NULL
  ),
  -- Additional sample rating with manual override
  (
    (SELECT id FROM tools WHERE slug = 'chatgpt'),
    'green',
    'Re-tested after GPT-4 Turbo update. Performance improvements are noticeable with faster response times and better accuracy on technical queries.',
    150,
    97,
    'admin@aiweekly.com',
    FALSE,
    NULL
  );

-- Insert sample test logs for the ratings we just created
INSERT INTO test_logs (rating_id, log_data, screenshots, execution_time_ms, container_id, exit_code, error_message) VALUES
  -- ChatGPT test log (first rating)
  (
    (SELECT id FROM ratings WHERE tool_id = (SELECT id FROM tools WHERE slug = 'chatgpt') AND tested_by = 'ai_agent' AND is_published = TRUE ORDER BY tested_at LIMIT 1),
    '{
      "steps": [
        {"timestamp": "2026-02-26T14:32:01Z", "action": "navigate_to_url", "url": "https://chat.openai.com", "duration_ms": 1234, "status": "success"},
        {"timestamp": "2026-02-26T14:32:05Z", "action": "click_login", "selector": "button[data-testid=\"login-button\"]", "duration_ms": 456, "status": "success"},
        {"timestamp": "2026-02-26T14:32:08Z", "action": "enter_test_credentials", "duration_ms": 234, "status": "success"},
        {"timestamp": "2026-02-26T14:32:12Z", "action": "send_test_prompt", "prompt": "Write a Python function to calculate Fibonacci numbers", "duration_ms": 3456, "status": "success"},
        {"timestamp": "2026-02-26T14:32:18Z", "action": "verify_response", "response_length": 342, "duration_ms": 123, "status": "success"}
      ],
      "observations": [
        "Page loaded in under 2 seconds",
        "Login flow was seamless",
        "Response generated quickly with accurate code",
        "UI is clean and intuitive",
        "No error messages or warnings displayed"
      ],
      "errors": [],
      "screenshots": ["/storage/test-logs/chatgpt-step1.png", "/storage/test-logs/chatgpt-step2.png", "/storage/test-logs/chatgpt-response.png"]
    }'::jsonb,
    ARRAY['/storage/test-logs/chatgpt-step1.png', '/storage/test-logs/chatgpt-step2.png', '/storage/test-logs/chatgpt-response.png'],
    180456,
    'container_abc123',
    0,
    NULL
  ),
  -- GitHub Copilot test log
  (
    (SELECT id FROM ratings WHERE tool_id = (SELECT id FROM tools WHERE slug = 'github-copilot') ORDER BY tested_at LIMIT 1),
    '{
      "steps": [
        {"timestamp": "2026-02-27T10:15:01Z", "action": "navigate_to_url", "url": "https://github.com/features/copilot", "duration_ms": 987, "status": "success"},
        {"timestamp": "2026-02-27T10:15:05Z", "action": "click_install", "selector": "#install-vscode", "duration_ms": 234, "status": "success"},
        {"timestamp": "2026-02-27T10:15:15Z", "action": "download_extension", "duration_ms": 8765, "status": "success"},
        {"timestamp": "2026-02-27T10:15:30Z", "action": "open_vscode", "duration_ms": 2345, "status": "success"},
        {"timestamp": "2026-02-27T10:15:45Z", "action": "test_code_completion", "language": "python", "duration_ms": 1234, "status": "success"}
      ],
      "observations": [
        "Extension installed without issues",
        "Authentication with GitHub was straightforward",
        "Code suggestions appeared within 200ms of typing",
        "Suggestions were contextually relevant and accurate",
        "Inline documentation was helpful"
      ],
      "errors": [],
      "screenshots": ["/storage/test-logs/copilot-install.png", "/storage/test-logs/copilot-vscode.png", "/storage/test-logs/copilot-suggestions.png"]
    }'::jsonb,
    ARRAY['/storage/test-logs/copilot-install.png', '/storage/test-logs/copilot-vscode.png', '/storage/test-logs/copilot-suggestions.png'],
    240234,
    'container_def456',
    0,
    NULL
  ),
  -- Midjourney test log (yellow rating)
  (
    (SELECT id FROM ratings WHERE tool_id = (SELECT id FROM tools WHERE slug = 'midjourney') ORDER BY tested_at LIMIT 1),
    '{
      "steps": [
        {"timestamp": "2026-02-27T16:20:01Z", "action": "navigate_to_url", "url": "https://www.midjourney.com", "duration_ms": 1456, "status": "success"},
        {"timestamp": "2026-02-27T16:20:10Z", "action": "click_join_discord", "selector": "a[href*=\"discord\"]", "duration_ms": 345, "status": "success"},
        {"timestamp": "2026-02-27T16:20:30Z", "action": "discord_auth", "duration_ms": 15678, "status": "success"},
        {"timestamp": "2026-02-27T16:21:00Z", "action": "join_newbies_channel", "duration_ms": 3456, "status": "success"},
        {"timestamp": "2026-02-27T16:21:30Z", "action": "send_imagine_command", "prompt": "/imagine a cyberpunk city at night", "duration_ms": 87654, "status": "success"}
      ],
      "observations": [
        "Requires Discord account which adds friction",
        "Had to wait in queue due to high demand",
        "Image quality is exceptional once generated",
        "Prompt syntax takes time to learn",
        "Community channels are noisy and overwhelming for new users"
      ],
      "errors": [
        "Rate limit warning appeared during testing",
        "Some example prompts in documentation didn''t work as expected"
      ],
      "screenshots": ["/storage/test-logs/midjourney-discord.png", "/storage/test-logs/midjourney-queue.png", "/storage/test-logs/midjourney-result.png"]
    }'::jsonb,
    ARRAY['/storage/test-logs/midjourney-discord.png', '/storage/test-logs/midjourney-queue.png', '/storage/test-logs/midjourney-result.png'],
    420789,
    'container_ghi789',
    0,
    NULL
  ),
  -- New AI Tool test log (red rating - failed)
  (
    (SELECT id FROM ratings WHERE tool_id = (SELECT id FROM tools WHERE slug = 'new-ai-tool') ORDER BY tested_at LIMIT 1),
    '{
      "steps": [
        {"timestamp": "2026-02-28T09:10:01Z", "action": "navigate_to_url", "url": "https://example.com/new-tool", "duration_ms": 2345, "status": "success"},
        {"timestamp": "2026-02-28T09:10:08Z", "action": "click_signup", "selector": "#signup-btn", "duration_ms": 567, "status": "success"},
        {"timestamp": "2026-02-28T09:10:15Z", "action": "fill_signup_form", "duration_ms": 1234, "status": "failure"},
        {"timestamp": "2026-02-28T09:10:20Z", "action": "submit_form", "duration_ms": 456, "status": "failure"}
      ],
      "observations": [
        "Landing page loaded but CSS was broken",
        "Signup form had JavaScript errors in console",
        "Multiple 404 errors for missing resources",
        "Documentation link returned 404"
      ],
      "errors": [
        "JavaScript error: Cannot read property ''addEventListener'' of null",
        "Failed to load resource: net::ERR_NAME_NOT_RESOLVED",
        "Form submission returned 500 Internal Server Error",
        "Page became unresponsive after form submission attempt"
      ],
      "screenshots": ["/storage/test-logs/new-tool-broken-css.png", "/storage/test-logs/new-tool-console-errors.png", "/storage/test-logs/new-tool-500-error.png"]
    }'::jsonb,
    ARRAY['/storage/test-logs/new-tool-broken-css.png', '/storage/test-logs/new-tool-console-errors.png', '/storage/test-logs/new-tool-500-error.png'],
    90234,
    'container_jkl012',
    1,
    'Form submission failed with 500 Internal Server Error. Multiple resources missing (404). Page unresponsive.'
  ),
  -- ChatGPT re-test log (unpublished)
  (
    (SELECT id FROM ratings WHERE tool_id = (SELECT id FROM tools WHERE slug = 'chatgpt') AND tested_by = 'admin@aiweekly.com' ORDER BY tested_at LIMIT 1),
    '{
      "steps": [
        {"timestamp": "2026-02-28T11:00:01Z", "action": "navigate_to_url", "url": "https://chat.openai.com", "duration_ms": 1123, "status": "success"},
        {"timestamp": "2026-02-28T11:00:05Z", "action": "authenticate", "duration_ms": 2345, "status": "success"},
        {"timestamp": "2026-02-28T11:00:10Z", "action": "test_gpt4_turbo", "prompt": "Analyze this complex JSON structure and identify patterns", "duration_ms": 2890, "status": "success"},
        {"timestamp": "2026-02-28T11:00:15Z", "action": "measure_response_time", "duration_ms": 456, "status": "success"}
      ],
      "observations": [
        "GPT-4 Turbo shows 30% faster response times vs previous test",
        "Improved accuracy on technical queries",
        "Better handling of complex, multi-step instructions",
        "Code generation quality has noticeably improved"
      ],
      "errors": [],
      "screenshots": ["/storage/test-logs/chatgpt-turbo-test.png", "/storage/test-logs/chatgpt-turbo-response.png"]
    }'::jsonb,
    ARRAY['/storage/test-logs/chatgpt-turbo-test.png', '/storage/test-logs/chatgpt-turbo-response.png'],
    150678,
    'container_mno345',
    0,
    NULL
  );

-- ============================================================================
-- VERIFICATION QUERIES
-- ============================================================================

-- Verify ratings table was created correctly
-- SELECT column_name, data_type, is_nullable, column_default 
-- FROM information_schema.columns 
-- WHERE table_name = 'ratings' 
-- ORDER BY ordinal_position;

-- Verify test_logs table was created correctly
-- SELECT column_name, data_type, is_nullable, column_default 
-- FROM information_schema.columns 
-- WHERE table_name = 'test_logs' 
-- ORDER BY ordinal_position;

-- Verify indexes were created
-- SELECT tablename, indexname, indexdef 
-- FROM pg_indexes 
-- WHERE tablename IN ('ratings', 'test_logs')
-- ORDER BY tablename, indexname;

-- Verify RLS policies were created
-- SELECT tablename, policyname, cmd, qual, with_check 
-- FROM pg_policies 
-- WHERE tablename IN ('ratings', 'test_logs')
-- ORDER BY tablename, policyname;

-- Test rating statistics function
-- SELECT * FROM get_rating_stats();

-- Test latest rating function
-- SELECT * FROM get_latest_rating((SELECT id FROM tools WHERE slug = 'chatgpt'));

-- Count ratings by type
-- SELECT rating, COUNT(*) FROM ratings GROUP BY rating;

-- View published ratings with tool info
-- SELECT t.name, t.url, r.rating, r.one_sentence_take, r.confidence_score, r.published_at
-- FROM ratings r
-- JOIN tools t ON r.tool_id = t.id
-- WHERE r.is_published = TRUE
-- ORDER BY r.published_at DESC;

-- View test logs with rating info
-- SELECT t.name, r.rating, tl.exit_code, tl.execution_time_ms, tl.container_id
-- FROM test_logs tl
-- JOIN ratings r ON tl.rating_id = r.id
-- JOIN tools t ON r.tool_id = t.id
-- ORDER BY tl.created_at DESC;
