"""
APITester Pro service - Lightweight client for testing REST, GraphQL and WebSocket APIs
"""
import json
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
import httpx
from gql import gql, Client
from gql.transport.aiohttp import AIOHTTPTransport
import websockets
from app.core.config import settings


class APITesterService:
    """Service for API testing (REST, GraphQL, WebSocket)"""
    
    def __init__(self):
        self.history_dir = Path(settings.UPLOAD_DIR) / "api_tester"
        self.history_dir.mkdir(parents=True, exist_ok=True)
        self.history_file = self.history_dir / "history.json"
        self.collections_dir = self.history_dir / "collections"
        self.collections_dir.mkdir(parents=True, exist_ok=True)
        self._history = self._load_history()
    
    def _load_history(self) -> List[Dict[str, Any]]:
        """Load request history from file"""
        if self.history_file.exists():
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return []
        return []
    
    def _save_history(self):
        """Save request history to file"""
        try:
            # Keep only last 1000 requests
            history = self._history[-1000:]
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(history, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving history: {e}")
    
    async def test_rest_api(
        self,
        method: str,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        body: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        timeout: int = 30
    ) -> Dict[str, Any]:
        """
        Test REST API endpoint
        
        Args:
            method: HTTP method (GET, POST, PUT, DELETE, PATCH)
            url: API endpoint URL
            headers: HTTP headers
            body: Request body (for POST, PUT, PATCH)
            params: Query parameters
            timeout: Request timeout in seconds
        
        Returns:
            Dictionary with test results
        """
        request_id = f"rest_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
        start_time = datetime.now()
        
        result = {
            "request_id": request_id,
            "api_type": "REST",
            "method": method.upper(),
            "url": url,
            "timestamp": start_time.isoformat(),
            "status_code": None,
            "response_headers": {},
            "response_body": None,
            "response_time_ms": 0,
            "error": None,
            "success": False
        }
        
        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                # Prepare request
                request_data = {
                    "method": method.upper(),
                    "url": url,
                    "headers": headers or {},
                    "timeout": timeout
                }
                
                if params:
                    request_data["params"] = params
                
                if body and method.upper() in ["POST", "PUT", "PATCH"]:
                    if headers and "content-type" in headers.get("content-type", "").lower():
                        if "application/json" in headers.get("content-type", "").lower():
                            request_data["json"] = body
                        else:
                            request_data["data"] = body
                    else:
                        # Default to JSON
                        request_data["json"] = body
                        if "headers" not in request_data:
                            request_data["headers"] = {}
                        request_data["headers"]["Content-Type"] = "application/json"
                
                # Make request
                response = await client.request(**request_data)
                
                end_time = datetime.now()
                response_time = (end_time - start_time).total_seconds() * 1000
                
                # Parse response
                try:
                    response_body = response.json()
                except Exception:
                    response_body = response.text
                
                result.update({
                    "status_code": response.status_code,
                    "response_headers": dict(response.headers),
                    "response_body": response_body,
                    "response_time_ms": round(response_time, 2),
                    "success": 200 <= response.status_code < 300
                })
        
        except httpx.TimeoutException:
            result["error"] = f"Request timeout after {timeout} seconds"
        except httpx.RequestError as e:
            result["error"] = f"Request error: {str(e)}"
        except Exception as e:
            result["error"] = f"Unexpected error: {str(e)}"
        
        # Save to history
        self._history.append(result)
        self._save_history()
        
        return result
    
    async def test_graphql(
        self,
        url: str,
        query: str,
        variables: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        timeout: int = 30
    ) -> Dict[str, Any]:
        """
        Test GraphQL API
        
        Args:
            url: GraphQL endpoint URL
            query: GraphQL query string
            variables: GraphQL variables
            headers: HTTP headers
            timeout: Request timeout in seconds
        
        Returns:
            Dictionary with test results
        """
        request_id = f"graphql_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
        start_time = datetime.now()
        
        result = {
            "request_id": request_id,
            "api_type": "GraphQL",
            "url": url,
            "query": query,
            "variables": variables or {},
            "timestamp": start_time.isoformat(),
            "response_data": None,
            "response_errors": None,
            "response_time_ms": 0,
            "error": None,
            "success": False
        }
        
        try:
            # Create transport
            transport = AIOHTTPTransport(url=url, headers=headers or {})
            
            # Create client
            async with Client(transport=transport, fetch_schema_from_transport=False) as session:
                # Execute query
                gql_query = gql(query)
                response = await session.execute(
                    gql_query,
                    variable_values=variables or {}
                )
                
                end_time = datetime.now()
                response_time = (end_time - start_time).total_seconds() * 1000
                
                result.update({
                    "response_data": response,
                    "response_time_ms": round(response_time, 2),
                    "success": True
                })
        
        except Exception as e:
            error_msg = str(e)
            result["error"] = error_msg
            result["response_errors"] = [{"message": error_msg}]
        
        # Save to history
        self._history.append(result)
        self._save_history()
        
        return result
    
    async def test_websocket(
        self,
        url: str,
        message: str,
        headers: Optional[Dict[str, str]] = None,
        timeout: int = 30,
        wait_for_response: bool = True
    ) -> Dict[str, Any]:
        """
        Test WebSocket API
        
        Args:
            url: WebSocket URL (ws:// or wss://)
            message: Message to send
            headers: HTTP headers for connection
            timeout: Connection timeout in seconds
            wait_for_response: Whether to wait for response
        
        Returns:
            Dictionary with test results
        """
        request_id = f"ws_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
        start_time = datetime.now()
        
        result = {
            "request_id": request_id,
            "api_type": "WebSocket",
            "url": url,
            "message": message,
            "timestamp": start_time.isoformat(),
            "response": None,
            "response_time_ms": 0,
            "error": None,
            "success": False
        }
        
        try:
            # Connect to WebSocket
            async with websockets.connect(
                url,
                extra_headers=headers or {},
                ping_interval=None
            ) as websocket:
                # Send message
                await websocket.send(message)
                
                if wait_for_response:
                    # Wait for response with timeout
                    try:
                        response = await asyncio.wait_for(
                            websocket.recv(),
                            timeout=timeout
                        )
                        end_time = datetime.now()
                        response_time = (end_time - start_time).total_seconds() * 1000
                        
                        result.update({
                            "response": response,
                            "response_time_ms": round(response_time, 2),
                            "success": True
                        })
                    except asyncio.TimeoutError:
                        result["error"] = f"Timeout waiting for response after {timeout} seconds"
                else:
                    end_time = datetime.now()
                    response_time = (end_time - start_time).total_seconds() * 1000
                    result.update({
                        "response_time_ms": round(response_time, 2),
                        "success": True
                    })
        
        except Exception as e:
            result["error"] = f"WebSocket error: {str(e)}"
        
        # Save to history
        self._history.append(result)
        self._save_history()
        
        return result
    
    def get_history(
        self,
        limit: int = 50,
        api_type: Optional[str] = None,
        method: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get request history
        
        Args:
            limit: Maximum number of requests to return
            api_type: Filter by API type (REST, GraphQL, WebSocket)
            method: Filter by HTTP method (for REST only)
        
        Returns:
            List of request history items
        """
        history = self._history.copy()
        
        # Apply filters
        if api_type:
            history = [h for h in history if h.get("api_type") == api_type]
        
        if method:
            history = [h for h in history if h.get("method") == method.upper()]
        
        # Return last N items
        return list(reversed(history[-limit:]))
    
    def save_collection(self, name: str, requests: List[Dict[str, Any]]) -> bool:
        """Save a collection of requests"""
        try:
            collection_file = self.collections_dir / f"{name}.json"
            collection_data = {
                "name": name,
                "created_at": datetime.now().isoformat(),
                "requests": requests
            }
            with open(collection_file, 'w', encoding='utf-8') as f:
                json.dump(collection_data, f, indent=2, ensure_ascii=False)
            return True
        except Exception:
            return False
    
    def load_collection(self, name: str) -> Optional[Dict[str, Any]]:
        """Load a collection of requests"""
        try:
            collection_file = self.collections_dir / f"{name}.json"
            if collection_file.exists():
                with open(collection_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return None
        except Exception:
            return None
    
    def list_collections(self) -> List[str]:
        """List all saved collections"""
        collections = []
        for file in self.collections_dir.glob("*.json"):
            collections.append(file.stem)
        return sorted(collections)

