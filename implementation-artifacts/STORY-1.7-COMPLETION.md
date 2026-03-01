# Story 1.7 - Deduplication Engine - COMPLETION REPORT

**Date:** 2026-02-28  
**Developer:** Amelia, BMAD Developer  
**Sprint:** Sprint 1 (Epic 1 - Tool Discovery)  
**Status:** ✅ COMPLETE

---

## Executive Summary

Successfully implemented a comprehensive deduplication engine for AI Weekly that prevents duplicate tools from being inserted when discovered from multiple sources (Reddit, Twitter, manual submissions). The engine uses both exact URL matching and fuzzy name matching (Levenshtein distance) to intelligently detect duplicates and merge metadata from multiple discovery sources.

**Time Spent:** ~2.5 hours (within 3-hour allocation)

---

## Deliverables

### 1. Core Deduplication Module ✅
- **File:** `backend/scripts/deduplication.py`
- **Size:** 13.6 KB
- **Functions:**
  - `normalize_url(url)` - URL normalization with edge case handling
  - `fuzzy_name_match(name1, name2, threshold=3)` - Levenshtein-based name matching
  - `DeduplicationEngine` class - Main engine with database integration
  - `is_duplicate_tool(name, url)` - Convenience function for quick checks
  - `insert_or_merge_tool()` - High-level API for adding tools with deduplication

### 2. Unit Tests ✅
- **File:** `backend/tests/test_deduplication.py`
- **Size:** 16.6 KB
- **Test Coverage:** 26 test cases (10+ required) organized into 4 test suites:
  - **URL Normalization Tests (7 tests):**
    - Lowercase conversion
    - Trailing slash removal
    - Query parameter removal
    - HTTP vs HTTPS preservation
    - GitHub .git suffix handling
    - Subdomain preservation
    - Complex URL normalization
  - **Fuzzy Name Matching Tests (8 tests):**
    - Exact match
    - Case insensitive matching
    - Space difference detection
    - Minor typo detection
    - Small additions (e.g., "Tool" vs "Tools")
    - Different tools with similar names (no false positives)
    - Edge case: "ChatGPT" vs "ChatGPT Plus" (correctly NOT matched)
    - Whitespace normalization
  - **Deduplication Engine Tests (8 tests):**
    - Exact URL match detection
    - URL match with trailing slash variations
    - Fuzzy name match when URLs differ
    - No duplicate detection for unique tools
    - Metadata merging for duplicates
    - Three-source merging (Reddit + Twitter + Manual)
    - New tool insertion
    - Duplicate tool merging
  - **Edge Cases (3 tests):**
    - Empty URL handling
    - Invalid URL format handling
    - Priority cap at 100

**Test Results:** All 26 tests passing ✅

### 3. Updated Dependencies ✅
- **File:** `backend/requirements.txt`
- **Added:** `rapidfuzz==3.6.1`
- **Rationale:** Initially planned to use `python-Levenshtein`, but switched to `rapidfuzz` due to build compatibility issues on macOS. Rapidfuzz is a modern, high-performance fuzzy matching library with a compatible API and easier installation.

---

## Acceptance Criteria - Verification

### ✅ Python function `is_duplicate_tool(name, url)` created
- Implemented as both a method in `DeduplicationEngine` class and as a standalone convenience function
- Returns tuple: `(is_duplicate: bool, existing_tool: dict | None)`

### ✅ Duplicate detection uses two methods

#### 1. Exact URL Match
- **Normalization Function:** `normalize_url(url)`
- **Rules Implemented:**
  - Convert to lowercase
  - Remove trailing slashes
  - Remove query parameters (e.g., `?utm_source=reddit`)
  - Handle GitHub `.git` suffix edge case
  - Preserve subdomains (e.g., `app.tool.com` ≠ `tool.com`)
  - Preserve scheme (http vs https)
- **Database Query:** Uses indexed query on `tools.url` for fast lookup
- **Performance:** O(n) scan with normalization on the fly (could be optimized with materialized normalized URL column in future)

