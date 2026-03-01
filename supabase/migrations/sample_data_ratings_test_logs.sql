-- AI Weekly - Sample Data for Ratings and Test Logs
-- Story 2.2: Database Schema for Testing
-- Created: 2026-02-28
-- Description: Additional sample data for testing ratings and test_logs tables.
--              This script can be run multiple times to populate test data.
--              Note: The main migration already includes 5 sample ratings + logs.
--              This file provides additional examples for different scenarios.

-- ============================================================================
-- CLEANUP (Optional - uncomment to reset sample data)
-- ============================================================================

-- Delete existing sample test logs (cascades are handled by FK constraints)
-- DELETE FROM test_logs WHERE rating_id IN (SELECT id FROM ratings WHERE tested_by LIKE '%test%');
-- DELETE FROM ratings WHERE tested_by LIKE '%test%';

-- ============================================================================
-- ADDITIONAL SAMPLE RATINGS
-- ============================================================================

-- Sample 1: High-confidence green rating
INSERT INTO ratings (
  tool_id,
  rating,
  one_sentence_take,
  test_duration_seconds,
  confidence_score,
  tested_by,
  is_published,
  published_at
) VALUES (
  (SELECT id FROM tools WHERE slug = 'github-copilot'),
  'green',
  'GitHub Copilot excels at code generation with minimal latency and accurate suggestions. The VS Code integration is seamless and the pricing is competitive for individual developers.',
  195,
  98,
  'test_agent_001',
  TRUE,
  NOW() - INTERVAL '3 days'
);

-- Sample 2: Low-confidence yellow rating (edge case)
INSERT INTO ratings (
  tool_id,
  rating,
  one_sentence_take,
  test_duration_seconds,
  confidence_score,
  tested_by,
  is_published,
  published_at
) VALUES (
  (SELECT id FROM tools WHERE slug = 'midjourney'),
  'yellow',
  'Midjourney produces impressive results but the Discord-only interface is cumbersome. Worth trying if you can tolerate the unconventional workflow.',
  510,
  62,
  'test_agent_002',
  TRUE,
  NOW() - INTERVAL '5 hours'
);

-- Sample 3: Red rating for broken tool
INSERT INTO ratings (
  tool_id,
  rating,
  one_sentence_take,
  test_duration_seconds,
  confidence_score,
  tested_by,
  is_published,
  published_at
) VALUES (
  (SELECT id FROM tools WHERE slug = 'new-ai-tool'),
  'red',
  'New AI Tool was completely inaccessible during testing with multiple broken pages and 500 errors. Cannot recommend until critical bugs are fixed.',
  45,
  92,
  'test_agent_003',
  TRUE,
  NOW() - INTERVAL '1 day'
);

-- Sample 4: Unpublished rating pending review
INSERT INTO ratings (
  tool_id,
  rating,
  one_sentence_take,
  test_duration_seconds,
  confidence_score,
  tested_by,
  is_published,
  published_at
) VALUES (
  (SELECT id FROM tools WHERE slug = 'chatgpt'),
  'green',
  'ChatGPT continues to set the bar for conversational AI with GPT-4 delivering nuanced and contextually aware responses. The web interface is fast and reliable.',
  220,
  96,
  'test_agent_004',
  FALSE,
  NULL
);

-- Sample 5: Manual admin rating override
INSERT INTO ratings (
  tool_id,
  rating,
  one_sentence_take,
  test_duration_seconds,
  confidence_score,
  tested_by,
  is_published,
  published_at
) VALUES (
  (SELECT id FROM tools WHERE slug = 'midjourney'),
  'green',
  'After manual review, Midjourney''s image quality justifies the Discord friction. The V6 model produces consistently stunning results that surpass competitors.',
  480,
  NULL,  -- Manual review, no AI confidence score
  'editor@aiweekly.com',
  TRUE,
  NOW() - INTERVAL '2 hours'
);

-- ============================================================================
-- ADDITIONAL SAMPLE TEST LOGS
-- ============================================================================

