#!/usr/bin/env python3
"""
Demo test script for AI Weekly testing environment.
This script validates that the testing container is working correctly.
"""

import os
import sys
import time
from datetime import datetime
from pathlib import Path

def main():
    """Run demo test."""
    print("="*60)
    print("AI Weekly - Docker Testing Environment Demo")
    print("="*60)
    print()
    
    # Test 1: Environment variables
    print("✓ Test 1: Environment Variables")
    tool_slug = os.getenv('TOOL_SLUG', 'unknown')
    timeout = os.getenv('TEST_TIMEOUT', 'unknown')
    print(f"  TOOL_SLUG: {tool_slug}")
    print(f"  TEST_TIMEOUT: {timeout}")
    print()
    
    # Test 2: Python version
    print("✓ Test 2: Python Version")
    print(f"  Version: {sys.version}")
    print()
    
    # Test 3: Playwright availability
    print("✓ Test 3: Playwright Installation")
    try:
        from playwright.sync_api import sync_playwright
        print("  Playwright: ✓ Installed")
        
        with sync_playwright() as p:
            browsers = []
            if p.chromium:
                browsers.append("Chromium")
            if p.firefox:
                browsers.append("Firefox")
            if p.webkit:
                browsers.append("WebKit")
            print(f"  Browsers: {', '.join(browsers)}")
    except ImportError as e:
        print(f"  Playwright: ✗ Not available ({e})")
    print()
    
    # Test 4: Screenshot directory
    print("✓ Test 4: Screenshot Directory")
    screenshot_dir = Path("/tmp/screenshots")
    if screenshot_dir.exists():
        print(f"  Directory: ✓ {screenshot_dir}")
        print(f"  Writable: ✓ {os.access(screenshot_dir, os.W_OK)}")
        
        # Write test file
        test_file = screenshot_dir / f"test-{int(time.time())}.txt"
        test_file.write_text(f"Test written at {datetime.now()}")
        print(f"  Test file: ✓ {test_file.name}")
    else:
        print(f"  Directory: ✗ Not found")
    print()
    
    # Test 5: Network access (HTTP/HTTPS only)
    print("✓ Test 5: Network Access")
    try:
        import requests
        response = requests.get("https://httpbin.org/get", timeout=5)
        print(f"  HTTPS: ✓ (status {response.status_code})")
    except Exception as e:
        print(f"  HTTPS: ✗ ({e})")
    print()
    
    # Test 6: Resource limits
    print("✓ Test 6: Resource Information")
    try:
        import psutil
        mem = psutil.virtual_memory()
        cpu_count = psutil.cpu_count()
        print(f"  CPU cores: {cpu_count}")
        print(f"  Memory: {mem.total / (1024**3):.2f} GB total")
        print(f"  Memory available: {mem.available / (1024**3):.2f} GB")
    except ImportError:
        print("  psutil not installed (optional)")
    print()
    
    print("="*60)
    print("Demo test complete!")
    print("="*60)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