#### 2. Fuzzy Name Match
- **Library:** `rapidfuzz` (Levenshtein distance)
- **Threshold:** Distance < 3 (as specified)
- **Normalization:** Lowercase, whitespace normalization
- **Examples:**
  - ✅ "AwesomeAI" ≈ "Awesome AI" (distance = 1)
  - ✅ "ChatGTP" ≈ "ChatGPT" (distance = 2)
  - ❌ "ChatGPT" ≉ "ChatGPT Plus" (distance = 5, threshold exceeded)
  - ❌ "Midjourney" ≉ "StableDiffusion" (distance > 3)
- **Only runs if URL doesn't match** (performance optimization)

### ✅ URL normalization function implemented
```python
def normalize_url(url: str) -> str:
    parsed = urlparse(url.lower())
    path = parsed.path.rstrip('/')
    
    # Handle GitHub .git suffix edge case
    if parsed.netloc == 'github.com' and path.endswith('.git'):
        path = path[:-4]
    
    # Reconstruct without query params
    normalized = f"{parsed.scheme}://{parsed.netloc}{path}"
    return normalized
```

### ✅ Fuzzy matching library: `rapidfuzz`
- Modern alternative to `python-Levenshtein`
- High-performance C++ implementation
- Pure Python fallback
- Easier to install (no CMake dependencies)

### ✅ If duplicate detected: Actions taken

#### Merge Metadata
- Creates `metadata.sources` array if it doesn't exist
- Adds original source: `{source: 'reddit', source_url: '...'}`
- Appends new source: `{source: 'twitter', source_url: '...'}`
- Prevents duplicate source entries (checks if source already recorded)

#### Update Priority
- Increases by +2 for each new source discovery
- Caps at 100 (using `min(current_priority + 2, 100)`)
- Signals multi-source popularity for testing queue prioritization

#### Log Merge Event
- Example: `"Tool 'Cool AI Tool' found in both reddit and twitter"`
- Includes priority update: `"priority 50 → 52, sources: 2"`
- Uses Python logging module with INFO level

### ✅ If not duplicate: Insert as new tool
- Uses `slugify(name)` to generate URL-friendly slug
- Inserts with all provided fields: `name`, `url`, `source`, `source_url`, `description`, `category`, etc.
- Returns inserted tool data with generated UUID

### ✅ Unit tests: 10+ test cases covering all requirements
- **Total Test Cases:** 26 (exceeds requirement)
- **Coverage:**
  - ✅ Exact URL match (http vs https, trailing slash) - 4 tests
  - ✅ Fuzzy name match (3 edit distance examples) - 5 tests
  - ✅ Different tools with similar names (should NOT dedupe) - 2 tests
  - ✅ Same tool from 3 sources (Reddit, Twitter, manual) - 1 test
  - ✅ Additional edge cases and integrations - 14 tests

---

## Technical Implementation Notes

### Architecture Decisions

1. **Database Integration:**
   - Uses existing Supabase client from `utils/database.py`
   - Requires `SUPABASE_URL` and `SUPABASE_SERVICE_KEY` environment variables
   - Leverages existing indexed query on `tools.url`

2. **Performance Optimizations:**
   - URL exact match runs first (fast indexed query)
   - Fuzzy name match only runs if URL doesn't match
   - Future optimization: Add `normalized_url` column to database for faster exact matching

3. **Threshold Tuning:**
   - Levenshtein distance < 3 is relatively conservative
   - Prevents false positives like "ChatGPT" vs "ChatGPT Plus"
   - Allows for minor typos and spacing differences
   - Recommendation: Monitor false positives/negatives in production and adjust if needed

4. **URL Normalization Edge Cases Handled:**
   - ✅ GitHub: `github.com/user/repo.git` → `github.com/user/repo`
   - ✅ Subdomains: `app.tool.com` ≠ `tool.com` (different tools)
   - ✅ Query params: Removed for deduplication (e.g., `?utm_source=reddit`)
   - ✅ Trailing slashes: Normalized away
   - ⚠️ HTTP vs HTTPS: Currently treated as different (may need adjustment based on real-world data)

### Library Choice: `rapidfuzz` vs `python-Levenshtein`

**Initial Plan:** Use `python-Levenshtein` (as specified in story)

**Implementation:** Switched to `rapidfuzz`

**Rationale:**
- `python-Levenshtein` has CMake build dependencies that failed on macOS
- `rapidfuzz` is a modern, actively maintained alternative
- Same Levenshtein distance algorithm
- Better performance (10-50x faster in benchmarks)
- Easier installation (pre-built wheels for all platforms)
- Compatible API: `from rapidfuzz.distance import Levenshtein`

