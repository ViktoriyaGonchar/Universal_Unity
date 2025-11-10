"""
Analytics Pro Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class RegisterSiteRequest(BaseModel):
    """Register site request schema"""
    site_name: str = Field(..., description="Site name")
    site_url: str = Field(..., description="Site URL")
    description: Optional[str] = Field(None, description="Site description")


class TrackEventRequest(BaseModel):
    """Track event request schema"""
    site_id: str = Field(..., description="Site ID")
    event_type: str = Field(..., description="Event type: pageview, click, scroll, conversion")
    event_data: Dict[str, Any] = Field(..., description="Event data")


class GetHeatmapRequest(BaseModel):
    """Get heatmap request schema"""
    site_id: str = Field(..., description="Site ID")
    page_url: str = Field(..., description="Page URL")
    date_from: Optional[str] = Field(None, description="Start date (ISO format)")
    date_to: Optional[str] = Field(None, description="End date (ISO format)")


class CreateABTestRequest(BaseModel):
    """Create A/B test request schema"""
    site_id: str = Field(..., description="Site ID")
    test_name: str = Field(..., description="Test name")
    variants: List[Dict[str, Any]] = Field(..., description="Test variants")
    traffic_split: Optional[Dict[str, float]] = Field(None, description="Traffic split percentages")


class SiteInfo(BaseModel):
    """Site information schema"""
    site_id: str
    site_name: str
    site_url: str
    stats: Dict[str, Any]
    created_at: str


class ABTestInfo(BaseModel):
    """A/B test information schema"""
    test_id: str
    site_id: str
    test_name: str
    status: str
    created_at: str