-- Test log for Sample 1: High-confidence green rating
INSERT INTO test_logs (
  rating_id,
  log_data,
  screenshots,
  execution_time_ms,
  container_id,
  exit_code,
  error_message
) VALUES (
  (SELECT id FROM ratings WHERE tested_by = 'test_agent_001' ORDER BY tested_at DESC LIMIT 1),
  '{
    "steps": [
      {"timestamp": "2026-02-25T08:30:00Z", "action": "navigate_to_marketplace", "url": "https://marketplace.visualstudio.com/items?itemName=GitHub.copilot", "duration_ms": 1123, "status": "success"},
      {"timestamp": "2026-02-25T08:30:05Z", "action": "download_extension", "duration_ms": 4567, "status": "success"},
      {"timestamp": "2026-02-25T08:30:12Z", "action": "install_in_vscode", "duration_ms": 8901, "status": "success"},
      {"timestamp": "2026-02-25T08:30:25Z", "action": "authenticate_github", "duration_ms": 2345, "status": "success"},
      {"timestamp": "2026-02-25T08:30:30Z", "action": "test_python_completion", "prompt": "def calculate_", "duration_ms": 567, "status": "success"},
      {"timestamp": "2026-02-25T08:30:32Z", "action": "test_javascript_completion", "prompt": "function fetch", "duration_ms": 432, "status": "success"}
    ],
    "observations": [
      "Installation completed in under 15 seconds",
      "GitHub OAuth flow was smooth",
      "First code suggestion appeared in 200ms",
      "Suggestions were contextually accurate across Python and JavaScript",
      "No performance impact on VS Code observed"
    ],
    "errors": [],
    "screenshots": [
      "/storage/test-logs/copilot-marketplace.png",
      "/storage/test-logs/copilot-install-success.png",
      "/storage/test-logs/copilot-python-suggestion.png",
      "/storage/test-logs/copilot-javascript-suggestion.png"
    ]
  }'::jsonb,
  ARRAY[
    '/storage/test-logs/copilot-marketplace.png',
    '/storage/test-logs/copilot-install-success.png',
    '/storage/test-logs/copilot-python-suggestion.png',
    '/storage/test-logs/copilot-javascript-suggestion.png'
  ],
  195432,
  'container_test_001',
  0,
  NULL
);

-- Test log for Sample 2: Low-confidence yellow rating
INSERT INTO test_logs (
  rating_id,
  log_data,
  screenshots,
  execution_time_ms,
  container_id,
  exit_code,
  error_message
) VALUES (
  (SELECT id FROM ratings WHERE tested_by = 'test_agent_002' ORDER BY tested_at DESC LIMIT 1),
  '{
    "steps": [
      {"timestamp": "2026-02-28T14:00:00Z", "action": "navigate_to_website", "url": "https://www.midjourney.com", "duration_ms": 1456, "status": "success"},
      {"timestamp": "2026-02-28T14:00:05Z", "action": "locate_discord_link", "duration_ms": 2345, "status": "success"},
      {"timestamp": "2026-02-28T14:00:10Z", "action": "join_discord_server", "duration_ms": 18900, "status": "success"},
      {"timestamp": "2026-02-28T14:00:35Z", "action": "find_newbies_channel", "duration_ms": 5670, "status": "success"},
      {"timestamp": "2026-02-28T14:01:00Z", "action": "wait_for_rate_limit", "duration_ms": 120000, "status": "success"},
      {"timestamp": "2026-02-28T14:03:00Z", "action": "send_imagine_prompt", "prompt": "/imagine a futuristic robot", "duration_ms": 95000, "status": "success"}
    ],
    "observations": [
      "Discord requirement adds significant friction to onboarding",
      "Community channels are very active but can be overwhelming",
      "Rate limits forced a 2-minute wait before testing",
      "Image generation took ~90 seconds but quality is excellent",
      "Prompt engineering has a steep learning curve",
      "No direct web interface available"
    ],
    "errors": [
      "Rate limit encountered: Please wait 120 seconds",
      "First prompt attempt failed due to syntax error",
      "Some channels restricted access for new users"
    ],
    "screenshots": [
      "/storage/test-logs/midjourney-discord-join.png",
      "/storage/test-logs/midjourney-rate-limit.png",
      "/storage/test-logs/midjourney-generated-image.png"
    ]
  }'::jsonb,
  ARRAY[
    '/storage/test-logs/midjourney-discord-join.png',
    '/storage/test-logs/midjourney-rate-limit.png',
    '/storage/test-logs/midjourney-generated-image.png'
  ],
  510876,
  'container_test_002',
  0,
  NULL
);