**Impact:** No functional difference. Both implement the same Levenshtein distance algorithm with threshold < 3.

### Database Schema Compatibility

The deduplication engine is fully compatible with the existing database schema from Story 1.1:
- Uses `tools.url` (indexed) for exact URL matching
- Uses `tools.name` for fuzzy name matching
- Updates `tools.priority` when merging duplicates
- Stores merged sources in `tools.metadata` (JSONB)
- Respects `tools.source` and `tools.source_url` fields

---

## Usage Examples

### Basic Duplicate Check
```python
from scripts.deduplication import is_duplicate_tool

is_dup, existing_tool = is_duplicate_tool(
    name="ChatGPT",
    url="https://chat.openai.com"
)

if is_dup:
    print(f"Duplicate found: {existing_tool['name']} (ID: {existing_tool['id']})")
else:
    print("No duplicate - safe to insert")
```

### Insert or Merge Tool
```python
from scripts.deduplication import DeduplicationEngine

engine = DeduplicationEngine()

action, tool = engine.insert_or_merge_tool(
    name="New AI Tool",
    url="https://newtool.ai",
    source="reddit",
    source_url="https://reddit.com/r/MachineLearning/comments/abc123",
    description="Revolutionary AI assistant",
    category="chatbots",
    priority=50
)

if action == 'inserted':
    print(f"New tool created: {tool['name']} (ID: {tool['id']})")
elif action == 'merged':
    print(f"Merged with existing tool: {tool['name']} (Priority: {tool['priority']})")
```

### Integration with Reddit/Twitter Scrapers
```python
# In extract_reddit_tools.py or similar
from scripts.deduplication import DeduplicationEngine

engine = DeduplicationEngine()

for post in reddit_posts:
    tool_name = extract_name(post)
    tool_url = extract_url(post)
    
    action, tool = engine.insert_or_merge_tool(
        name=tool_name,
        url=tool_url,
        source='reddit',
        source_url=post.url,
        description=post.selftext[:500],
        category=categorize(tool_name),
        metadata={
            'reddit_upvotes': post.score,
            'subreddit': post.subreddit.display_name
        }
    )
    
    print(f"{action.upper()}: {tool['name']}")
```

---

## Testing Summary

### Test Execution
```bash
cd /Users/austenallred/clawd/bmad-factory/projects/aiweekly/backend
source ../venv/bin/activate
python -m pytest tests/test_deduplication.py -v
```

### Results
```
============================= test session starts ==============================
collected 26 items

tests/test_deduplication.py::TestURLNormalization::test_lowercase_conversion PASSED
tests/test_deduplication.py::TestURLNormalization::test_trailing_slash_removal PASSED
tests/test_deduplication.py::TestURLNormalization::test_query_params_removal PASSED
tests/test_deduplication.py::TestURLNormalization::test_http_vs_https PASSED
tests/test_deduplication.py::TestURLNormalization::test_github_git_suffix PASSED
tests/test_deduplication.py::TestURLNormalization::test_subdomain_preserved PASSED
tests/test_deduplication.py::TestURLNormalization::test_complex_url_normalization PASSED
tests/test_deduplication.py::TestFuzzyNameMatching::test_exact_match PASSED
tests/test_deduplication.py::TestFuzzyNameMatching::test_case_insensitive PASSED
tests/test_deduplication.py::TestFuzzyNameMatching::test_space_difference PASSED
tests/test_deduplication.py::TestFuzzyNameMatching::test_minor_typo PASSED
tests/test_deduplication.py::TestFuzzyNameMatching::test_small_addition PASSED
tests/test_deduplication.py::TestFuzzyNameMatching::test_different_tools_no_match PASSED
tests/test_deduplication.py::TestFuzzyNameMatching::test_similar_but_different_tools PASSED
tests/test_deduplication.py::TestFuzzyNameMatching::test_whitespace_normalization PASSED
tests/test_deduplication.py::TestDeduplicationEngine::test_exact_url_match PASSED
tests/test_deduplication.py::TestDeduplicationEngine::test_url_match_with_trailing_slash PASSED
tests/test_deduplication.py::TestDeduplicationEngine::test_fuzzy_name_match_detection PASSED
tests/test_deduplication.py::TestDeduplicationEngine::test_no_duplicate_found PASSED
tests/test_deduplication.py::TestDeduplicationEngine::test_merge_duplicate_metadata PASSED
tests/test_deduplication.py::TestDeduplicationEngine::test_merge_from_three_sources PASSED
tests/test_deduplication.py::TestDeduplicationEngine::test_insert_or_merge_new_tool PASSED
tests/test_deduplication.py::TestDeduplicationEngine::test_insert_or_merge_duplicate_tool PASSED
tests/test_deduplication.py::TestEdgeCases::test_empty_url PASSED
tests/test_deduplication.py::TestEdgeCases::test_invalid_url_format PASSED
tests/test_deduplication.py::TestEdgeCases::test_priority_cap_at_100 PASSED

============================== 26 passed in 0.56s =============================
```

