# AI Weekly Testing Framework - Guide

## Story 2.3: Playwright Automation Scripts

This testing framework provides automated browser-based testing of AI tools using Playwright.

## Installation

### 1. Install Playwright

```bash
# In your virtual environment
pip install playwright==1.40.0

# Install browser binaries
playwright install chromium
```

### 2. Verify Installation

```bash
python3 -c "from playwright.sync_api import sync_playwright; print('Playwright ready!')"
```

## Usage

### Basic Command

```bash
python -m testing.test_runner \
  --url "https://example-ai-tool.com" \
  --category code \
  --slug example-tool
```

### Parameters

- `--url`: Tool URL to test (required)
- `--category`: Tool category - choices: `code`, `image`, `data`, `api`, `other` (required)
- `--slug`: Tool slug for screenshot naming (required)
- `--headless`: Run browser in headless mode (default: True)

### Category-Specific Testing

#### Code Tools (`--category code`)
- Detects code editors (Monaco, CodeMirror, textareas)
- Types test code: `print('hello world')`
- Attempts to click "Run" button
- Checks for output

**Example tools:**
- Replit
- GitHub Codespaces
- CodePen

#### Image Tools (`--category image`)
- Detects image generation prompts
- Types test prompt: "a cute cat sitting on a laptop"
- Clicks "Generate" button
- Checks for image elements
- Detects upload buttons

**Example tools:**
- Midjourney
- DALL-E
- Stable Diffusion

#### Data Tools (`--category data`)
- Detects file upload inputs (CSV/Excel)
- Detects data input textareas
- Types test CSV data
- Clicks "Analyze" or "Process" button

**Example tools:**
- Tableau Public
- Google Data Studio
- Data analysis platforms

#### API Tools (`--category api`)
- Detects API key inputs
- Detects endpoint URL inputs
- Counts code examples in documentation

**Example tools:**
- OpenAI Playground
- Anthropic Console
- API documentation sites

## Output

The script returns a JSON log to stdout with the following structure:

```json
{
  "tool_url": "https://example.com",
  "category": "code",
  "slug": "example-tool",
  "steps": [
    {
      "timestamp_ms": 123,
      "step": "navigate",
      "details": "Loading https://example.com"
    },
    {
      "timestamp_ms": 2456,
      "step": "screenshot_initial",
      "details": "Saved to /tmp/screenshots/..."
    }
  ],
  "observations": [
    "Page loaded successfully: https://example.com",
    "Found code editor: textarea[class*=\"editor\"]",
    "Typed 'hello world' code into editor"
  ],
  "errors": [],
  "screenshots": [
    "/tmp/screenshots/example-tool-20240228-120000-initial.png",
    "/tmp/screenshots/example-tool-20240228-120005-after_signup.png",
    "/tmp/screenshots/example-tool-20240228-120010-after_action.png"
  ],
  "duration_ms": 8543,
  "exit_code": 0,
  "tested_at": "2024-02-28T12:00:00.000Z"
}
```

## Exit Codes

- `0`: Success - test completed without critical errors
- `1`: Failure - test execution failed (crash, navigation error)
- `124`: Timeout - page load or action exceeded timeout (10 seconds)

## Screenshots

Screenshots are saved to `/tmp/screenshots/` with the following naming convention:

```
{slug}-{timestamp}-{step}.png
```

Where:
- `slug`: Tool slug from command line
- `timestamp`: UTC timestamp (YYYYMMDD-HHMMSS)
- `step`: Screenshot identifier (`initial`, `after_signup`, `after_action`)

### Example Screenshots

```
chatgpt-20240228-120000-initial.png
chatgpt-20240228-120005-after_signup.png
chatgpt-20240228-120010-after_action.png
```

## Error Handling

The framework handles errors gracefully:

### Timeout Errors
- Each action has a 10-second timeout
- Page load timeout: 10 seconds
- Returns exit code `124`

### Navigation Errors
- Invalid URLs
- Network failures
- Returns exit code `1`

### Element Not Found
- Logs observation: "No [element] found"
- Continues with test
- Does not fail the entire test

## Test Flow

1. **Navigate**: Load tool URL (10s timeout)
2. **Screenshot 1**: Capture initial page
3. **Signup Detection**: Look for signup/login buttons
4. **Signup Form**: Fill email (`test@aiweekly.test`) and password
5. **Screenshot 2**: Capture after signup (if attempted)
6. **Category Test**: Execute category-specific interaction
7. **Screenshot 3**: Capture after first action
8. **Finalize**: Return JSON log with results

## Example Test Runs

### Test 1: Code Tool (Expected: Green)

```bash
python -m testing.test_runner \
  --url "https://replit.com" \
  --category code \
  --slug replit
```

**Expected outcome:**
- Finds code editor
- Types hello world
- Finds run button
- Exit code: 0

### Test 2: Image Tool (Expected: Yellow)

```bash
python -m testing.test_runner \
  --url "https://www.midjourney.com" \
  --category image \
  --slug midjourney
```

**Expected outcome:**
- Signup required (complex flow)
- No immediate access to generation
- Exit code: 0 (but limited interaction)

### Test 3: Broken Tool (Expected: Red)

```bash
python -m testing.test_runner \
  --url "https://invalid-tool-url.fake" \
  --category other \
  --slug broken-tool
```

**Expected outcome:**
- Navigation timeout
- Exit code: 124

## Integration with Orchestrator

The test runner is designed to be called from the Celery orchestrator (Story 2.10):

```python
import subprocess
import json

result = subprocess.run(
    [
        "python", "-m", "testing.test_runner",
        "--url", tool.url,
        "--category", tool.category,
        "--slug", tool.slug
    ],
    capture_output=True,
    text=True,
    timeout=600  # 10-minute max
)

test_log = json.loads(result.stdout)
exit_code = result.returncode
```

## Troubleshooting

### "Playwright not installed"

```bash
pip install playwright==1.40.0
playwright install chromium
```

### "Screenshot directory not writable"

```bash
mkdir -p /tmp/screenshots
chmod 755 /tmp/screenshots
```

### "Timeout errors on all tests"

- Check internet connection
- Increase timeout in `test_runner.py` (line 102)
- Try with `--headless=False` to debug visually

### "Module not found: testing"

Run from the backend directory:

```bash
cd backend
python -m testing.test_runner --url ... --category ... --slug ...
```

## Next Steps

After Story 2.3 is complete:

- **Story 2.4**: Rating Agent (analyzes test logs, assigns 🟢🟡🔴)
- **Story 2.5**: Test Log Pages (public transparency)
- **Story 2.10**: Orchestration (Celery queue integration)

## Performance

- **Average test duration**: 8-15 seconds
- **Timeout**: 10 seconds per action
- **Total timeout**: 60 minutes (Docker container limit)
- **Parallel capacity**: 3 tests simultaneously

## Limitations

1. **Complex signup flows**: May fail on multi-step auth (OAuth, captcha)
2. **Dynamic content**: May miss lazy-loaded elements
3. **Custom frameworks**: May not detect non-standard UI elements
4. **Rate limiting**: Some tools may block automated access

## Future Enhancements

- LLM-assisted DOM navigation (GPT-4V to identify buttons)
- Screenshot-based element detection
- Multi-step workflow testing
- Performance benchmarking (page load speed, tool response time)
