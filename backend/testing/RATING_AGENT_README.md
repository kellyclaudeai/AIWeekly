# Traffic-Light Rating Agent - Story 2.4

**Status:** ✅ Complete  
**Priority:** High  
**Effort:** L (6 hours)

## Overview

The Traffic-Light Rating Agent is an LLM-powered system that analyzes test logs from automated browser testing and assigns traffic-light ratings (🟢 Green, 🟡 Yellow, 🔴 Red) with concise explanations.

## Rating Criteria

| Rating | Criteria |
|--------|----------|
| 🟢 **Green** | Install/setup <5 minutes, core functionality works well, no major errors |
| 🟡 **Yellow** | Install/setup >5 minutes OR complex setup OR limited use cases OR minor bugs |
| 🔴 **Red** | Broken, inaccessible, vaporware, or fundamentally not functional |

## Architecture

```
Test Runner (Story 2.3) 
    ↓ produces test log JSON
Rating Agent (GPT-4 Turbo)
    ↓ analyzes log + screenshots
Database (Supabase)
    ├─ ratings table (rating, one_sentence_take, confidence)
    └─ test_logs table (full log data for transparency)
```

## Components

### 1. `rating_agent.py`
Main agent module with:
- **GPT-4 Turbo integration** (`gpt-4-turbo-2024-04-09`)
- **Few-shot learning** with 9 example ratings (3 per tier)
- **Structured prompts** with rating criteria and context
- **Confidence scoring** (0-100) with automatic flagging for manual review (<70%)
- **Database storage** for ratings and test logs
- **Token optimization** (truncates logs >10K tokens)
- **Error handling** with fallback to "pending_review"

### 2. `mock_test_logs.py`
10 realistic mock test logs:
- 5 Green: Fast, working tools (ChatGPT, Perplexity AI, Claude, Copy.ai, Jasper)
- 3 Yellow: Friction points (Midjourney, Stable Diffusion WebUI, LangChain)
- 2 Red: Broken tools (broken site, vaporware)

### 3. `validate_rating_agent.py`
Validation script that:
- Tests agent on all 10 mock logs
- Calculates accuracy (target: 90%+ = 9/10 correct)
- Generates validation report with confidence scores
- Supports dry-run mode to validate mock data structure

## Installation

### 1. Install Dependencies

```bash
cd /Users/austenallred/clawd/bmad-factory/projects/aiweekly
source venv/bin/activate
pip install -r backend/requirements.txt
```

### 2. Set Environment Variables

Add to `.env`:

```bash
# OpenAI API Key (required for rating agent)
OPENAI_API_KEY=sk-...

# Supabase (required for database storage)
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_KEY=your-service-role-key
```

### 3. Verify Installation

```bash
cd backend/testing
python3 validate_rating_agent.py --dry-run
```

## Usage

### CLI Usage

```bash
# Analyze a test log and print rating
python3 rating_agent.py \
  --test-log /path/to/test_log.json \
  --tool-id <uuid>

# Store rating in database
python3 rating_agent.py \
  --test-log /path/to/test_log.json \
  --tool-id <uuid> \
  --store

# Save output to file
python3 rating_agent.py \
  --test-log /path/to/test_log.json \
  --tool-id <uuid> \
  --output rating_result.json
```

### Programmatic Usage

```python
from rating_agent import RatingAgent

# Initialize agent
agent = RatingAgent()

# Analyze test log
rating_result = await agent.analyze_and_rate(
    test_log=test_log_data,
    tool_id="uuid-here"
)

# Check result
print(f"Rating: {rating_result['rating']}")
print(f"Confidence: {rating_result['confidence']}%")
print(f"Take: {rating_result['one_sentence_take']}")
print(f"Needs Review: {rating_result['needs_review']}")

# Store in database
db_result = await agent.store_rating(
    tool_id="uuid-here",
    rating_result=rating_result,
    test_log=test_log_data
)
```

## Validation

### Run Validation Suite

```bash
cd backend/testing

# Full validation with OpenAI API (requires OPENAI_API_KEY)
python3 validate_rating_agent.py

# Dry-run validation (no API calls)
python3 validate_rating_agent.py --dry-run

# Custom output file
python3 validate_rating_agent.py --output my_validation_report.json
```

### Validation Output

```
================================================================================
RATING AGENT VALIDATION SUMMARY
================================================================================

Total Tests: 10
Correct: 9 ✅
Incorrect: 1 ❌
Errors: 0 ⚠️

Accuracy: 90.0%
Target: 90%+ (9/10 correct)
✅ VALIDATION PASSED - Target accuracy met!

Rating Distribution:
  Green:  5 (expected: 5)
  Yellow: 3 (expected: 3)
  Red:    2 (expected: 2)

Detailed Results:
--------------------------------------------------------------------------------
1. ✅ chatgpt
   Expected: green | Actual: green | Confidence: 95%
   Take: ChatGPT delivers exceptional conversational AI with minimal setup...

2. ✅ perplexity-ai
   Expected: green | Actual: green | Confidence: 93%
   Take: Perplexity AI offers a streamlined search experience...

[... etc ...]
```

## Database Schema

### `ratings` Table

