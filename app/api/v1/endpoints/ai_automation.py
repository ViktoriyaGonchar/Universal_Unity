"""
AI & Automation endpoints
"""
from fastapi import APIRouter, HTTPException
from typing import Optional, List
from app.schemas.chatflow import (
    CreateFlowRequest,
    SendMessageRequest,
    ChatFlowResponse,
    FlowInfo,
    UpdateFlowRequest
)
from app.services.chatflow import ChatFlowService
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize service
chatflow_service = ChatFlowService()


# ChatFlow Builder
@router.post("/chatflow/create")
async def chatflow_create(request: CreateFlowRequest):
    """
    ChatFlow Builder - Create a new chatbot flow
    
    Create an intelligent chatbot with:
    - Custom system prompts
    - Knowledge base integration
    - External API integrations
    - Conversation memory
    """
    try:
        result = chatflow_service.create_flow(
            flow_id=request.flow_id,
            name=request.name,
            system_prompt=request.system_prompt,
            model=request.model,
            temperature=request.temperature,
            knowledge_base=request.knowledge_base,
            api_integrations=request.api_integrations
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create flow")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"ChatFlow creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create flow: {str(e)}"
        )


@router.post("/chatflow/{flow_id}/send", response_model=ChatFlowResponse)
async def chatflow_send(flow_id: str, request: SendMessageRequest):
    """
    ChatFlow Builder - Send a message to the chatbot
    
    Send a message to an intelligent chatbot with:
    - Conversation context
    - Knowledge base lookup
    - External API integration
    - AI-powered responses
    """
    try:
        result = chatflow_service.send_message(
            flow_id=flow_id,
            message=request.message,
            context=request.context,
            conversation_id=request.conversation_id
        )
        
        if result.get("success"):
            return ChatFlowResponse(**result)
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to send message")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"ChatFlow send error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to send message: {str(e)}"
        )


@router.get("/chatflow/flows", response_model=List[FlowInfo])
async def chatflow_list_flows():
    """List all chatbot flows"""
    try:
        flows = chatflow_service.list_flows()
        return [FlowInfo(**flow) for flow in flows]
    except Exception as e:
        logger.error(f"Error listing flows: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list flows: {str(e)}"
        )


@router.get("/chatflow/flows/{flow_id}")
async def chatflow_get_flow(flow_id: str):
    """Get flow configuration"""
    try:
        flow = chatflow_service.get_flow(flow_id)
        if flow:
            return {
                "status": "success",
                "flow": flow
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Flow '{flow_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting flow: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get flow: {str(e)}"
        )


@router.put("/chatflow/flows/{flow_id}")
async def chatflow_update_flow(flow_id: str, request: UpdateFlowRequest):
    """Update flow configuration"""
    try:
        updates = request.model_dump(exclude_unset=True)
        result = chatflow_service.update_flow(flow_id, updates)
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to update flow")
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating flow: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update flow: {str(e)}"
        )


@router.delete("/chatflow/flows/{flow_id}")
async def chatflow_delete_flow(flow_id: str):
    """Delete a flow"""
    try:
        success = chatflow_service.delete_flow(flow_id)
        if success:
            return {
                "status": "success",
                "message": f"Flow '{flow_id}' deleted successfully"
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Flow '{flow_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting flow: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete flow: {str(e)}"
        )


# CodePilot Assistant
from app.schemas.codepilot import (
    CodeGenerationRequest,
    CodeGenerationResponse,
    CodeTestRequest,
    CodeTestResponse,
    CodeDeployRequest,
    CodeDeployResponse,
    ProjectInfo
)
from app.services.codepilot import CodePilotService

# Initialize service
codepilot_service = CodePilotService()


@router.post("/codepilot/generate", response_model=CodeGenerationResponse)
async def codepilot_generate(request: CodeGenerationRequest):
    """
    CodePilot Assistant - Generate code using AI
    
    Generate code based on natural language prompt with:
    - Support for multiple programming languages
    - Context-aware code generation
    - Customizable AI models
    """
    try:
        result = codepilot_service.generate_code(
            prompt=request.prompt,
            language=request.language,
            context=request.context,
            model=request.model,
            temperature=request.temperature
        )
        
        if result.get("success"):
            return CodeGenerationResponse(**result)
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to generate code")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Code generation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate code: {str(e)}"
        )


@router.post("/codepilot/test", response_model=CodeTestResponse)
async def codepilot_test(request: CodeTestRequest):
    """
    CodePilot Assistant - Test generated code
    
    Test code execution with:
    - Syntax validation
    - Runtime testing
    - Custom test cases
    - Error detection
    """
    try:
        result = codepilot_service.test_code(
            code=request.code,
            language=request.language,
            test_cases=request.test_cases
        )
        
        return CodeTestResponse(**result)
    
    except Exception as e:
        logger.error(f"Code testing error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to test code: {str(e)}"
        )