-- Test log for Sample 3: Red rating (failed test)
INSERT INTO test_logs (
  rating_id,
  log_data,
  screenshots,
  execution_time_ms,
  container_id,
  exit_code,
  error_message
) VALUES (
  (SELECT id FROM ratings WHERE tested_by = 'test_agent_003' ORDER BY tested_at DESC LIMIT 1),
  '{
    "steps": [
      {"timestamp": "2026-02-27T12:00:00Z", "action": "navigate_to_tool", "url": "https://example.com/new-tool", "duration_ms": 3456, "status": "failure"},
      {"timestamp": "2026-02-27T12:00:05Z", "action": "wait_for_page_load", "duration_ms": 10000, "status": "timeout"},
      {"timestamp": "2026-02-27T12:00:15Z", "action": "retry_navigation", "url": "https://example.com/new-tool", "duration_ms": 4567, "status": "failure"},
      {"timestamp": "2026-02-27T12:00:20Z", "action": "check_homepage", "url": "https://example.com", "duration_ms": 2890, "status": "success"},
      {"timestamp": "2026-02-27T12:00:25Z", "action": "attempt_signup", "duration_ms": 5432, "status": "failure"}
    ],
    "observations": [
      "Tool subdomain returns 503 Service Unavailable",
      "Main homepage loads but is just a landing page",
      "No clear path to access the actual tool",
      "Documentation links are broken (404)",
      "GitHub repository linked has no commits in 6 months"
    ],
    "errors": [
      "HTTP 503: Service Unavailable at /new-tool",
      "JavaScript error: Uncaught TypeError on signup page",
      "Network timeout after 10 seconds",
      "CSS and images failed to load (net::ERR_CONNECTION_REFUSED)",
      "Form submission endpoint returns 500 Internal Server Error"
    ],
    "screenshots": [
      "/storage/test-logs/new-tool-503-error.png",
      "/storage/test-logs/new-tool-broken-page.png",
      "/storage/test-logs/new-tool-console-errors.png"
    ]
  }'::jsonb,
  ARRAY[
    '/storage/test-logs/new-tool-503-error.png',
    '/storage/test-logs/new-tool-broken-page.png',
    '/storage/test-logs/new-tool-console-errors.png'
  ],
  45789,
  'container_test_003',
  1,
  'Tool inaccessible: HTTP 503 Service Unavailable. Multiple page resources failed to load. Signup flow completely broken.'
);

-- Test log for Sample 4: Unpublished rating
INSERT INTO test_logs (
  rating_id,
  log_data,
  screenshots,
  execution_time_ms,
  container_id,
  exit_code,
  error_message
) VALUES (
  (SELECT id FROM ratings WHERE tested_by = 'test_agent_004' ORDER BY tested_at DESC LIMIT 1),
  '{
    "steps": [
      {"timestamp": "2026-02-28T16:00:00Z", "action": "navigate_to_chatgpt", "url": "https://chat.openai.com", "duration_ms": 1234, "status": "success"},
      {"timestamp": "2026-02-28T16:00:03Z", "action": "authenticate", "duration_ms": 2890, "status": "success"},
      {"timestamp": "2026-02-28T16:00:08Z", "action": "test_code_generation", "prompt": "Write a React component with TypeScript", "duration_ms": 4567, "status": "success"},
      {"timestamp": "2026-02-28T16:00:15Z", "action": "test_data_analysis", "prompt": "Analyze this dataset and find trends", "duration_ms": 5432, "status": "success"},
      {"timestamp": "2026-02-28T16:00:25Z", "action": "test_creative_writing", "prompt": "Write a haiku about artificial intelligence", "duration_ms": 2345, "status": "success"}
    ],
    "observations": [
      "Response times consistently under 5 seconds",
      "Code generation includes proper TypeScript types and best practices",
      "Data analysis responses are detailed and actionable",
      "Creative writing shows personality and nuance",
      "No hallucinations or factual errors detected across 5 test prompts"
    ],
    "errors": [],
    "screenshots": [
      "/storage/test-logs/chatgpt-code-gen.png",
      "/storage/test-logs/chatgpt-data-analysis.png",
      "/storage/test-logs/chatgpt-creative.png"
    ]
  }'::jsonb,
  ARRAY[
    '/storage/test-logs/chatgpt-code-gen.png',
    '/storage/test-logs/chatgpt-data-analysis.png',
    '/storage/test-logs/chatgpt-creative.png'
  ],
  220987,
  'container_test_004',
  0,
  NULL
);

