"""
AdminPanel Builder Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class ModelField(BaseModel):
    """Model field schema"""
    name: str = Field(..., description="Field name")
    type: str = Field(..., description="Field type: string, integer, boolean, etc.")
    required: bool = Field(False, description="Whether field is required")
    label: Optional[str] = Field(None, description="Field label")


class ModelDefinition(BaseModel):
    """Model definition schema"""
    name: str = Field(..., description="Model name")
    fields: List[ModelField] = Field(..., description="Model fields")
    display_name: Optional[str] = Field(None, description="Display name for UI")


class CreateAdminPanelRequest(BaseModel):
    """Create admin panel request schema"""
    name: str = Field(..., description="Panel name")
    models: List[ModelDefinition] = Field(..., description="List of data models")
    permissions: Optional[Dict[str, Any]] = Field(None, description="Optional permissions configuration")


class PanelInfo(BaseModel):
    """Panel information schema"""
    panel_id: str
    name: str
    model_count: int
    created_at: str


class PanelResponse(BaseModel):
    """Panel response schema"""
    success: bool
    message: Optional[str] = None
    panel_id: Optional[str] = None
    admin_url: Optional[str] = None
    panel: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