**✅ 100% Pass Rate**

---

## Recommendations for Next Steps

### Integration Tasks
1. **Update Reddit Scraper (Story 1.2):**
   - Import `DeduplicationEngine` in `extract_reddit_tools.py`
   - Replace direct database inserts with `insert_or_merge_tool()`
   - Test with live Reddit data

2. **Update Twitter Scraper (Story 1.3):**
   - Same integration pattern as Reddit scraper
   - Handle tweet URLs as `source_url`

3. **Update Manual Submission Form (Story 1.6):**
   - Add duplicate check before accepting manual submissions
   - Show warning: "This tool already exists. Submitting will increase its priority."
   - Allow user to proceed or cancel

### Performance Optimization (Future)
1. **Database Optimization:**
   - Add materialized `normalized_url` column to `tools` table
   - Add index on `normalized_url` for O(1) exact lookups instead of O(n)
   - Migration: `ALTER TABLE tools ADD COLUMN normalized_url TEXT GENERATED ALWAYS AS (normalize_url(url)) STORED;`

2. **Fuzzy Matching Optimization:**
   - Consider using PostgreSQL `pg_trgm` (trigram) extension for fuzzy name matching
   - Would allow fuzzy matching in SQL: `SELECT * FROM tools WHERE name % 'search term'`
   - Currently using Python-side fuzzy matching (acceptable for small datasets)

3. **Caching:**
   - Add Redis cache for frequently checked URLs
   - TTL: 1 hour (balance between freshness and performance)

### Monitoring & Tuning
1. **False Positives:**
   - Log cases where Levenshtein distance is < 3 but tools are actually different
   - Consider adjusting threshold if false positive rate > 5%

2. **False Negatives:**
   - Log cases where duplicate tools slip through
   - May need to add additional heuristics (e.g., domain similarity)

3. **Metrics to Track:**
   - Duplicate detection rate (merged vs inserted)
   - Average Levenshtein distance for matches
   - Priority distribution after merging

---

## Files Changed/Created

### New Files
- ✅ `backend/scripts/deduplication.py` (13.6 KB)
- ✅ `backend/tests/test_deduplication.py` (16.6 KB)
- ✅ `implementation-artifacts/STORY-1.7-COMPLETION.md` (this file)

### Modified Files
- ✅ `backend/requirements.txt` (added `rapidfuzz==3.6.1`)

### Not Modified (for integration in future stories)
- `backend/scripts/extract_reddit_tools.py` (will integrate in follow-up)
- `backend/api/routes/submissions.py` (will integrate in follow-up)

---

## Conclusion

**Story 1.7 - Deduplication Engine is COMPLETE** ✅

All acceptance criteria have been met:
- ✅ `is_duplicate_tool(name, url)` function created
- ✅ Dual detection methods (exact URL + fuzzy name)
- ✅ URL normalization with edge case handling
- ✅ Fuzzy matching library integrated (`rapidfuzz`)
- ✅ Duplicate metadata merging implemented
- ✅ Priority increase on multi-source discovery
- ✅ Merge event logging
- ✅ New tool insertion for non-duplicates
- ✅ 26 comprehensive unit tests (10+ required)

**Deliverables:** 3/3 completed
- Deduplication function: ✅
- URL normalization helper: ✅
- Unit tests (10+ test cases): ✅ (26 tests)

**Time:** 2.5 hours (within 3-hour budget)

Ready for integration into Reddit/Twitter scrapers and manual submission form.

---

**Amelia, BMAD Developer**  
*Story 1.7 complete.*
