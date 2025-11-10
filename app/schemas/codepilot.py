"""
CodePilot Assistant Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class CodeGenerationRequest(BaseModel):
    """Code generation request schema"""
    prompt: str = Field(..., description="Description of what code to generate")
    language: str = Field("python", description="Programming language")
    context: Optional[str] = Field(None, description="Additional context or existing code")
    model: str = Field("gpt-3.5-turbo", description="OpenAI model to use")
    temperature: float = Field(0.7, ge=0.0, le=2.0, description="Model temperature")


class CodeGenerationResponse(BaseModel):
    """Code generation response schema"""
    success: bool
    code: Optional[str] = None
    language: Optional[str] = None
    prompt: Optional[str] = None
    project_id: Optional[str] = None
    model: Optional[str] = None
    timestamp: Optional[str] = None
    error: Optional[str] = None


class CodeTestRequest(BaseModel):
    """Code test request schema"""
    code: str = Field(..., description="Code to test")
    language: str = Field("python", description="Programming language")
    test_cases: Optional[List[Dict[str, Any]]] = Field(None, description="Optional test cases")


class CodeTestResponse(BaseModel):
    """Code test response schema"""
    success: bool
    language: str
    tests_passed: int = 0
    tests_failed: int = 0
    errors: List[str] = []
    output: Optional[str] = None
    return_code: Optional[int] = None


class CodeDeployRequest(BaseModel):
    """Code deployment request schema"""
    code: str = Field(..., description="Code to deploy")
    language: str = Field(..., description="Programming language")
    project_name: str = Field(..., description="Project name")
    deployment_type: str = Field("local", description="Deployment type: local, docker, cloud")


class CodeDeployResponse(BaseModel):
    """Code deployment response schema"""
    success: bool
    project_id: Optional[str] = None
    deployment: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class ProjectInfo(BaseModel):
    """Project information schema"""
    project_id: str
    project_name: str
    language: str
    deployment_type: str
    status: str
    created_at: str