@router.post("/codepilot/deploy", response_model=CodeDeployResponse)
async def codepilot_deploy(request: CodeDeployRequest):
    """
    CodePilot Assistant - Deploy generated code
    
    Deploy code with support for:
    - Local deployment
    - Docker containerization
    - Cloud deployment (basic)
    """
    try:
        result = codepilot_service.deploy_code(
            code=request.code,
            language=request.language,
            project_name=request.project_name,
            deployment_type=request.deployment_type
        )
        
        if result.get("success"):
            return CodeDeployResponse(**result)
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to deploy code")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Code deployment error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to deploy code: {str(e)}"
        )


@router.get("/codepilot/projects", response_model=List[ProjectInfo])
async def codepilot_list_projects():
    """List all code projects"""
    try:
        projects = codepilot_service.list_projects()
        return [ProjectInfo(**project) for project in projects]
    except Exception as e:
        logger.error(f"Error listing projects: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list projects: {str(e)}"
        )


@router.get("/codepilot/projects/{project_id}")
async def codepilot_get_project(project_id: str):
    """Get project information"""
    try:
        project = codepilot_service.get_project(project_id)
        if project:
            return {
                "status": "success",
                "project": project
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Project '{project_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting project: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get project: {str(e)}"
        )


# MultiAgent Studio
from app.schemas.multiagent import (
    CreateAgentRequest,
    AgentTaskRequest,
    AgentInfo,
    TaskExecutionResponse,
    UpdateAgentRequest,
    SessionInfo
)
from app.services.multiagent import MultiAgentService

# Initialize service
multiagent_service = MultiAgentService()


@router.post("/multiagent/agents")
async def multiagent_create_agent(request: CreateAgentRequest):
    """
    MultiAgent Studio - Create a new AI agent
    
    Create an AI agent with:
    - Custom role and behavior
    - System prompts
    - Capabilities definition
    """
    try:
        result = multiagent_service.create_agent(
            agent_id=request.agent_id,
            name=request.name,
            role=request.role,
            system_prompt=request.system_prompt,
            model=request.model,
            temperature=request.temperature,
            capabilities=request.capabilities
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create agent")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"MultiAgent creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create agent: {str(e)}"
        )


@router.post("/multiagent/execute", response_model=TaskExecutionResponse)
async def multiagent_execute(request: AgentTaskRequest):
    """
    MultiAgent Studio - Execute task with multiple agents
    
    Execute a task using multiple AI agents with different collaboration modes:
    - Sequential: Agents work one after another
    - Parallel: Agents work simultaneously
    - Collaborative: Agents collaborate and iterate
    """
    try:
        result = await multiagent_service.execute_task(
            task=request.task,
            agent_ids=request.agent_ids,
            collaboration_mode=request.collaboration_mode,
            context=request.context
        )
        
        if result.get("success"):
            return TaskExecutionResponse(**result)
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to execute task")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"MultiAgent execution error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to execute task: {str(e)}"
        )


@router.get("/multiagent/agents", response_model=List[AgentInfo])
async def multiagent_list_agents():
    """List all AI agents"""
    try:
        agents = multiagent_service.list_agents()
        return [AgentInfo(**agent) for agent in agents]
    except Exception as e:
        logger.error(f"Error listing agents: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list agents: {str(e)}"
        )


@router.get("/multiagent/agents/{agent_id}")
async def multiagent_get_agent(agent_id: str):
    """Get agent configuration"""
    try:
        agent = multiagent_service.get_agent(agent_id)
        if agent:
            return {
                "status": "success",
                "agent": agent
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Agent '{agent_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting agent: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get agent: {str(e)}"
        )


@router.put("/multiagent/agents/{agent_id}")
async def multiagent_update_agent(agent_id: str, request: UpdateAgentRequest):
    """Update agent configuration"""
    try:
        updates = request.model_dump(exclude_unset=True)
        result = multiagent_service.update_agent(agent_id, updates)
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to update agent")
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating agent: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update agent: {str(e)}"
        )


@router.delete("/multiagent/agents/{agent_id}")
async def multiagent_delete_agent(agent_id: str):
    """Delete an agent"""
    try:
        success = multiagent_service.delete_agent(agent_id)
        if success:
            return {
                "status": "success",
                "message": f"Agent '{agent_id}' deleted successfully"
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Agent '{agent_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting agent: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete agent: {str(e)}"
        )


@router.get("/multiagent/available")
async def multiagent_available_agents():
    """Get list of available agent types"""
    try:
        agents = multiagent_service.get_available_agents()
        return {
            "status": "success",
            "agents": agents,
            "count": len(agents)
        }
    except Exception as e:
        logger.error(f"Error getting available agents: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get available agents: {str(e)}"
        )


@router.get("/multiagent/sessions", response_model=List[SessionInfo])
async def multiagent_list_sessions(limit: int = 50):
    """List recent agent sessions"""
    try:
        sessions = multiagent_service.list_sessions(limit=limit)
        return [SessionInfo(**session) for session in sessions]
    except Exception as e:
        logger.error(f"Error listing sessions: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list sessions: {str(e)}"
        )


@router.get("/multiagent/sessions/{session_id}")
async def multiagent_get_session(session_id: str):
    """Get session information"""
    try:
        session = multiagent_service.get_session(session_id)
        if session:
            return {
                "status": "success",
                "session": session
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Session '{session_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting session: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get session: {str(e)}"
        )

