"""Browser Automation Tool
=======================
Controls a web browser using Playwright.
Can navigate to URLs, take screenshots, and extract page content.
"""

import os
from app.tools.base_tool import BaseTool
from playwright.sync_api import sync_playwright


class BrowserTool(BaseTool):
    """A tool to automate web browser actions."""

    @property
    def name(self) -> str:
        return "browser"

    @property
    def description(self) -> str:
        return (
            "Control a web browser to navigate websites, take screenshots, or extract content. "
            "Use this when the user asks about a website, wants to see a page, "
            "or needs information that requires browsing. "
            "Examples: 'Go to google.com', 'Take screenshot of github.com', "
            "'What does the news say today?'"
        )

    def execute(self, url: str, action: str = "get_content") -> str:
        """Execute a browser action."""
        try:
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url

            print(f"[Browser] Navigating to: {url}")

            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.goto(url, wait_until="networkidle", timeout=30000)

                if action == "screenshot":
                    screenshot_path = "data/screenshot.png"
                    page.screenshot(path=screenshot_path, full_page=True)
                    browser.close()
                    return f"Screenshot saved to: {screenshot_path}"

                elif action == "get_title":
                    title = page.title()
                    browser.close()
                    return f"Page title: {title}"

                else:
                    title = page.title()
                    content = page.evaluate("""() => {
                        const body = document.body;
                        return body.innerText.substring(0, 3000);
                    }""")
                    browser.close()
                    return f"Title: {title}\n\nContent:\n{content}..."

        except Exception as e:
            return f"Error browsing '{url}': {str(e)}"


browser_tool = BrowserTool()