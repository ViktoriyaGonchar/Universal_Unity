"""
ChatFlow Builder service - Framework for creating intelligent chatbots
"""
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, AIMessage, SystemMessage
from langchain.memory import ConversationBufferMemory
from app.core.config import settings


class ChatFlowService:
    """Service for building intelligent chatbots"""
    
    def __init__(self):
        self.flows_dir = Path(settings.UPLOAD_DIR) / "chatflow"
        self.flows_dir.mkdir(parents=True, exist_ok=True)
        self.flows_file = self.flows_dir / "flows.json"
        self._flows = self._load_flows()
        self._conversations = {}  # Store active conversations
    
    def _load_flows(self) -> Dict[str, Any]:
        """Load chatbot flows from file"""
        if self.flows_file.exists():
            try:
                with open(self.flows_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_flows(self):
        """Save chatbot flows to file"""
        try:
            with open(self.flows_file, 'w', encoding='utf-8') as f:
                json.dump(self._flows, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving flows: {e}")
    
    def create_flow(
        self,
        flow_id: str,
        name: str,
        system_prompt: Optional[str] = None,
        model: str = "gpt-3.5-turbo",
        temperature: float = 0.7,
        knowledge_base: Optional[Dict[str, Any]] = None,
        api_integrations: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Create a new chatbot flow
        
        Args:
            flow_id: Unique identifier for the flow
            name: Flow name
            system_prompt: System prompt for the chatbot
            model: OpenAI model to use
            temperature: Model temperature
            knowledge_base: Knowledge base configuration
            api_integrations: External API integrations
        
        Returns:
            Dictionary with flow creation result
        """
        try:
            if not settings.OPENAI_API_KEY:
                return {
                    "success": False,
                    "error": "OpenAI API key not configured"
                }
            
            flow = {
                "flow_id": flow_id,
                "name": name,
                "system_prompt": system_prompt or "You are a helpful assistant.",
                "model": model,
                "temperature": temperature,
                "knowledge_base": knowledge_base or {},
                "api_integrations": api_integrations or [],
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
            
            self._flows[flow_id] = flow
            self._save_flows()
            
            return {
                "success": True,
                "message": f"Flow '{name}' created successfully",
                "flow_id": flow_id,
                "flow": flow
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def send_message(
        self,
        flow_id: str,
        message: str,
        context: Optional[Dict[str, Any]] = None,
        conversation_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Send a message to the chatbot
        
        Args:
            flow_id: Flow identifier
            message: User message
            context: Additional context
            conversation_id: Conversation identifier (for maintaining context)
        
        Returns:
            Dictionary with chatbot response
        """
        try:
            if flow_id not in self._flows:
                return {
                    "success": False,
                    "error": f"Flow '{flow_id}' not found"
                }
            
            if not settings.OPENAI_API_KEY:
                return {
                    "success": False,
                    "error": "OpenAI API key not configured"
                }
            
            flow = self._flows[flow_id]
            
            # Initialize or get conversation memory
            if conversation_id is None:
                conversation_id = f"conv_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            if conversation_id not in self._conversations:
                memory = ConversationBufferMemory()
                self._conversations[conversation_id] = {
                    "memory": memory,
                    "flow_id": flow_id,
                    "created_at": datetime.now().isoformat()
                }
            else:
                memory = self._conversations[conversation_id]["memory"]
            
            # Initialize LLM
            llm = ChatOpenAI(
                model=flow["model"],
                temperature=flow["temperature"],
                openai_api_key=settings.OPENAI_API_KEY
            )
            
            # Build messages
            messages = []
            
            # Add system prompt
            if flow["system_prompt"]:
                messages.append(SystemMessage(content=flow["system_prompt"]))
            
            # Add knowledge base context if available
            if flow.get("knowledge_base") and context:
                kb_context = self._get_knowledge_base_context(
                    flow["knowledge_base"],
                    message,
                    context
                )
                if kb_context:
                    messages.append(SystemMessage(
                        content=f"Additional context from knowledge base:\n{kb_context}"
                    ))
            
            # Add conversation history
            if hasattr(memory, 'chat_memory') and memory.chat_memory.messages:
                for msg in memory.chat_memory.messages:
                    messages.append(msg)
            
            # Add current user message
            messages.append(HumanMessage(content=message))
            
            # Call external APIs if configured
            api_responses = []
            if flow.get("api_integrations"):
                api_responses = self._call_api_integrations(
                    flow["api_integrations"],
                    message,
                    context
                )
            
            # Get response from LLM
            response = llm(messages)
            ai_response = response.content
            
            # Add API responses to context if available
            if api_responses:
                ai_response += f"\n\n[Additional information from APIs: {json.dumps(api_responses, indent=2)}]"
            
            # Save to memory
            memory.chat_memory.add_user_message(message)
            memory.chat_memory.add_ai_message(ai_response)
            
            return {
                "success": True,
                "response": ai_response,
                "conversation_id": conversation_id,
                "flow_id": flow_id,
                "api_responses": api_responses if api_responses else None
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _get_knowledge_base_context(
        self,
        knowledge_base: Dict[str, Any],
        message: str,
        context: Optional[Dict[str, Any]]
    ) -> Optional[str]:
        """Get relevant context from knowledge base"""
        # Simple implementation - can be extended with vector search
        if knowledge_base.get("type") == "simple":
            # Simple keyword matching
            kb_data = knowledge_base.get("data", {})
            keywords = message.lower().split()
            relevant_info = []
            
            for key, value in kb_data.items():
                if any(keyword in key.lower() or keyword in str(value).lower() for keyword in keywords):
                    relevant_info.append(f"{key}: {value}")
            
            return "\n".join(relevant_info) if relevant_info else None
        
        return None
    
    def _call_api_integrations(
        self,
        api_integrations: List[Dict[str, Any]],
        message: str,
        context: Optional[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Call external API integrations"""
        responses = []
        
        for integration in api_integrations:
            try:
                api_type = integration.get("type", "rest")
                api_url = integration.get("url", "")
                api_method = integration.get("method", "GET")
                api_headers = integration.get("headers", {})
                api_body = integration.get("body", {})
                
                if api_type == "rest":
                    import httpx
                    with httpx.Client() as client:
                        if api_method.upper() == "GET":
                            response = client.get(api_url, headers=api_headers, timeout=5)
                        elif api_method.upper() == "POST":
                            response = client.post(api_url, json=api_body, headers=api_headers, timeout=5)
                        else:
                            continue
                        
                        responses.append({
                            "integration": integration.get("name", "unknown"),
                            "status": response.status_code,
                            "data": response.json() if response.headers.get("content-type", "").startswith("application/json") else response.text
                        })
            except Exception as e:
                responses.append({
                    "integration": integration.get("name", "unknown"),
                    "error": str(e)
                })
        
        return responses
    
    def get_flow(self, flow_id: str) -> Optional[Dict[str, Any]]:
        """Get flow configuration"""
        return self._flows.get(flow_id)
    
    def list_flows(self) -> List[Dict[str, Any]]:
        """List all flows"""
        return [
            {
                "flow_id": flow_id,
                "name": flow.get("name", ""),
                "model": flow.get("model", ""),
                "created_at": flow.get("created_at", ""),
                "updated_at": flow.get("updated_at", "")
            }
            for flow_id, flow in self._flows.items()
        ]
    
    def delete_flow(self, flow_id: str) -> bool:
        """Delete a flow"""
        if flow_id in self._flows:
            del self._flows[flow_id]
            self._save_flows()
            return True
        return False
    
    def update_flow(self, flow_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Update flow configuration"""
        if flow_id not in self._flows:
            return {
                "success": False,
                "error": f"Flow '{flow_id}' not found"
            }
        
        try:
            self._flows[flow_id].update(updates)
            self._flows[flow_id]["updated_at"] = datetime.now().isoformat()
            self._save_flows()
            
            return {
                "success": True,
                "message": f"Flow '{flow_id}' updated successfully",
                "flow": self._flows[flow_id]
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

