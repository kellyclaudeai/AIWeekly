"""
Category-specific test strategies for AI Weekly tool testing
Each strategy implements tool-specific interaction patterns.
"""

from abc import ABC, abstractmethod
from typing import Optional, TYPE_CHECKING

from playwright.async_api import Page, TimeoutError as PlaywrightTimeoutError

if TYPE_CHECKING:
    from .test_runner import TestRunner


class BaseStrategy(ABC):
    """Base class for category-specific test strategies"""

    @abstractmethod
    async def execute(self, page: Page, runner: "TestRunner") -> Optional[str]:
        """
        Execute the category-specific test
        
        Args:
            page: Playwright page object
            runner: TestRunner instance (for logging)
            
        Returns:
            Success message or None if test failed
        """
        pass


class CodeToolStrategy(BaseStrategy):
    """Test strategy for code generation/editing tools"""

    async def execute(self, page: Page, runner: "TestRunner") -> Optional[str]:
        """Test code tools by finding code editor and typing 'hello world'"""
        
        # Common code editor selectors
        editor_selectors = [
            'textarea[class*="editor"]',
            'div[class*="monaco"]',  # Monaco editor (VS Code)
            'div[class*="CodeMirror"]',  # CodeMirror
            'div[contenteditable="true"][class*="code"]',
            'textarea[placeholder*="code" i]',
            'textarea[placeholder*="enter" i]',
            'div[role="textbox"]',
        ]
        
        for selector in editor_selectors:
            try:
                editor = page.locator(selector).first
                if await editor.is_visible(timeout=3000):
                    runner._log_observation(f"Found code editor: {selector}")
                    
                    # Type test code
                    await editor.click(timeout=5000)
                    await editor.fill("print('hello world')", timeout=5000)
                    runner._log_observation("Typed 'hello world' code into editor")
                    
                    # Look for run/execute button
                    run_buttons = [
                        'button:has-text("Run")',
                        'button:has-text("Execute")',
                        'button:has-text("Submit")',
                        'button[title*="run" i]',
                        'button[aria-label*="run" i]',
                    ]
                    
                    for run_selector in run_buttons:
                        try:
                            run_button = page.locator(run_selector).first
                            if await run_button.is_visible(timeout=2000):
                                await run_button.click(timeout=5000)
                                runner._log_observation("Clicked run button")
                                await page.wait_for_timeout(3000)
                                
                                # Check for output
                                output_text = await page.content()
                                if "hello world" in output_text.lower():
                                    return "Code executed successfully (detected output)"
                                else:
                                    return "Code editor tested (run button clicked)"
                        except Exception:
                            continue
                    
                    return "Code editor tested (typed code)"
            except Exception:
                continue
        
        runner._log_error("No code editor found", "strategy")
        return None


class ImageToolStrategy(BaseStrategy):
    """Test strategy for image generation/editing tools"""

    async def execute(self, page: Page, runner: "TestRunner") -> Optional[str]:
        """Test image tools by finding upload or generation prompt"""
        
        # Look for image generation prompt
        prompt_selectors = [
            'textarea[placeholder*="prompt" i]',
            'textarea[placeholder*="describe" i]',
            'input[placeholder*="prompt" i]',
            'textarea[placeholder*="generate" i]',
            'div[contenteditable="true"][placeholder*="prompt" i]',
        ]
        
        for selector in prompt_selectors:
            try:
                prompt_field = page.locator(selector).first
                if await prompt_field.is_visible(timeout=3000):
                    runner._log_observation(f"Found image prompt field: {selector}")
                    
                    # Type test prompt
                    await prompt_field.click(timeout=5000)
                    await prompt_field.fill("a cute cat sitting on a laptop", timeout=5000)
                    runner._log_observation("Entered test image prompt")
                    
                    # Look for generate button
                    generate_buttons = [
                        'button:has-text("Generate")',
                        'button:has-text("Create")',
                        'button:has-text("Submit")',
                        'button[type="submit"]',
                    ]
                    
                    for gen_selector in generate_buttons:
                        try:
                            gen_button = page.locator(gen_selector).first
                            if await gen_button.is_visible(timeout=2000):
                                await gen_button.click(timeout=5000)
                                runner._log_observation("Clicked generate button")
                                await page.wait_for_timeout(5000)
                                
                                # Check for image element
                                images = page.locator("img")
                                count = await images.count()
                                if count > 0:
                                    return f"Image generation tested (found {count} images)"
                                else:
                                    return "Image generation initiated"
                        except Exception:
                            continue
                    
                    return "Image prompt tested"
            except Exception:
                continue
        
        # Look for upload button
        upload_selectors = [
            'input[type="file"]',
            'button:has-text("Upload")',
            'label:has-text("Upload")',
        ]
        
        for selector in upload_selectors:
            try:
                upload_elem = page.locator(selector).first
                if await upload_elem.is_visible(timeout=3000):
                    runner._log_observation(f"Found upload button: {selector}")
                    return "Upload functionality detected (file input available)"
            except Exception:
                continue
        
        runner._log_error("No image generation or upload interface found", "strategy")
        return None


