"""
DataDashboard Maker Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class WidgetConfig(BaseModel):
    """Widget configuration schema"""
    id: str = Field(..., description="Widget ID")
    type: str = Field(..., description="Widget type: line_chart, bar_chart, pie_chart, etc.")
    title: str = Field(..., description="Widget title")
    data: Optional[List[Any]] = Field(None, description="Widget data")
    config: Optional[Dict[str, Any]] = Field(None, description="Widget configuration")


class CreateDashboardRequest(BaseModel):
    """Create dashboard request schema"""
    name: str = Field(..., description="Dashboard name")
    widgets: List[WidgetConfig] = Field(..., description="List of widget configurations")
    data_source: Optional[str] = Field(None, description="Optional data source URL")
    layout: Optional[Dict[str, Any]] = Field(None, description="Optional layout configuration")


class DashboardInfo(BaseModel):
    """Dashboard information schema"""
    dashboard_id: str
    name: str
    widget_count: int
    created_at: str


class DashboardResponse(BaseModel):
    """Dashboard response schema"""
    success: bool
    message: Optional[str] = None
    dashboard_id: Optional[str] = None
    url: Optional[str] = None
    dashboard: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

