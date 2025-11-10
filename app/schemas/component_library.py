"""
ComponentLibrary Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class CreateComponentRequest(BaseModel):
    """Create component request schema"""
    component_type: str = Field(..., description="Component type: Button, Input, Card, Modal, Table, etc.")
    props: Dict[str, Any] = Field(..., description="Component properties")
    theme: str = Field("default", description="Theme name: default, dark, light")
    custom_code: Optional[str] = Field(None, description="Optional custom code override")


class ComponentInfo(BaseModel):
    """Component information schema"""
    type: str
    name: str
    description: str
    props: List[str]


class ComponentResponse(BaseModel):
    """Component response schema"""
    success: bool
    component_id: Optional[str] = None
    component_type: Optional[str] = None
    code: Optional[str] = None
    props: Optional[Dict[str, Any]] = None
    theme: Optional[str] = None
    error: Optional[str] = None

