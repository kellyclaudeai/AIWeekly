# Deep Review Generator (Story 2.6)

LLM-powered agent that creates comprehensive 1,500-word deep reviews following a 13-section framework.

## Quick Start

### Installation

```bash
# Ensure dependencies are installed
pip install openai python-dotenv

# Set OpenAI API key
export OPENAI_API_KEY="your-api-key-here"
```

### Run Validation Test

```bash
cd backend
python testing/validate_review_generator.py --save-reviews
```

This will:
- Generate reviews for 5 mock tools
- Validate markdown structure
- Check all 13 sections are present
- Save reviews to `testing/generated_reviews/`

## Usage

### CLI Interface

```bash
# Generate a single review
python testing/review_generator.py \
  --tool-metadata path/to/tool_metadata.json \
  --tool-id <uuid> \
  --test-results path/to/test_results.json \
  --rating path/to/rating.json \
  --store \
  --output review.md
```

**Arguments:**
- `--tool-metadata` (required): JSON file with tool information (name, url, description, category, pricing)
- `--tool-id` (required): UUID of the tool being reviewed
- `--test-results` (optional): Test log data from test_runner.py
- `--rating` (optional): Rating result from rating_agent.py
- `--store`: Store review in database (requires SUPABASE credentials)
- `--output`: Save markdown to file

### Programmatic Interface

```python
from testing.review_generator import ReviewGenerator
import asyncio

async def generate_review_example():
    # Initialize generator
    generator = ReviewGenerator()
    
    # Tool metadata
    tool_metadata = {
        "name": "Example AI Tool",
        "url": "https://example.com",
        "description": "AI-powered productivity tool",
        "category": "code",
        "pricing": {
            "free_tier": True,
            "paid_tier": "$20/month"
        }
    }
    
    # Optional: test results from test_runner.py
    test_results = {
        "duration_ms": 180000,
        "exit_code": 0,
        "observations": ["Feature works well", "Fast response time"],
        "errors": []
    }
    
    # Optional: rating from rating_agent.py
    rating_data = {
        "rating": "green",
        "one_sentence_take": "Excellent tool with great UX",
        "confidence": 90
    }
    
    # Generate review
    result = await generator.generate_review(
        tool_metadata,
        test_results,
        rating_data
    )
    
    if result["status"] == "success":
        print(f"Review generated: {result['word_count']} words")
        print(result["content_markdown"])
        
        # Store in database
        db_result = await generator.store_review(
            tool_id="your-tool-uuid",
            review_data=result
        )
        print(f"Stored with ID: {db_result['review_id']}")
    else:
        print(f"Generation failed: {result['error']}")

# Run
asyncio.run(generate_review_example())
```

## Review Structure (13 Sections)

Every review includes these sections:

1. **Executive Summary** (~200 words) - What it is, strengths, limitations, target users
2. **What It Does** (~150 words) - Core functionality and how it works
3. **Who Should Use It** (~150 words) - Target audience and use cases
4. **Installation Guide** (~250 words) - Step-by-step setup instructions
5. **Key Features** (~300 words) - Detailed breakdown of capabilities
6. **Use Cases** (~300 words) - Concrete examples across user types
7. **Pricing** (~150 words) - Pricing analysis and value proposition
8. **Performance Benchmarks** (~200 words) - Testing results with metrics
9. **Limitations & Gotchas** (~200 words) - Honest assessment of weaknesses
10. **Alternatives & Competitors** (~150 words) - Comparison to similar tools
11. **Bottom Line** (~150 words) - Final verdict and recommendations
12. **Methodology** (~75 words) - Testing approach
13. **Last Updated** - Current date

**Target Word Count:** 1,200-1,800 words total

## Input Data Format

### Tool Metadata (required)

```json
{
  "name": "Tool Name",
  "url": "https://tool-website.com",
  "description": "Brief description of what the tool does",
  "category": "code|image|data|audio|api|other",
  "pricing": {
    "free_tier": true,
    "free_features": "What's included in free tier",
    "paid_tier": "$X/month",
    "paid_features": "What's included in paid tier"
  }
}
```

### Test Results (optional)

```json
{
  "duration_ms": 180000,
  "exit_code": 0,
  "observations": [
    "Observation 1",
    "Observation 2"
  ],
  "errors": [
    "Error message 1"
  ],
  "screenshots": ["screenshot1.png", "screenshot2.png"]
}
```

### Rating Data (optional)

```json
{
  "rating": "green|yellow|red",
  "one_sentence_take": "Brief summary of rating",
  "confidence": 85,
  "reasoning": "Why this rating was assigned"
}
```

