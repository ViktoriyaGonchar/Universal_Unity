"""
Microservices endpoints
"""
from fastapi import APIRouter, HTTPException
from typing import Optional, Dict, Any, List
from app.schemas.microservices import (
    RegisterServiceRequest,
    DeployServiceRequest,
    ScaleServiceRequest,
    ServiceInfo
)
from app.services.microservices_orchestrator import MicroservicesOrchestratorService
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize service
microservices_orchestrator_service = MicroservicesOrchestratorService()


# Microservices Orchestrator
@router.post("/microservices-orchestrator/services/register")
async def microservices_orchestrator_register(request: RegisterServiceRequest):
    """
    Microservices Orchestrator - Register a microservice
    
    Register services with:
    - Auto-scaling configuration
    - Dependency management
    - Health monitoring
    """
    try:
        result = microservices_orchestrator_service.register_service(
            service_name=request.service_name,
            service_type=request.service_type,
            endpoints=request.endpoints,
            dependencies=request.dependencies,
            auto_scale=request.auto_scale,
            min_replicas=request.min_replicas,
            max_replicas=request.max_replicas
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to register service")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Service registration error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to register service: {str(e)}"
        )


@router.get("/microservices-orchestrator/services", response_model=List[ServiceInfo])
async def microservices_orchestrator_list():
    """List all microservices"""
    try:
        services = microservices_orchestrator_service.list_services()
        return [ServiceInfo(**service) for service in services]
    except Exception as e:
        logger.error(f"Error listing services: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list services: {str(e)}"
        )


@router.post("/microservices-orchestrator/services/deploy")
async def microservices_orchestrator_deploy(request: DeployServiceRequest):
    """Deploy a microservice"""
    try:
        result = microservices_orchestrator_service.deploy_service(
            service_id=request.service_id,
            image=request.image,
            environment=request.environment,
            resources=request.resources
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to deploy service")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Service deployment error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to deploy service: {str(e)}"
        )


@router.post("/microservices-orchestrator/services/scale")
async def microservices_orchestrator_scale(request: ScaleServiceRequest):
    """Scale a microservice"""
    try:
        result = microservices_orchestrator_service.scale_service(
            service_id=request.service_id,
            replicas=request.replicas
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to scale service")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Service scaling error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to scale service: {str(e)}"
        )


@router.get("/microservices-orchestrator/services/{service_id}/health")
async def microservices_orchestrator_health(service_id: str):
    """Get service health status"""
    try:
        result = microservices_orchestrator_service.get_service_health(service_id)
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to get health")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Health check error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get health: {str(e)}"
        )


@router.get("/microservices-orchestrator/topology")
async def microservices_orchestrator_topology():
    """Get service topology/dependencies"""
    try:
        topology = microservices_orchestrator_service.get_service_topology()
        return {
            "status": "success",
            "topology": topology
        }
    except Exception as e:
        logger.error(f"Topology error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get topology: {str(e)}"
        )
