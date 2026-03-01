# AI Weekly Testing Framework

**Story 2.3 - Playwright Automation Scripts**

Automated browser-based testing of AI tools using Playwright.

## Quick Start

### 1. Install Dependencies

```bash
pip install playwright==1.40.0
playwright install chromium
```

### 2. Run a Test

```bash
python -m testing.test_runner \
  --url "https://github.com" \
  --category code \
  --slug github
```

### 3. View Results

The script outputs JSON to stdout:

```json
{
  "tool_url": "https://github.com",
  "category": "code",
  "slug": "github",
  "steps": [...],
  "observations": [...],
  "errors": [],
  "screenshots": [...],
  "duration_ms": 6543,
  "exit_code": 0,
  "tested_at": "2024-02-28T12:00:00.000Z"
}
```

## Features

- ✅ **CLI Interface** - Simple command-line usage
- ✅ **Category Strategies** - Code, Image, Data, API tool testing
- ✅ **Screenshot Capture** - 3 screenshots per test (initial, signup, action)
- ✅ **JSON Logging** - Structured output for orchestration
- ✅ **Error Handling** - Graceful timeouts and failures
- ✅ **Signup Detection** - Automatic signup flow handling

## Categories

### Code Tools
Tests code editors by typing "hello world" and clicking run.

### Image Tools
Tests image generation prompts or upload buttons.

### Data Tools
Tests data upload and CSV analysis functionality.

### API Tools
Detects API keys, endpoints, and documentation.

## Documentation

- **Full Guide:** [TESTING_GUIDE.md](./TESTING_GUIDE.md)
- **Completion Report:** [STORY-2.3-COMPLETION.md](../../implementation-artifacts/STORY-2.3-COMPLETION.md)

## Validation

Run validation tests:

```bash
python testing/validate_framework.py
```

Expected output: 5/5 tests passed (3 green, 1 yellow, 1 red)

## Integration

Designed for integration with:
- **Story 2.1**: Docker containers
- **Story 2.4**: Rating agent (LLM-powered)
- **Story 2.10**: Celery orchestration

## Exit Codes

- `0` - Success
- `1` - Failure (crash, navigation error)
- `124` - Timeout (>10s)

## Files

```
testing/
├── README.md                   # This file
├── TESTING_GUIDE.md           # Full documentation
├── test_runner.py             # Main test runner
├── category_strategies.py     # Category-specific tests
├── screenshot_utils.py        # Screenshot management
├── validate_framework.py      # Validation testing
└── __init__.py               # Module exports
```

## Author

Amelia, BMAD Developer  
Story 2.3 - February 28, 2026
