"""
Mobile Development Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class CreateAppRequest(BaseModel):
    """Create cross-platform app request schema"""
    app_name: str = Field(..., description="Application name")
    platform: List[str] = Field(..., description="Target platforms: ios, android, web")
    features: Optional[Dict[str, Any]] = Field(None, description="Optional features configuration")


class AppInfo(BaseModel):
    """App information schema"""
    app_id: str
    app_name: str
    platform: List[str]
    created_at: str


class AppResponse(BaseModel):
    """App response schema"""
    success: bool
    message: Optional[str] = None
    app_id: Optional[str] = None
    platforms: Optional[List[str]] = None
    app_directory: Optional[str] = None
    error: Optional[str] = None


class CreateRNComponentRequest(BaseModel):
    """Create React Native component request schema"""
    component_type: str = Field(..., description="Component type: Button, TextInput, Card, etc.")
    props: Dict[str, Any] = Field(..., description="Component properties")
    style: Optional[Dict[str, Any]] = Field(None, description="Optional custom styles")


class RNComponentInfo(BaseModel):
    """React Native component information schema"""
    type: str
    name: str
    description: str


class RNComponentResponse(BaseModel):
    """React Native component response schema"""
    success: bool
    component_id: Optional[str] = None
    component_type: Optional[str] = None
    code: Optional[str] = None
    props: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

