# Story 1.9 - Priority Scoring Logic
## Integration Notes for Story 1.10 (Scheduled Discovery Job)

### Overview
Story 1.9 implements priority scoring to rank discovered tools for testing order. This module is designed to be called by the scheduled job in Story 1.10.

---

## Integration Points

### 1. Module Import
```python
from scripts.priority_scoring import update_tool_priorities, calculate_priority_score
```

### 2. Database Integration
The priority scoring module uses the Supabase client to:
- Fetch all `pending` tools
- Calculate category distribution
- Update the `priority` field in the `tools` table

**Required environment variables:**
- `SUPABASE_URL` - Supabase project URL
- `SUPABASE_SERVICE_KEY` - Service role key (for write access)

### 3. Scheduled Job Integration

#### Option A: Batch Update (Recommended)
Run priority scoring on all pending tools after discovery runs complete:

```python
from scripts.priority_scoring import update_tool_priorities
from supabase import create_client
import os

# Initialize Supabase client
supabase = create_client(
    os.getenv('SUPABASE_URL'),
    os.getenv('SUPABASE_SERVICE_KEY')
)

# Run after Reddit/Twitter discovery scripts
def scheduled_discovery_job():
    # 1. Run Reddit discovery (Story 1.4)
    reddit_tools = extract_reddit_tools()
    
    # 2. Run Twitter discovery (Story 1.5)
    twitter_tools = extract_twitter_tools()
    
    # 3. Update priorities for all pending tools
    summary = update_tool_priorities(supabase, status_filter='pending')
    
    print(f"Updated {summary['total_tools']} tools")
    print(f"Average priority score: {summary['avg_score']:.2f}")
```

#### Option B: Individual Tool Scoring
Calculate score for individual tools as they're discovered:

```python
from scripts.priority_scoring import calculate_priority_score, get_category_counts

def process_discovered_tool(tool, all_pending_tools):
    # Get category distribution
    category_counts = get_category_counts(all_pending_tools)
    
    # Calculate priority score
    priority = calculate_priority_score(tool, category_counts)
    
    # Update tool in database
    supabase.table('tools').update({
        'priority': int(round(priority))
    }).eq('id', tool['id']).execute()
```

**Recommendation:** Use **Option A (Batch Update)** for better performance and consistency. It ensures all tools are scored with the same normalization scale.

---

## Command-Line Usage

The priority scoring script can also be run standalone:

```bash
# Update all pending tools
python backend/scripts/priority_scoring.py --status pending

# Dry run (calculate scores without updating database)
python backend/scripts/priority_scoring.py --status pending --dry-run

# Verbose output with debug logging
python backend/scripts/priority_scoring.py --status pending --verbose
```

---

## Scoring Algorithm

### Formula
```python
score = (
    (reddit_upvotes * 0.4) +
    (twitter_engagement * 0.3) +  # likes + retweets
    (category_diversity_bonus * 0.2) +
    (manual_submission_flag * 0.1)
)

normalized_score = min(100, score / max_score_seen * 100)
```

### Weights
- **Reddit upvotes:** 40% - High upvotes (500+) indicate strong community interest
- **Twitter engagement:** 30% - Likes + retweets combined
- **Category diversity:** 20% - +10 bonus for under-represented categories
- **Manual submission:** 10% - +5 bonus for user requests

### Edge Cases Handled
1. **New tools with 0 upvotes:** Falls back to time-based priority (older = higher)
2. **Twitter tools without engagement data:** Uses default median (10)
3. **Missing timestamps:** Defaults to mid-priority (50)
4. **Empty category counts:** No diversity bonus applied

---

## Database Schema Expectations

The priority scoring module expects tools to have:

```sql
CREATE TABLE tools (
    id UUID PRIMARY KEY,
    name TEXT NOT NULL,
    url TEXT NOT NULL,
    category TEXT NOT NULL,
    source TEXT,  -- 'reddit', 'twitter', 'manual_submission'
    status TEXT,  -- 'pending', 'tested', 'published'
    priority INTEGER DEFAULT 3,  -- Updated by this module
    discovered_at TIMESTAMP,
    metadata JSONB,  -- Contains engagement data
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);
```

### Metadata Structure

**Reddit tools (from Story 1.4):**
```json
{
  "source": {
    "platform": "reddit",
    "score": 342,
    "subreddit": "MachineLearning",
    "author": "username"
  }
}
```

**Twitter tools (from Story 1.5):**
```json
{
  "source": {
    "platform": "twitter",
    "engagement": {
      "likes": 150,
      "retweets": 45,
      "replies": 12
    }
  }
}
```

**Manual submissions (from Story 1.6):**
```json
{
  "source": "manual_submission",
  "submitted_by": "user@example.com"
}
```

---

## Performance Considerations

### Batch Processing
- Fetches all pending tools in a single query
- Calculates category counts once
- Updates priority field individually (Supabase limitation)

### Typical Performance
- **100 tools:** ~2-3 seconds
- **1000 tools:** ~20-30 seconds

### Optimization Tips
1. Run during off-peak hours (night/early morning)
2. Consider batching updates if tool count exceeds 1000
3. Add index on `status` column for faster filtering

---

## Testing

### Unit Tests
All 30 unit tests passed, covering:
- Reddit upvotes extraction (4 tests)
- Twitter engagement extraction (5 tests)
- Category diversity bonus (3 tests)
- Manual submission bonus (3 tests)
- Time-based priority (4 tests)
- Score calculation (6 tests)
- Category aggregation (2 tests)
- Integration scenarios (3 tests)

### Run Tests
```bash
cd backend
source venv/bin/activate
python -m pytest tests/test_priority_scoring.py -v
```

---

## Monitoring & Logging

The module provides INFO and DEBUG level logging:

```
INFO: Fetching tools with status='pending'...
INFO: Found 47 tools to score
INFO: Category distribution: {'code_generation': 12, 'image_video': 8, ...}
INFO: Max raw score: 245.50
INFO: Tool: CodeBuddy                    | Category: code_generation    | Score:  87
INFO: Tool: ImageGen Pro                 | Category: image_video        | Score:  72
...
INFO: Updated 47 tools successfully
```

### Recommended Monitoring
- Track average priority score over time (should stabilize)
- Alert if no tools updated (indicates discovery pipeline issue)
- Monitor processing time (should be < 1 second per 10 tools)

---

## Future Enhancements (Post-Sprint 1)

1. **User engagement tracking:** Incorporate clicks, shares from AI Weekly site
2. **Quality signals:** Factor in tool uptime, response time, error rates
3. **Recency boost:** Temporary boost for newly launched tools
4. **Category balancing:** Ensure minimum representation across all categories
5. **Machine learning:** Train model on historical testing results to predict quality

---

## Questions for Story 1.10 Implementation

1. **Scheduling frequency:** How often should priority scoring run?
   - **Recommendation:** Once per discovery cycle (e.g., if discovery runs every 6 hours, score after each run)

2. **Error handling:** What should happen if priority scoring fails?
   - **Recommendation:** Log error, send alert, but don't block discovery pipeline

3. **Priority range:** Should we enforce specific priority bands?
   - Current: 0-100 continuous scale
   - Alternative: 1-5 discrete levels (1=highest)

4. **Testing order:** Should testing strictly follow priority order?
   - **Recommendation:** Use priority as primary sort, but ensure category diversity in each batch

---

## Contact
For questions about priority scoring implementation:
- **Developer:** Amelia (BMAD Developer)
- **Story:** 1.9 - Priority Scoring Logic
- **Sprint:** Sprint 1 (Epic 1 - Tool Discovery)
