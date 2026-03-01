#!/usr/bin/env python3
"""
AI Weekly - Playwright Test Runner (Story 2.3)
Automates browser testing of AI tools with category-specific test strategies.

Usage:
    python test_runner.py --url <url> --category <category> --slug <slug>

Example:
    python test_runner.py --url https://example.com --category code --slug example-tool
"""

import argparse
import asyncio
import json
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from playwright.async_api import async_playwright, Page, TimeoutError as PlaywrightTimeoutError

from .screenshot_utils import ScreenshotManager
from .category_strategies import (
    CodeToolStrategy,
    ImageToolStrategy,
    DataToolStrategy,
    APIToolStrategy,
    DefaultStrategy,
)


class TestRunner:
    """Main test runner for AI tool automation"""

    def __init__(self, url: str, category: str, slug: str, headless: bool = True):
        self.url = url
        self.category = category
        self.slug = slug
        self.headless = headless
        self.start_time = time.time()
        
        # Test log structure
        self.log = {
            "tool_url": url,
            "category": category,
            "slug": slug,
            "steps": [],
            "observations": [],
            "errors": [],
            "screenshots": [],
            "duration_ms": 0,
            "exit_code": 0,
            "tested_at": datetime.utcnow().isoformat(),
        }
        
        # Screenshot manager
        self.screenshot_mgr = ScreenshotManager(slug)
        
        # Select category strategy
        self.strategy = self._get_strategy()

    def _get_strategy(self):
        """Get the appropriate test strategy for the category"""
        strategies = {
            "code": CodeToolStrategy(),
            "image": ImageToolStrategy(),
            "data": DataToolStrategy(),
            "api": APIToolStrategy(),
        }
        return strategies.get(self.category, DefaultStrategy())

    def _log_step(self, step: str, details: Optional[str] = None):
        """Log a test step"""
        timestamp = time.time() - self.start_time
        entry = {
            "timestamp_ms": int(timestamp * 1000),
            "step": step,
        }
        if details:
            entry["details"] = details
        self.log["steps"].append(entry)

    def _log_observation(self, observation: str):
        """Log an observation"""
        self.log["observations"].append(observation)

    def _log_error(self, error: str, error_type: str = "general"):
        """Log an error"""
        self.log["errors"].append({
            "type": error_type,
            "message": error,
            "timestamp_ms": int((time.time() - self.start_time) * 1000),
        })

    async def _take_screenshot(self, page: Page, step: str) -> str:
        """Take a screenshot and return the file path"""
        try:
            filepath = await self.screenshot_mgr.capture(page, step)
            self.log["screenshots"].append(filepath)
            self._log_step(f"screenshot_{step}", f"Saved to {filepath}")
            return filepath
        except Exception as e:
            self._log_error(f"Screenshot failed: {str(e)}", "screenshot")
            return ""

    async def _navigate_to_url(self, page: Page) -> bool:
        """Navigate to the tool URL with timeout"""
        try:
            self._log_step("navigate", f"Loading {self.url}")
            await page.goto(self.url, timeout=10000, wait_until="domcontentloaded")
            
            # Wait a bit for dynamic content
            await page.wait_for_timeout(2000)
            
            self._log_observation(f"Page loaded successfully: {page.url}")
            return True
        except PlaywrightTimeoutError:
            self._log_error(f"Page load timeout (>10s): {self.url}", "timeout")
            self.log["exit_code"] = 124
            return False
        except Exception as e:
            self._log_error(f"Navigation failed: {str(e)}", "navigation")
            self.log["exit_code"] = 1
            return False

    async def _detect_and_handle_signup(self, page: Page) -> bool:
        """Detect signup/login flow and attempt to complete it"""
        self._log_step("signup_detection", "Looking for signup/login buttons")
        
        # Common signup button patterns
        signup_selectors = [
            'button:has-text("Sign up")',
            'a:has-text("Sign up")',
            'button:has-text("Get started")',
            'a:has-text("Get started")',
            'button:has-text("Try for free")',
            'a:has-text("Try for free")',
            '[data-testid*="signup"]',
            '[class*="signup"]',
            'button:has-text("Sign Up")',
        ]
        
        for selector in signup_selectors:
            try:
                signup_button = page.locator(selector).first
                if await signup_button.is_visible(timeout=2000):
                    self._log_observation(f"Found signup button: {selector}")
                    await signup_button.click(timeout=5000)
                    self._log_step("signup_click", "Clicked signup button")
                    
                    # Wait for form to appear
                    await page.wait_for_timeout(2000)
                    
                    # Try to fill email field
                    await self._fill_signup_form(page)
                    return True
            except Exception:
                continue
        
        self._log_observation("No signup button detected or accessible without signup")
        return False

    async def _fill_signup_form(self, page: Page):
        """Fill signup form with dummy data"""
        self._log_step("signup_form", "Filling signup form")
        
        # Email field patterns
        email_selectors = [
            'input[type="email"]',
            'input[name*="email"]',
            'input[placeholder*="email" i]',
            'input[id*="email"]',
        ]
        
        for selector in email_selectors:
            try:
                email_field = page.locator(selector).first
                if await email_field.is_visible(timeout=2000):
                    await email_field.fill("test@aiweekly.test", timeout=5000)
                    self._log_observation("Filled email field with test@aiweekly.test")
                    break
            except Exception:
                continue
        
        # Password field (if present)
        password_selectors = [
            'input[type="password"]',
            'input[name*="password"]',
        ]
        
        for selector in password_selectors:
            try:
                password_field = page.locator(selector).first
                if await password_field.is_visible(timeout=2000):
                    await password_field.fill("TestPassword123!", timeout=5000)
                    self._log_observation("Filled password field")
                    break
            except Exception:
                continue
        
        # Try to submit form
        submit_selectors = [
            'button[type="submit"]',
            'button:has-text("Continue")',
            'button:has-text("Next")',
            'button:has-text("Create account")',
        ]
        
        for selector in submit_selectors:
            try:
                submit_button = page.locator(selector).first
                if await submit_button.is_visible(timeout=2000):
                    await submit_button.click(timeout=5000)
                    self._log_step("signup_submit", "Submitted signup form")
                    await page.wait_for_timeout(3000)
                    return
            except Exception:
                continue

    async def run(self) -> Dict:
        """Run the complete test suite"""
        try:
            async with async_playwright() as p:
                # Launch browser
                browser = await p.chromium.launch(headless=self.headless)
                context = await browser.new_context(
                    viewport={"width": 1280, "height": 720},
                    user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
                )
                page = await context.new_page()
                
                # Set default timeout
                page.set_default_timeout(10000)
                
                try:
                    # Step 1: Navigate to URL
                    if not await self._navigate_to_url(page):
                        return self._finalize()
                    
                    # Screenshot 1: Initial page
                    await self._take_screenshot(page, "initial")
                    
                    # Step 2: Detect and handle signup
                    signup_attempted = await self._detect_and_handle_signup(page)
                    
                    if signup_attempted:
                        # Screenshot 2: After signup
                        await self._take_screenshot(page, "after_signup")
                    
                    # Step 3: Execute category-specific test
                    self._log_step("category_test", f"Running {self.category} test strategy")
                    result = await self.strategy.execute(page, self)
                    
                    if result:
                        self._log_observation(f"Category test completed: {result}")
                    else:
                        self._log_error("Category test did not complete successfully", "test_execution")
                    
                    # Screenshot 3: After first action
                    await self._take_screenshot(page, "after_action")
                    
                    # Success
                    self.log["exit_code"] = 0
                    
                except PlaywrightTimeoutError as e:
                    self._log_error(f"Timeout during test execution: {str(e)}", "timeout")
                    self.log["exit_code"] = 124
                except Exception as e:
                    self._log_error(f"Test execution failed: {str(e)}", "execution")
                    self.log["exit_code"] = 1
                finally:
                    await browser.close()
                
        except Exception as e:
            self._log_error(f"Browser launch failed: {str(e)}", "browser")
            self.log["exit_code"] = 1
        
        return self._finalize()

    def _finalize(self) -> Dict:
        """Finalize the test log and return results"""
        self.log["duration_ms"] = int((time.time() - self.start_time) * 1000)
        return self.log


async def main():
    """CLI entry point"""
    parser = argparse.ArgumentParser(
        description="AI Weekly Playwright Test Runner (Story 2.3)"
    )
    parser.add_argument("--url", required=True, help="Tool URL to test")
    parser.add_argument("--category", required=True, 
                       choices=["code", "image", "data", "api", "other"],
                       help="Tool category")
    parser.add_argument("--slug", required=True, help="Tool slug for screenshot naming")
    parser.add_argument("--headless", action="store_true", default=True,
                       help="Run browser in headless mode (default: True)")
    
    args = parser.parse_args()
    
    # Run test
    runner = TestRunner(
        url=args.url,
        category=args.category,
        slug=args.slug,
        headless=args.headless
    )
    
    result = await runner.run()
    
    # Output JSON to stdout
    print(json.dumps(result, indent=2))
    
    # Exit with appropriate code
    sys.exit(result["exit_code"])


if __name__ == "__main__":
    asyncio.run(main())
