"""
MultiAgent Studio service - Platform for creating multiple AI agents working together
"""
import json
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage
from app.core.config import settings


class MultiAgentService:
    """Service for managing multiple AI agents"""
    
    def __init__(self):
        self.agents_dir = Path(settings.UPLOAD_DIR) / "multiagent"
        self.agents_dir.mkdir(parents=True, exist_ok=True)
        self.agents_file = self.agents_dir / "agents.json"
        self.sessions_file = self.agents_dir / "sessions.json"
        self._agents = self._load_agents()
        self._sessions = self._load_sessions()
    
    def _load_agents(self) -> Dict[str, Any]:
        """Load agent definitions from file"""
        if self.agents_file.exists():
            try:
                with open(self.agents_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_agents(self):
        """Save agent definitions to file"""
        try:
            with open(self.agents_file, 'w', encoding='utf-8') as f:
                json.dump(self._agents, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving agents: {e}")
    
    def _load_sessions(self) -> Dict[str, Any]:
        """Load agent sessions from file"""
        if self.sessions_file.exists():
            try:
                with open(self.sessions_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_sessions(self):
        """Save agent sessions to file"""
        try:
            with open(self.sessions_file, 'w', encoding='utf-8') as f:
                json.dump(self._sessions, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving sessions: {e}")
    
    def create_agent(
        self,
        agent_id: str,
        name: str,
        role: str,
        system_prompt: str,
        model: str = "gpt-3.5-turbo",
        temperature: float = 0.7,
        capabilities: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Create a new AI agent
        
        Args:
            agent_id: Unique identifier for the agent
            name: Agent name
            role: Agent role (researcher, coder, tester, deployer, etc.)
            system_prompt: System prompt defining agent behavior
            model: OpenAI model to use
            temperature: Model temperature
            capabilities: List of agent capabilities
        
        Returns:
            Dictionary with agent creation result
        """
        try:
            if not settings.OPENAI_API_KEY:
                return {
                    "success": False,
                    "error": "OpenAI API key not configured"
                }
            
            agent = {
                "agent_id": agent_id,
                "name": name,
                "role": role,
                "system_prompt": system_prompt,
                "model": model,
                "temperature": temperature,
                "capabilities": capabilities or [],
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
            
            self._agents[agent_id] = agent
            self._save_agents()
            
            return {
                "success": True,
                "message": f"Agent '{name}' created successfully",
                "agent_id": agent_id,
                "agent": agent
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    async def execute_task(
        self,
        task: str,
        agent_ids: List[str],
        collaboration_mode: str = "sequential",
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Execute a task using multiple agents
        
        Args:
            task: Task description
            agent_ids: List of agent IDs to use
            collaboration_mode: Mode of collaboration (sequential, parallel, collaborative)
            context: Additional context
        
        Returns:
            Dictionary with execution results
        """
        try:
            if not settings.OPENAI_API_KEY:
                return {
                    "success": False,
                    "error": "OpenAI API key not configured"
                }
            
            # Validate agents exist
            agents = []
            for agent_id in agent_ids:
                if agent_id not in self._agents:
                    return {
                        "success": False,
                        "error": f"Agent '{agent_id}' not found"
                    }
                agents.append(self._agents[agent_id])
            
            session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            results = {}
            shared_context = context or {}
            
            if collaboration_mode == "sequential":
                # Agents work one after another, passing results
                previous_result = None
                for agent in agents:
                    agent_task = task
                    if previous_result:
                        agent_task = f"Previous agent result: {previous_result}\n\nContinue with: {task}"
                    
                    result = await self._execute_agent_task(agent, agent_task, shared_context)
                    results[agent["agent_id"]] = result
                    previous_result = result.get("response", "")
                    shared_context[f"agent_{agent['agent_id']}_result"] = result
            
            elif collaboration_mode == "parallel":
                # Agents work simultaneously
                tasks = [
                    self._execute_agent_task(agent, task, shared_context)
                    for agent in agents
                ]
                agent_results = await asyncio.gather(*tasks)
                
                for agent, result in zip(agents, agent_results):
                    results[agent["agent_id"]] = result
            
            elif collaboration_mode == "collaborative":
                # Agents collaborate, can see each other's work
                for iteration in range(3):  # Max 3 iterations
                    iteration_results = {}
                    for agent in agents:
                        # Include other agents' results in context
                        other_results = {
                            aid: results.get(aid, {}).get("response", "")
                            for aid in agent_ids if aid != agent["agent_id"]
                        }
                        agent_context = {**shared_context, "other_agents": other_results}
                        
                        agent_task = f"Iteration {iteration + 1}: {task}"
                        result = await self._execute_agent_task(agent, agent_task, agent_context)
                        iteration_results[agent["agent_id"]] = result
                    
                    results.update(iteration_results)
                    
                    # Check if agents agree (simple check)
                    if iteration > 0:
                        responses = [r.get("response", "") for r in iteration_results.values()]
                        if len(set(responses)) == 1:  # All same response
                            break
            else:
                return {
                    "success": False,
                    "error": f"Unknown collaboration mode: {collaboration_mode}"
                }
            
            # Save session
            session = {
                "session_id": session_id,
                "task": task,
                "agent_ids": agent_ids,
                "collaboration_mode": collaboration_mode,
                "results": results,
                "created_at": datetime.now().isoformat()
            }
            self._sessions[session_id] = session
            self._save_sessions()
            
            return {
                "success": True,
                "session_id": session_id,
                "task": task,
                "collaboration_mode": collaboration_mode,
                "results": results,
                "summary": self._generate_summary(results)
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _execute_agent_task(
        self,
        agent: Dict[str, Any],
        task: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute a task with a single agent"""
        try:
            # Initialize LLM
            llm = ChatOpenAI(
                model=agent["model"],
                temperature=agent["temperature"],
                openai_api_key=settings.OPENAI_API_KEY
            )
            
            # Build messages
            system_prompt = agent["system_prompt"]
            if context:
                system_prompt += f"\n\nContext: {json.dumps(context, indent=2)}"
            
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=task)
            ]
            
            # Get response (ChatOpenAI supports async)
            response = await llm.ainvoke(messages)
            agent_response = response.content
            
            return {
                "agent_id": agent["agent_id"],
                "agent_name": agent["name"],
                "role": agent["role"],
                "response": agent_response,
                "timestamp": datetime.now().isoformat()
            }
        
        except Exception as e:
            return {
                "agent_id": agent["agent_id"],
                "agent_name": agent["name"],
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def _generate_summary(self, results: Dict[str, Any]) -> str:
        """Generate summary of agent results"""
        summary_parts = []
        for agent_id, result in results.items():
            if "error" not in result:
                summary_parts.append(f"{result.get('agent_name', agent_id)}: {result.get('response', '')[:100]}...")
            else:
                summary_parts.append(f"{result.get('agent_name', agent_id)}: Error - {result.get('error', '')}")
        return "\n".join(summary_parts)
    
    def get_agent(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """Get agent configuration"""
        return self._agents.get(agent_id)
    
    def list_agents(self) -> List[Dict[str, Any]]:
        """List all agents"""
        return [
            {
                "agent_id": agent_id,
                "name": agent.get("name", ""),
                "role": agent.get("role", ""),
                "capabilities": agent.get("capabilities", []),
                "created_at": agent.get("created_at", "")
            }
            for agent_id, agent in self._agents.items()
        ]
    
    def delete_agent(self, agent_id: str) -> bool:
        """Delete an agent"""
        if agent_id in self._agents:
            del self._agents[agent_id]
            self._save_agents()
            return True
        return False
    
    def update_agent(self, agent_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Update agent configuration"""
        if agent_id not in self._agents:
            return {
                "success": False,
                "error": f"Agent '{agent_id}' not found"
            }
        
        try:
            self._agents[agent_id].update(updates)
            self._agents[agent_id]["updated_at"] = datetime.now().isoformat()
            self._save_agents()
            
            return {
                "success": True,
                "message": f"Agent '{agent_id}' updated successfully",
                "agent": self._agents[agent_id]
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session information"""
        return self._sessions.get(session_id)
    
    def list_sessions(self, limit: int = 50) -> List[Dict[str, Any]]:
        """List recent sessions"""
        sessions = list(self._sessions.values())
        sessions.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        return sessions[:limit]
    
    def get_available_agents(self) -> List[str]:
        """Get list of available agent types"""
        return ["researcher", "coder", "tester", "deployer", "analyst", "writer", "reviewer"]

