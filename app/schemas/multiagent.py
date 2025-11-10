"""
MultiAgent Studio Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class CreateAgentRequest(BaseModel):
    """Create agent request schema"""
    agent_id: str = Field(..., description="Unique identifier for the agent")
    name: str = Field(..., description="Agent name")
    role: str = Field(..., description="Agent role (researcher, coder, tester, etc.)")
    system_prompt: str = Field(..., description="System prompt defining agent behavior")
    model: str = Field("gpt-3.5-turbo", description="OpenAI model to use")
    temperature: float = Field(0.7, ge=0.0, le=2.0, description="Model temperature")
    capabilities: Optional[List[str]] = Field(None, description="List of agent capabilities")


class AgentTaskRequest(BaseModel):
    """Agent task request schema"""
    task: str = Field(..., description="Task description")
    agent_ids: List[str] = Field(..., description="List of agent IDs to use")
    collaboration_mode: str = Field("sequential", description="Collaboration mode: sequential, parallel, collaborative")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context")


class AgentInfo(BaseModel):
    """Agent information schema"""
    agent_id: str
    name: str
    role: str
    capabilities: List[str]
    created_at: str


class AgentResponse(BaseModel):
    """Agent response schema"""
    agent_id: str
    agent_name: str
    role: str
    response: Optional[str] = None
    error: Optional[str] = None
    timestamp: str


class TaskExecutionResponse(BaseModel):
    """Task execution response schema"""
    success: bool
    session_id: Optional[str] = None
    task: Optional[str] = None
    collaboration_mode: Optional[str] = None
    results: Optional[Dict[str, AgentResponse]] = None
    summary: Optional[str] = None
    error: Optional[str] = None


class UpdateAgentRequest(BaseModel):
    """Update agent request schema"""
    name: Optional[str] = None
    role: Optional[str] = None
    system_prompt: Optional[str] = None
    model: Optional[str] = None
    temperature: Optional[float] = Field(None, ge=0.0, le=2.0)
    capabilities: Optional[List[str]] = None


class SessionInfo(BaseModel):
    """Session information schema"""
    session_id: str
    task: str
    agent_ids: List[str]
    collaboration_mode: str
    created_at: str

