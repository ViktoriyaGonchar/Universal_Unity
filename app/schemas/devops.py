"""
DevOps & Infrastructure Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class CreateClusterRequest(BaseModel):
    """Create Kubernetes cluster request schema"""
    cluster_name: str = Field(..., description="Cluster name")
    config: Dict[str, Any] = Field(..., description="Cluster configuration")
    namespace: str = Field("default", description="Default namespace")


class CreateDeploymentRequest(BaseModel):
    """Create Kubernetes deployment request schema"""
    cluster_id: str = Field(..., description="Cluster ID")
    deployment_name: str = Field(..., description="Deployment name")
    image: str = Field(..., description="Container image")
    replicas: int = Field(1, description="Number of replicas")
    ports: Optional[List[Dict[str, Any]]] = Field(None, description="Container ports")


class CreateServiceRequest(BaseModel):
    """Create Kubernetes service request schema"""
    cluster_id: str = Field(..., description="Cluster ID")
    service_name: str = Field(..., description="Service name")
    selector: Dict[str, str] = Field(..., description="Service selector")
    ports: List[Dict[str, Any]] = Field(..., description="Service ports")
    service_type: str = Field("ClusterIP", description="Service type: ClusterIP, NodePort, LoadBalancer")


class ClusterInfo(BaseModel):
    """Cluster information schema"""
    cluster_id: str
    cluster_name: str
    namespace: str
    status: str
    created_at: str


class ClusterResponse(BaseModel):
    """Cluster response schema"""
    success: bool
    message: Optional[str] = None
    cluster_id: Optional[str] = None
    cluster: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class CreatePipelineRequest(BaseModel):
    """Create CI/CD pipeline request schema"""
    pipeline_name: str = Field(..., description="Pipeline name")
    framework: str = Field(..., description="CI/CD framework: github_actions, gitlab_ci, jenkins")
    config: Optional[Dict[str, Any]] = Field(None, description="Optional custom configuration")


class PipelineInfo(BaseModel):
    """Pipeline information schema"""
    pipeline_id: str
    pipeline_name: str
    framework: str
    status: str
    created_at: str


class PipelineResponse(BaseModel):
    """Pipeline response schema"""
    success: bool
    message: Optional[str] = None
    pipeline_id: Optional[str] = None
    framework: Optional[str] = None
    file: Optional[str] = None
    error: Optional[str] = None

