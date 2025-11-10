"""
Microservices Orchestrator Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class RegisterServiceRequest(BaseModel):
    """Register service request schema"""
    service_name: str = Field(..., description="Service name")
    service_type: str = Field(..., description="Service type: api, worker, database, cache")
    endpoints: List[str] = Field(..., description="Service endpoints")
    dependencies: Optional[List[str]] = Field(None, description="Service dependencies")
    auto_scale: bool = Field(True, description="Enable auto-scaling")
    min_replicas: int = Field(1, description="Minimum replicas")
    max_replicas: int = Field(10, description="Maximum replicas")


class DeployServiceRequest(BaseModel):
    """Deploy service request schema"""
    service_id: str = Field(..., description="Service ID")
    image: str = Field(..., description="Container image")
    environment: Optional[Dict[str, str]] = Field(None, description="Environment variables")
    resources: Optional[Dict[str, Any]] = Field(None, description="Resource limits")


class ScaleServiceRequest(BaseModel):
    """Scale service request schema"""
    service_id: str = Field(..., description="Service ID")
    replicas: int = Field(..., description="Number of replicas")


class ServiceInfo(BaseModel):
    """Service information schema"""
    service_id: str
    service_name: str
    service_type: str
    status: str
    health: str
    replicas: int
    created_at: str