class DataToolStrategy(BaseStrategy):
    """Test strategy for data analysis/processing tools"""

    async def execute(self, page: Page, runner: "TestRunner") -> Optional[str]:
        """Test data tools by finding upload or data input"""
        
        # Look for file upload
        upload_selectors = [
            'input[type="file"]',
            'input[accept*="csv"]',
            'input[accept*="excel"]',
            'button:has-text("Upload")',
            'label:has-text("Upload")',
        ]
        
        for selector in upload_selectors:
            try:
                upload_elem = page.locator(selector).first
                if await upload_elem.is_visible(timeout=3000):
                    runner._log_observation(f"Found file upload: {selector}")
                    return "Data upload interface detected"
            except Exception:
                continue
        
        # Look for data input field
        data_selectors = [
            'textarea[placeholder*="data" i]',
            'textarea[placeholder*="paste" i]',
            'textarea[placeholder*="csv" i]',
            'div[contenteditable="true"]',
        ]
        
        for selector in data_selectors:
            try:
                data_field = page.locator(selector).first
                if await data_field.is_visible(timeout=3000):
                    runner._log_observation(f"Found data input field: {selector}")
                    
                    # Type test CSV data
                    test_data = "name,value\ntest1,100\ntest2,200"
                    await data_field.click(timeout=5000)
                    await data_field.fill(test_data, timeout=5000)
                    runner._log_observation("Entered test CSV data")
                    
                    # Look for analyze button
                    analyze_buttons = [
                        'button:has-text("Analyze")',
                        'button:has-text("Process")',
                        'button:has-text("Run")',
                        'button:has-text("Submit")',
                    ]
                    
                    for analyze_selector in analyze_buttons:
                        try:
                            analyze_button = page.locator(analyze_selector).first
                            if await analyze_button.is_visible(timeout=2000):
                                await analyze_button.click(timeout=5000)
                                runner._log_observation("Clicked analyze button")
                                await page.wait_for_timeout(3000)
                                return "Data analysis tested (submitted data)"
                        except Exception:
                            continue
                    
                    return "Data input tested"
            except Exception:
                continue
        
        runner._log_error("No data upload or input interface found", "strategy")
        return None


class APIToolStrategy(BaseStrategy):
    """Test strategy for API/developer tools"""

    async def execute(self, page: Page, runner: "TestRunner") -> Optional[str]:
        """Test API tools by finding API key or endpoint input"""
        
        # Look for API key input
        api_key_selectors = [
            'input[placeholder*="api key" i]',
            'input[placeholder*="token" i]',
            'input[name*="api"]',
            'input[id*="apikey"]',
        ]
        
        for selector in api_key_selectors:
            try:
                api_field = page.locator(selector).first
                if await api_field.is_visible(timeout=3000):
                    runner._log_observation(f"Found API key field: {selector}")
                    return "API key configuration interface detected"
            except Exception:
                continue
        
        # Look for code examples or API documentation
        code_blocks = page.locator("pre code, .code, .snippet")
        try:
            count = await code_blocks.count()
            if count > 0:
                runner._log_observation(f"Found {count} code examples")
                return f"API documentation with {count} code examples detected"
        except Exception:
            pass
        
        # Look for endpoint URL input
        endpoint_selectors = [
            'input[placeholder*="endpoint" i]',
            'input[placeholder*="url" i]',
            'input[type="url"]',
        ]
        
        for selector in endpoint_selectors:
            try:
                endpoint_field = page.locator(selector).first
                if await endpoint_field.is_visible(timeout=3000):
                    runner._log_observation(f"Found endpoint field: {selector}")
                    return "API endpoint configuration detected"
            except Exception:
                continue
        
        runner._log_error("No API interface elements found", "strategy")
        return None


class DefaultStrategy(BaseStrategy):
    """Default test strategy for unknown categories"""

    async def execute(self, page: Page, runner: "TestRunner") -> Optional[str]:
        """Basic interaction test - look for common interactive elements"""
        
        # Check for buttons
        buttons = page.locator("button")
        try:
            button_count = await buttons.count()
            runner._log_observation(f"Found {button_count} buttons on page")
        except Exception:
            pass
        
        # Check for input fields
        inputs = page.locator("input, textarea")
        try:
            input_count = await inputs.count()
            runner._log_observation(f"Found {input_count} input fields")
        except Exception:
            pass
        
        # Try to click the first visible button
        for i in range(min(5, button_count if 'button_count' in locals() else 0)):
            try:
                button = buttons.nth(i)
                if await button.is_visible(timeout=1000):
                    button_text = await button.text_content()
                    await button.click(timeout=5000)
                    runner._log_observation(f"Clicked button: {button_text}")
                    await page.wait_for_timeout(2000)
                    return f"Basic interaction tested (clicked button: {button_text})"
            except Exception:
                continue
        
        runner._log_observation("Page loaded but no interactive elements tested")
        return "Page accessible (basic inspection completed)"
