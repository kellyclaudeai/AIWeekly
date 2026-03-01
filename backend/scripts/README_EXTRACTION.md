# Reddit Tool Extraction Module

**Story 1.4** - Extract AI tool information from Reddit posts

## Quick Start

```python
from scripts.extract_reddit_tools import extract_tool_from_reddit_post

# Extract tools from a Reddit post (PRAW format)
tools = extract_tool_from_reddit_post(reddit_post)

for tool in tools:
    print(f"Found: {tool['name']} - {tool['url']}")
    print(f"Category: {tool['category']} (confidence: {tool['category_confidence']})")
```

## Usage

### Basic Extraction

```python
from scripts.extract_reddit_tools import RedditToolExtractor

# Create extractor
extractor = RedditToolExtractor()

# Extract from Reddit post
post = {
    'id': 'abc123',
    'title': 'Show HN: I built an AI coding assistant',
    'selftext': 'A tool for code completion and suggestions...',
    'url': 'https://github.com/user/tool',
    'author': 'developer',
    'score': 234,
    'created_utc': '2024-02-28T12:00:00',
    'subreddit': 'MachineLearning',
    'permalink': 'https://reddit.com/r/MachineLearning/comments/abc123',
    'num_comments': 42
}

tools = extractor.extract_tools_from_post(post)
```

### Skip URL Validation (for testing/demo)

```python
extractor = RedditToolExtractor(validate_urls=False)
tools = extractor.extract_tools_from_post(post)
```

### Custom Keywords Config

```python
extractor = RedditToolExtractor(keywords_path='/path/to/keywords.json')
```

## Output Format

Each extracted tool is a dictionary:

```python
{
    'name': str,              # Tool name (extracted from title)
    'url': str,               # Tool URL
    'description': str,       # First 200 chars of post body
    'slug': str,              # URL-friendly slug
    'category': str,          # Assigned category
    'category_confidence': float,  # Confidence score (0.0-1.0)
    'matched_keywords': list, # Keywords that matched
    'source': {
        'platform': 'reddit',
        'subreddit': str,
        'post_url': str,
        'author': str,
        'score': int,
        'timestamp': str,
        'post_id': str
    }
}
```

## Running Tests

```bash
cd backend
python -m pytest tests/test_reddit_extraction.py -v
```

Or run the test file directly:

```bash
python tests/test_reddit_extraction.py
```

## Running Demo

```bash
cd backend
python scripts/demo_reddit_extraction.py
```

## Configuration

Edit `backend/config/keywords.json` to customize:
- Positive keywords (tool indicators)
- Negative keywords (filters)
- URL patterns

## Integration with Story 1.2 (PRAW)

```python
from scripts.test_reddit_connection import RedditConnection
from scripts.extract_reddit_tools import extract_tool_from_reddit_post

# Fetch posts from Reddit
reddit_conn = RedditConnection()
reddit_conn.connect()
posts = reddit_conn.fetch_posts('MachineLearning', limit=50)

# Extract tools from each post
all_tools = []
for post in posts:
    tools = extract_tool_from_reddit_post(post)
    all_tools.extend(tools)

print(f"Extracted {len(all_tools)} tools from {len(posts)} posts")
```

## Features

✅ Keyword-based tool detection (positive/negative filtering)  
✅ URL extraction with regex patterns  
✅ Tool name extraction from titles  
✅ Description extraction (first 200 chars)  
✅ Slug generation  
✅ Category inference (Story 1.8 integration)  
✅ URL validation with HTTP accessibility check  
✅ Multiple URL handling (separate tool entries)  
✅ Source metadata capture  
✅ Comprehensive unit tests (12 tests, all passing)

## Dependencies

- `requests` - HTTP validation
- `praw` - Reddit API (Story 1.2)
- `tasks/category_assignment.py` - Category inference (Story 1.8)

## Next Steps

- **Story 1.5:** Relevance filtering using confidence scores
- **Story 1.7:** Deduplication logic for duplicate URLs
- **Story 1.9:** Automated Reddit discovery pipeline
