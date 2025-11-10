"""
ChatFlow Builder Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class CreateFlowRequest(BaseModel):
    """Create flow request schema"""
    flow_id: str = Field(..., description="Unique identifier for the flow")
    name: str = Field(..., description="Flow name")
    system_prompt: Optional[str] = Field(None, description="System prompt for the chatbot")
    model: str = Field("gpt-3.5-turbo", description="OpenAI model to use")
    temperature: float = Field(0.7, ge=0.0, le=2.0, description="Model temperature")
    knowledge_base: Optional[Dict[str, Any]] = Field(None, description="Knowledge base configuration")
    api_integrations: Optional[List[Dict[str, Any]]] = Field(None, description="External API integrations")


class SendMessageRequest(BaseModel):
    """Send message request schema"""
    message: str = Field(..., description="User message")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context")
    conversation_id: Optional[str] = Field(None, description="Conversation identifier for maintaining context")


class ChatFlowResponse(BaseModel):
    """ChatFlow response schema"""
    success: bool
    response: Optional[str] = None
    conversation_id: Optional[str] = None
    flow_id: Optional[str] = None
    api_responses: Optional[List[Dict[str, Any]]] = None
    error: Optional[str] = None


class FlowInfo(BaseModel):
    """Flow information schema"""
    flow_id: str
    name: str
    model: str
    created_at: str
    updated_at: str


class UpdateFlowRequest(BaseModel):
    """Update flow request schema"""
    name: Optional[str] = None
    system_prompt: Optional[str] = None
    model: Optional[str] = None
    temperature: Optional[float] = Field(None, ge=0.0, le=2.0)
    knowledge_base: Optional[Dict[str, Any]] = None
    api_integrations: Optional[List[Dict[str, Any]]] = None

