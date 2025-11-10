"""
APITester Pro Pydantic schemas
"""
from pydantic import BaseModel, HttpUrl, Field
from typing import Optional, Dict, Any, List


class RESTTestRequest(BaseModel):
    """REST API test request schema"""
    method: str = Field(..., description="HTTP method: GET, POST, PUT, DELETE, PATCH")
    url: HttpUrl = Field(..., description="API endpoint URL")
    headers: Optional[Dict[str, str]] = Field(None, description="HTTP headers")
    body: Optional[Dict[str, Any]] = Field(None, description="Request body (for POST, PUT, PATCH)")
    params: Optional[Dict[str, Any]] = Field(None, description="Query parameters")
    timeout: int = Field(30, ge=1, le=300, description="Request timeout in seconds")


class GraphQLTestRequest(BaseModel):
    """GraphQL API test request schema"""
    url: HttpUrl = Field(..., description="GraphQL endpoint URL")
    query: str = Field(..., description="GraphQL query string")
    variables: Optional[Dict[str, Any]] = Field(None, description="GraphQL variables")
    headers: Optional[Dict[str, str]] = Field(None, description="HTTP headers")
    timeout: int = Field(30, ge=1, le=300, description="Request timeout in seconds")


class WebSocketTestRequest(BaseModel):
    """WebSocket API test request schema"""
    url: str = Field(..., description="WebSocket URL (ws:// or wss://)")
    message: str = Field(..., description="Message to send")
    headers: Optional[Dict[str, str]] = Field(None, description="HTTP headers for connection")
    timeout: int = Field(30, ge=1, le=300, description="Connection timeout in seconds")
    wait_for_response: bool = Field(True, description="Whether to wait for response")


class APITestRequest(BaseModel):
    """Generic API test request schema (for backward compatibility)"""
    method: str = Field(..., description="HTTP method for REST, or 'GraphQL' or 'WebSocket'")
    url: str = Field(..., description="API endpoint URL")
    headers: Optional[Dict[str, str]] = Field(None, description="HTTP headers")
    body: Optional[Dict[str, Any]] = Field(None, description="Request body")
    api_type: str = Field("REST", description="API type: REST, GraphQL, WebSocket")


class RESTTestResponse(BaseModel):
    """REST API test response schema"""
    request_id: str
    api_type: str
    method: str
    url: str
    timestamp: str
    status_code: Optional[int]
    response_headers: Dict[str, str]
    response_body: Optional[Any]
    response_time_ms: float
    error: Optional[str]
    success: bool


class GraphQLTestResponse(BaseModel):
    """GraphQL API test response schema"""
    request_id: str
    api_type: str
    url: str
    query: str
    variables: Dict[str, Any]
    timestamp: str
    response_data: Optional[Any]
    response_errors: Optional[List[Dict[str, Any]]]
    response_time_ms: float
    error: Optional[str]
    success: bool


class WebSocketTestResponse(BaseModel):
    """WebSocket API test response schema"""
    request_id: str
    api_type: str
    url: str
    message: str
    timestamp: str
    response: Optional[str]
    response_time_ms: float
    error: Optional[str]
    success: bool


class CollectionRequest(BaseModel):
    """Collection save request schema"""
    name: str = Field(..., description="Collection name")
    requests: List[Dict[str, Any]] = Field(..., description="List of requests to save")


class HistoryFilter(BaseModel):
    """History filter schema"""
    limit: int = Field(50, ge=1, le=1000, description="Maximum number of requests")
    api_type: Optional[str] = Field(None, description="Filter by API type: REST, GraphQL, WebSocket")
    method: Optional[str] = Field(None, description="Filter by HTTP method (for REST only)")

