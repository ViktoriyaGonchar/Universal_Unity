"""
BackendAsService Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class FieldDefinition(BaseModel):
    """Field definition schema"""
    type: str = Field(..., description="Field type: integer, string, text, json, boolean, datetime")
    nullable: bool = Field(True, description="Whether field can be null")
    max_length: Optional[int] = Field(None, description="Max length for string fields")
    default: Optional[Any] = Field(None, description="Default value")


class TableDefinition(BaseModel):
    """Table definition schema"""
    fields: Dict[str, FieldDefinition] = Field(..., description="Field definitions")


class CreateServiceRequest(BaseModel):
    """Create backend service request schema"""
    service_id: str = Field(..., description="Unique identifier for the service")
    service_name: str = Field(..., description="Service name")
    schema: Dict[str, TableDefinition] = Field(..., description="Database schema definition")
    auth_enabled: bool = Field(True, description="Whether to enable authentication")
    database_url: Optional[str] = Field(None, description="Custom database URL")


class ServiceInfo(BaseModel):
    """Service information schema"""
    service_id: str
    service_name: str
    auth_enabled: bool
    api_url: str
    created_at: str


class CRUDEndpoints(BaseModel):
    """CRUD endpoints schema"""
    create: str
    read: str
    list: str
    update: str
    delete: str