```sql
CREATE TABLE ratings (
  id UUID PRIMARY KEY,
  tool_id UUID REFERENCES tools(id),
  rating TEXT NOT NULL,  -- 'green', 'yellow', or 'red'
  one_sentence_take TEXT NOT NULL,
  test_duration_seconds INTEGER,
  confidence_score INTEGER,  -- 0-100
  tested_at TIMESTAMPTZ,
  tested_by TEXT DEFAULT 'ai_agent',
  is_published BOOLEAN DEFAULT FALSE,
  published_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ,
  updated_at TIMESTAMPTZ
);
```

### `test_logs` Table

```sql
CREATE TABLE test_logs (
  id UUID PRIMARY KEY,
  rating_id UUID REFERENCES ratings(id),
  log_data JSONB NOT NULL,
  screenshots TEXT[],
  execution_time_ms INTEGER,
  container_id TEXT,
  exit_code INTEGER,
  error_message TEXT,
  created_at TIMESTAMPTZ
);
```

## Prompt Engineering

The agent uses **few-shot learning** with 9 carefully crafted examples:
- 3 Green examples (ChatGPT, GitHub Copilot, Perplexity)
- 3 Yellow examples (Midjourney, Stable Diffusion WebUI, LangChain)
- 3 Red examples (broken site, offline API, vaporware)

Each example includes:
- Tool name and category
- Duration and exit code
- Key observations and errors
- Rating + one-sentence take
- Confidence score + reasoning

This teaches the model to:
- Distinguish between rating tiers consistently
- Weight different factors (speed, errors, functionality)
- Write concise, informative takes
- Self-assess confidence accurately

## Token Optimization

To stay within GPT-4 Turbo's context limits and reduce costs:
- Truncates steps to first 20 (most important for understanding flow)
- Limits observations to first 15 (key insights)
- Caps errors at first 10 (critical issues)
- Total prompt size: ~3-5K tokens
- Cost per rating: ~$0.05-0.10

## Confidence Thresholding

Ratings with confidence <70% are automatically flagged for manual review:
- Agent includes `needs_review: true` in response
- Manual reviewer can override or approve
- Prevents low-confidence ratings from auto-publishing

## Error Handling

If LLM call fails (timeout, API error, etc.):
- Rating set to `"pending_review"`
- Error message captured in `one_sentence_take`
- Confidence set to 0
- `needs_review` set to `true`
- System continues gracefully without crashing

## Integration Points

### Input: Test Runner (Story 2.3)
```json
{
  "tool_url": "https://example.com",
  "category": "code",
  "slug": "example-tool",
  "duration_ms": 180000,
  "exit_code": 0,
  "steps": [...],
  "observations": [...],
  "errors": [],
  "screenshots": [...]
}
```

### Output: Rating + Test Log
```json
{
  "rating": "green",
  "one_sentence_take": "Example tool delivers...",
  "confidence": 92,
  "reasoning": "Fast setup, no errors...",
  "needs_review": false
}
```

### Database: Stored Automatically
- `ratings` table: rating, take, confidence, tool_id
- `test_logs` table: full log data, screenshots, container info
- Both linked via `rating_id` foreign key

## Performance

- **Speed:** ~5-10 seconds per rating (depends on OpenAI API)
- **Cost:** ~$0.05-0.10 per rating (GPT-4 Turbo pricing)
- **Accuracy:** Target 90%+ (9/10 correct vs human judgment)
- **Throughput:** Can process ratings in parallel with rate limiting

## Future Enhancements

1. **Screenshot Analysis:** Include screenshots in GPT-4 Vision prompt
2. **Historical Context:** Factor in previous ratings for same tool
3. **Category-Specific Criteria:** Adjust rating criteria per category
4. **Batch Processing:** Rate multiple tools in a single API call
5. **A/B Testing:** Compare different prompt variations
6. **Active Learning:** Retrain on human feedback over time

## Testing Checklist

- [x] Agent accepts test log JSON + tool ID
- [x] Prompt includes rating criteria and few-shot examples
- [x] GPT-4 Turbo integration with structured JSON response
- [x] Returns rating, one_sentence_take, confidence, reasoning
- [x] Stores rating in `ratings` table with `is_published=false`
- [x] Stores full test log in `test_logs` table
- [x] Confidence threshold flags ratings <70% for review
- [x] One-sentence take is 2-3 sentences, clear and informative
- [x] 10 mock test logs created (5 green, 3 yellow, 2 red)
- [x] Validation script tests accuracy on mock logs
- [x] Dry-run mode validates mock data structure
- [x] Error handling for LLM timeouts/failures

## Deliverables

1. ✅ `rating_agent.py` - Main agent module
2. ✅ `mock_test_logs.py` - 10 realistic test cases
3. ✅ `validate_rating_agent.py` - Validation script
4. ✅ `RATING_AGENT_README.md` - This documentation
5. ✅ Database schema (Story 2.2) - Already deployed
6. ✅ OpenAI SDK added to `requirements.txt`

## Completion Report

See: `/Users/austenallred/clawd/bmad-factory/projects/aiweekly/implementation-artifacts/STORY-2.4-COMPLETION.md`
