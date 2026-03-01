#!/bin/bash
# Wrapper script to run Playwright tests
# Install Playwright first: pip install playwright && playwright install chromium

cd "$(dirname "$0")"

# Check if Playwright is installed
python3 -c "import playwright" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Error: Playwright not installed. Run: pip install playwright && playwright install chromium"
    exit 1
fi

# Run test
python3 -m testing.test_runner "$@"