-- Test log for Sample 5: Manual admin rating (no container)
INSERT INTO test_logs (
  rating_id,
  log_data,
  screenshots,
  execution_time_ms,
  container_id,
  exit_code,
  error_message
) VALUES (
  (SELECT id FROM ratings WHERE tested_by = 'editor@aiweekly.com' ORDER BY tested_at DESC LIMIT 1),
  '{
    "steps": [
      {"timestamp": "2026-02-28T19:00:00Z", "action": "manual_review_start", "notes": "Editor manual review of Midjourney V6", "duration_ms": 0, "status": "success"},
      {"timestamp": "2026-02-28T19:05:00Z", "action": "test_multiple_prompts", "count": 10, "duration_ms": 600000, "status": "success"},
      {"timestamp": "2026-02-28T19:15:00Z", "action": "compare_to_competitors", "competitors": ["DALL-E 3", "Stable Diffusion XL"], "duration_ms": 300000, "status": "success"},
      {"timestamp": "2026-02-28T19:20:00Z", "action": "document_findings", "duration_ms": 180000, "status": "success"}
    ],
    "observations": [
      "After extended testing, V6 model quality is exceptional",
      "Produces more photorealistic results than DALL-E 3",
      "Better handling of complex multi-object scenes",
      "Discord interface friction is offset by superior output quality",
      "Community support is valuable despite being overwhelming initially",
      "Worth the learning curve for professional use cases"
    ],
    "errors": [],
    "screenshots": [
      "/storage/test-logs/midjourney-v6-comparison-1.png",
      "/storage/test-logs/midjourney-v6-comparison-2.png",
      "/storage/test-logs/midjourney-v6-photorealistic.png",
      "/storage/test-logs/midjourney-v6-complex-scene.png"
    ]
  }'::jsonb,
  ARRAY[
    '/storage/test-logs/midjourney-v6-comparison-1.png',
    '/storage/test-logs/midjourney-v6-comparison-2.png',
    '/storage/test-logs/midjourney-v6-photorealistic.png',
    '/storage/test-logs/midjourney-v6-complex-scene.png'
  ],
  480000,
  NULL,  -- Manual review, no container
  0,
  NULL
);

-- ============================================================================
-- VERIFICATION QUERIES
-- ============================================================================

-- Count all ratings by status
SELECT 
  rating,
  is_published,
  COUNT(*) as count
FROM ratings
GROUP BY rating, is_published
ORDER BY rating, is_published;

-- List all test logs with basic info
SELECT 
  tl.id,
  t.name as tool_name,
  r.rating,
  r.confidence_score,
  tl.execution_time_ms,
  tl.exit_code,
  tl.container_id,
  COALESCE(array_length(tl.screenshots, 1), 0) as screenshot_count
FROM test_logs tl
JOIN ratings r ON tl.rating_id = r.id
JOIN tools t ON r.tool_id = t.id
ORDER BY tl.created_at DESC;

-- Check published ratings with test data
SELECT 
  t.name,
  t.url,
  r.rating,
  r.one_sentence_take,
  r.confidence_score,
  r.test_duration_seconds,
  r.tested_by,
  r.published_at
FROM ratings r
JOIN tools t ON r.tool_id = t.id
WHERE r.is_published = TRUE
ORDER BY r.published_at DESC;

-- Get rating distribution
SELECT * FROM get_rating_stats();

-- Verify log_data structure (should return true for all)
SELECT 
  tl.id,
  validate_log_data(tl.log_data) as is_valid
FROM test_logs tl;
