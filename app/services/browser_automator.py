"""
BrowserAutomator service - Automated web testing with screenshots and PDF reports
"""
import asyncio
import os
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any
from playwright.async_api import async_playwright, Browser, Page, TimeoutError as PlaywrightTimeoutError
from app.core.config import settings


class BrowserAutomatorService:
    """Service for browser automation and testing"""
    
    def __init__(self):
        self.reports_dir = Path(settings.UPLOAD_DIR) / "browser_automator"
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        self.screenshots_dir = self.reports_dir / "screenshots"
        self.screenshots_dir.mkdir(parents=True, exist_ok=True)
        self.pdfs_dir = self.reports_dir / "pdfs"
        self.pdfs_dir.mkdir(parents=True, exist_ok=True)
    
    async def run_test(
        self,
        url: str,
        actions: Optional[List[Dict[str, Any]]] = None,
        screenshot: bool = True,
        pdf_report: bool = False,
        viewport_width: int = 1920,
        viewport_height: int = 1080,
        timeout: int = 30000
    ) -> Dict[str, Any]:
        """
        Run browser automation test
        
        Args:
            url: URL to test
            actions: List of actions to perform (click, type, wait, etc.)
            screenshot: Whether to take a screenshot
            pdf_report: Whether to generate PDF report
            viewport_width: Browser viewport width
            viewport_height: Browser viewport height
            timeout: Page load timeout in milliseconds
        
        Returns:
            Dictionary with test results
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        test_id = f"test_{timestamp}"
        
        result = {
            "test_id": test_id,
            "url": url,
            "timestamp": timestamp,
            "screenshot_path": None,
            "pdf_path": None,
            "actions_performed": [],
            "errors": [],
            "page_title": None,
            "page_url": None,
            "status": "success"
        }
        
        try:
            async with async_playwright() as p:
                # Launch browser
                browser = await p.chromium.launch(headless=True)
                context = await browser.new_context(
                    viewport={"width": viewport_width, "height": viewport_height}
                )
                page = await context.new_page()
                
                # Navigate to URL
                try:
                    await page.goto(url, wait_until="networkidle", timeout=timeout)
                    result["page_title"] = await page.title()
                    result["page_url"] = page.url
                except PlaywrightTimeoutError:
                    result["errors"].append(f"Timeout while loading {url}")
                    result["status"] = "timeout"
                except Exception as e:
                    result["errors"].append(f"Error loading page: {str(e)}")
                    result["status"] = "error"
                
                # Perform actions if provided
                if actions and result["status"] == "success":
                    for i, action in enumerate(actions):
                        try:
                            action_result = await self._perform_action(page, action, i)
                            result["actions_performed"].append(action_result)
                        except Exception as e:
                            error_msg = f"Error performing action {i}: {str(e)}"
                            result["errors"].append(error_msg)
                            result["actions_performed"].append({
                                "action_index": i,
                                "action": action,
                                "status": "error",
                                "error": str(e)
                            })
                
                # Take screenshot if requested
                if screenshot and result["status"] in ["success", "timeout"]:
                    screenshot_path = await self._take_screenshot(page, test_id)
                    result["screenshot_path"] = str(screenshot_path)
                
                # Generate PDF if requested
                if pdf_report and result["status"] in ["success", "timeout"]:
                    pdf_path = await self._generate_pdf(page, test_id)
                    result["pdf_path"] = str(pdf_path)
                
                await browser.close()
        
        except Exception as e:
            result["status"] = "error"
            result["errors"].append(f"Browser automation error: {str(e)}")
        
        return result
    
    async def _perform_action(self, page: Page, action: Dict[str, Any], index: int) -> Dict[str, Any]:
        """Perform a single action on the page"""
        action_type = action.get("type", "").lower()
        action_result = {
            "action_index": index,
            "action_type": action_type,
            "status": "success"
        }
        
        try:
            if action_type == "click":
                selector = action.get("selector")
                if selector:
                    await page.click(selector, timeout=5000)
                    action_result["selector"] = selector
                else:
                    raise ValueError("Selector required for click action")
            
            elif action_type == "type":
                selector = action.get("selector")
                text = action.get("text", "")
                if selector:
                    await page.fill(selector, text)
                    action_result["selector"] = selector
                    action_result["text"] = text
                else:
                    raise ValueError("Selector required for type action")
            
            elif action_type == "wait":
                wait_time = action.get("time", 1000)
                await page.wait_for_timeout(wait_time)
                action_result["wait_time"] = wait_time
            
            elif action_type == "wait_for_selector":
                selector = action.get("selector")
                if selector:
                    await page.wait_for_selector(selector, timeout=10000)
                    action_result["selector"] = selector
                else:
                    raise ValueError("Selector required for wait_for_selector action")
            
            elif action_type == "navigate":
                url = action.get("url")
                if url:
                    await page.goto(url, wait_until="networkidle")
                    action_result["url"] = url
                else:
                    raise ValueError("URL required for navigate action")
            
            elif action_type == "screenshot":
                screenshot_path = await self._take_screenshot(
                    page, 
                    f"action_{index}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                )
                action_result["screenshot_path"] = str(screenshot_path)
            
            else:
                raise ValueError(f"Unknown action type: {action_type}")
        
        except Exception as e:
            action_result["status"] = "error"
            action_result["error"] = str(e)
        
        return action_result
    
    async def _take_screenshot(self, page: Page, test_id: str) -> Path:
        """Take a screenshot of the current page"""
        filename = f"{test_id}.png"
        filepath = self.screenshots_dir / filename
        await page.screenshot(path=str(filepath), full_page=True)
        return filepath
    
    async def _generate_pdf(self, page: Page, test_id: str) -> Path:
        """Generate PDF report of the current page"""
        filename = f"{test_id}.pdf"
        filepath = self.pdfs_dir / filename
        await page.pdf(
            path=str(filepath),
            format="A4",
            print_background=True
        )
        return filepath
    
    def get_screenshot_url(self, screenshot_path: str) -> str:
        """Get URL for accessing screenshot"""
        if screenshot_path:
            relative_path = screenshot_path.replace(str(settings.UPLOAD_DIR), "").replace("\\", "/")
            if not relative_path.startswith("/"):
                relative_path = "/" + relative_path
            return f"/uploads{relative_path}"
        return None
    
    def get_pdf_url(self, pdf_path: str) -> str:
        """Get URL for accessing PDF"""
        if pdf_path:
            relative_path = pdf_path.replace(str(settings.UPLOAD_DIR), "").replace("\\", "/")
            if not relative_path.startswith("/"):
                relative_path = "/" + relative_path
            return f"/uploads{relative_path}"
        return None