## Output Format

### Success Response

```json
{
  "status": "success",
  "content_markdown": "# Review Title\n\n## Executive Summary\n...",
  "word_count": 1450,
  "validation": {
    "has_h1_title": true,
    "all_sections_present": true,
    "missing_sections": [],
    "word_count_valid": true,
    "word_count": 1450
  }
}
```

### Error Response

```json
{
  "status": "pending_generation",
  "content_markdown": null,
  "word_count": 0,
  "error": "LLM timeout after 60 seconds"
}
```

## Configuration

Edit constants in `ReviewGenerator` class:

```python
# Model configuration
MODEL = "gpt-4-turbo-2024-04-09"
MAX_TOKENS = 4096
TEMPERATURE = 0.7

# Word count targets
MIN_WORD_COUNT = 1200
MAX_WORD_COUNT = 1800

# Timeout configuration
TIMEOUT_SECONDS = 60
```

## Database Schema

Reviews are stored in the `reviews` table:

| Column | Type | Description |
|--------|------|-------------|
| id | UUID | Primary key |
| tool_id | UUID | Foreign key to tools table |
| content_markdown | TEXT | Full review in markdown |
| content_html | TEXT | Rendered HTML (optional) |
| word_count | INTEGER | Auto-calculated by trigger |
| author | TEXT | "ai_agent" by default |
| is_published | BOOLEAN | false by default |
| published_at | TIMESTAMPTZ | Set when published |
| created_at | TIMESTAMPTZ | Auto-set |
| updated_at | TIMESTAMPTZ | Auto-updated |

## Performance

- **Average generation time:** ~37 seconds per review
- **Cost per review:** ~$0.20-$0.30 (GPT-4 Turbo)
- **Success rate:** 100% in testing (5/5 mock tools)
- **Timeout handling:** Falls back to `pending_generation` status

## Error Handling

The generator handles:
- **LLM timeouts** → Returns `pending_generation` status
- **API errors** → Logs error and returns error response
- **Invalid responses** → Validates required fields
- **Database errors** → Raises exception with details

## Validation

Each review is validated for:
- ✅ H1 title present
- ✅ All 13 sections present
- ✅ Proper markdown formatting
- ⚠️ Word count in range (1,200-1,800 preferred but not strict)

## Testing

### Run Validation Suite

```bash
python testing/validate_review_generator.py --save-reviews
```

### Run Single Tool Test

```python
python -c "
import asyncio
import json
from testing.review_generator import ReviewGenerator

async def test():
    with open('testing/mock_tools_for_reviews.json', 'r') as f:
        tools = json.load(f)
    
    gen = ReviewGenerator()
    result = await gen.generate_review(tools[0])
    
    print(f\"Status: {result['status']}\")
    print(f\"Word count: {result['word_count']}\")

asyncio.run(test())
"
```

## Integration with Pipeline

Typical workflow:

1. **Tool Discovery** → Tool added to database
2. **Automated Testing** (Story 2.3) → Test logs generated
3. **Rating Agent** (Story 2.4) → Traffic-light rating assigned
4. **Review Generator** (Story 2.6) → Deep review created ← YOU ARE HERE
5. **Editorial Review** → Human editor reviews and publishes
6. **Newsletter** → Published reviews included in email

## Troubleshooting

### "max_tokens is too large" error

GPT-4 Turbo max is 4096. If you see this error, ensure `MAX_TOKENS = 4096` (not higher).

### Reviews too short (<1,200 words)

The prompt has been optimized for longer content. To increase word count:
1. Adjust section word targets in prompt
2. Add more detail to few-shot example
3. Increase temperature slightly (0.7 → 0.8)

### Timeout errors

Increase `TIMEOUT_SECONDS` if reviews consistently time out, or check network/API status.

### Database connection issues

Ensure `SUPABASE_URL` and `SUPABASE_SERVICE_KEY` are set in environment.

## Files

- `review_generator.py` - Main generator class
- `validate_review_generator.py` - Validation test suite
- `mock_tools_for_reviews.json` - Test data (5 mock tools)
- `generated_reviews/` - Output directory for test reviews
- `REVIEW_GENERATOR_README.md` - This file

## Related Stories

- **Story 2.3:** Container-based testing framework
- **Story 2.4:** Traffic-light rating agent (provides input to this)
- **Story 2.7:** Review content storage (database schema)

---

**Documentation Updated:** February 28, 2026  
**Story:** 2.6 — Deep Review Generation
