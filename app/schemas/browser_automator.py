"""
BrowserAutomator Pydantic schemas
"""
from pydantic import BaseModel, HttpUrl, Field
from typing import Optional, List, Dict, Any


class BrowserAction(BaseModel):
    """Browser action schema"""
    type: str = Field(..., description="Action type: click, type, wait, wait_for_selector, navigate, screenshot")
    selector: Optional[str] = Field(None, description="CSS selector for the element")
    text: Optional[str] = Field(None, description="Text to type")
    url: Optional[str] = Field(None, description="URL for navigate action")
    time: Optional[int] = Field(None, description="Wait time in milliseconds")


class BrowserTestRequest(BaseModel):
    """Browser test request schema"""
    url: HttpUrl = Field(..., description="URL to test")
    actions: Optional[List[BrowserAction]] = Field(None, description="List of actions to perform")
    screenshot: bool = Field(True, description="Whether to take a screenshot")
    pdf_report: bool = Field(False, description="Whether to generate PDF report")
    viewport_width: int = Field(1920, ge=320, le=3840, description="Browser viewport width")
    viewport_height: int = Field(1080, ge=240, le=2160, description="Browser viewport height")
    timeout: int = Field(30000, ge=1000, le=300000, description="Page load timeout in milliseconds")


class ActionResult(BaseModel):
    """Action result schema"""
    action_index: int
    action_type: str
    status: str
    selector: Optional[str] = None
    text: Optional[str] = None
    wait_time: Optional[int] = None
    url: Optional[str] = None
    screenshot_path: Optional[str] = None
    error: Optional[str] = None


class BrowserTestResponse(BaseModel):
    """Browser test response schema"""
    test_id: str
    url: str
    timestamp: str
    screenshot_path: Optional[str] = None
    screenshot_url: Optional[str] = None
    pdf_path: Optional[str] = None
    pdf_url: Optional[str] = None
    actions_performed: List[ActionResult]
    errors: List[str]
    page_title: Optional[str] = None
    page_url: Optional[str] = None
    status: str

