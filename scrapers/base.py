"""
Base scraper module with common functionality for all scrapers.
"""
from abc import ABC, abstractmethod
from playwright.sync_api import sync_playwright, Browser, Page, ElementHandle
from typing import Any, List
import json
import os


class BaseScraper(ABC):
    """Base class for all scrapers with common Playwright functionality."""
    
    # Highlight styles for visual mode
    HIGHLIGHT_STYLE = "outline: 3px solid #FF5722 !important; background-color: rgba(255, 87, 34, 0.2) !important;"
    HIGHLIGHT_ACTIVE_STYLE = "outline: 3px solid #4CAF50 !important; background-color: rgba(76, 175, 80, 0.3) !important;"
    
    def __init__(self, headless: bool = True, output_dir: str = "output"):
        self.headless = headless
        self.output_dir = output_dir
        self.browser: Browser = None
        self.page: Page = None
        self.playwright = None
        
        # Ensure output directory exists
        os.makedirs(output_dir, exist_ok=True)
    
    def start_browser(self):
        """Initialize Playwright and start browser."""
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(
            headless=self.headless,
            slow_mo=50 if not self.headless else 0  # Reduced for better performance
        )
        self.page = self.browser.new_page()
        
        # Set a realistic user agent
        self.page.set_extra_http_headers({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        })
        
        # Set timeout
        self.page.set_default_timeout(30000)  # 30 seconds
    
    def stop_browser(self):
        """Close browser and cleanup Playwright."""
        try:
            if self.page:
                self.page.close()
            if self.browser:
                self.browser.close()
            if self.playwright:
                self.playwright.stop()
        except Exception:
            pass  # Ignore cleanup errors
    
    def navigate(self, url: str, wait_for: str = "domcontentloaded"):
        """Navigate to a URL and wait for page to load."""
        self.page.goto(url, wait_until=wait_for, timeout=30000)
        # Small wait only in visual mode
        if not self.headless:
            self.page.wait_for_timeout(300)
    
    def highlight_element(self, element: ElementHandle, active: bool = False):
        """Highlight an element visually (only in visual mode)."""
        if not self.headless and element:
            try:
                style = self.HIGHLIGHT_ACTIVE_STYLE if active else self.HIGHLIGHT_STYLE
                self.page.evaluate(
                    f"(el) => {{ el.setAttribute('style', (el.getAttribute('style') || '') + '{style}'); }}",
                    element
                )
            except Exception:
                pass  # Ignore highlight errors
    
    def highlight_elements(self, elements: List[ElementHandle]):
        """Highlight multiple elements at once using batch operation."""
        if not self.headless and elements:
            try:
                # Batch highlight all elements at once
                self.page.evaluate(
                    f"""(elements) => {{
                        elements.forEach(el => {{
                            el.setAttribute('style', (el.getAttribute('style') || '') + '{self.HIGHLIGHT_STYLE}');
                        }});
                    }}""",
                    elements
                )
            except Exception:
                pass
    
    def clear_highlights(self):
        """Clear all highlights from the page."""
        if not self.headless:
            try:
                self.page.evaluate("""
                    () => {
                        document.querySelectorAll('*').forEach(el => {
                            const style = el.getAttribute('style');
                            if (style) {
                                el.setAttribute('style', style
                                    .replace(/outline:[^;]+!important;?/gi, '')
                                    .replace(/background-color:[^;]+!important;?/gi, '')
                                );
                            }
                        });
                    }
                """)
            except Exception:
                pass
    
    def scroll_to_element(self, element: ElementHandle):
        """Scroll an element into view."""
        if element and not self.headless:
            try:
                element.scroll_into_view_if_needed()
            except Exception:
                pass
    
    def save_data(self, data: Any, filename: str):
        """Save extracted data to JSON file."""
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return filepath
    
    @abstractmethod
    def scrape(self) -> dict:
        """Execute the scraping logic. Must be implemented by subclasses."""
        pass
    
    def run(self) -> dict:
        """Main entry point to run the scraper."""
        try:
            self.start_browser()
            return self.scrape()
        finally:
            self.stop_browser()
