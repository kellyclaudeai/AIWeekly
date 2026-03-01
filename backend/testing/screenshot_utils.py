"""
Screenshot capture utilities for AI Weekly testing framework
"""

import os
from datetime import datetime
from pathlib import Path
from typing import Optional

from playwright.async_api import Page


class ScreenshotManager:
    """Manages screenshot capture and storage"""

    def __init__(self, tool_slug: str, base_dir: str = "/tmp/screenshots"):
        self.tool_slug = tool_slug
        self.base_dir = Path(base_dir)
        self.timestamp = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
        
        # Create screenshots directory
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def _generate_filename(self, step: str) -> str:
        """Generate screenshot filename"""
        return f"{self.tool_slug}-{self.timestamp}-{step}.png"

    async def capture(self, page: Page, step: str) -> str:
        """
        Capture a screenshot and return the file path
        
        Args:
            page: Playwright page object
            step: Step identifier (e.g., 'initial', 'after_signup', 'after_action')
            
        Returns:
            Full path to the saved screenshot
        """
        filename = self._generate_filename(step)
        filepath = self.base_dir / filename
        
        # Take screenshot (full page)
        await page.screenshot(path=str(filepath), full_page=True)
        
        return str(filepath)

    async def capture_element(self, page: Page, selector: str, step: str) -> Optional[str]:
        """
        Capture a screenshot of a specific element
        
        Args:
            page: Playwright page object
            selector: CSS selector for the element
            step: Step identifier
            
        Returns:
            Full path to the saved screenshot, or None if element not found
        """
        try:
            element = page.locator(selector).first
            if await element.is_visible(timeout=2000):
                filename = self._generate_filename(f"{step}_element")
                filepath = self.base_dir / filename
                
                await element.screenshot(path=str(filepath))
                return str(filepath)
        except Exception:
            return None

    def cleanup_old_screenshots(self, days: int = 7):
        """
        Clean up screenshots older than specified days
        
        Args:
            days: Number of days to keep screenshots
        """
        cutoff_time = datetime.utcnow().timestamp() - (days * 86400)
        
        for filepath in self.base_dir.glob("*.png"):
            if filepath.stat().st_mtime < cutoff_time:
                filepath.unlink()
