"""
DevOps & Infrastructure endpoints
"""
from fastapi import APIRouter, HTTPException
from typing import Optional, Dict, Any, List
from app.schemas.devops import (
    CreateClusterRequest,
    CreateDeploymentRequest,
    CreateServiceRequest,
    ClusterInfo,
    ClusterResponse,
    CreatePipelineRequest,
    PipelineInfo,
    PipelineResponse
)
from app.services.k8s_manager import K8sManagerService
from app.services.cicd_automator import CICDAutomatorService
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize services
k8s_manager_service = K8sManagerService()
cicd_automator_service = CICDAutomatorService()


# K8s Manager
@router.post("/k8s-manager/clusters/create", response_model=ClusterResponse)
async def k8s_manager_create_cluster(request: CreateClusterRequest):
    """
    K8s Manager - Create a Kubernetes cluster configuration
    
    Create cluster configurations with:
    - Cluster setup
    - Namespace management
    - Configuration files
    """
    try:
        result = k8s_manager_service.create_cluster(
            cluster_name=request.cluster_name,
            config=request.config,
            namespace=request.namespace
        )
        
        if result.get("success"):
            return ClusterResponse(**result)
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create cluster")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"K8s cluster creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create cluster: {str(e)}"
        )


@router.get("/k8s-manager/clusters", response_model=List[ClusterInfo])
async def k8s_manager_clusters():
    """List all Kubernetes clusters"""
    try:
        clusters = k8s_manager_service.list_clusters()
        return [ClusterInfo(**cluster) for cluster in clusters]
    except Exception as e:
        logger.error(f"Error listing clusters: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list clusters: {str(e)}"
        )


@router.get("/k8s-manager/clusters/{cluster_id}")
async def k8s_manager_get_cluster(cluster_id: str):
    """Get cluster configuration"""
    try:
        cluster = k8s_manager_service.get_cluster(cluster_id)
        if cluster:
            return {
                "status": "success",
                "cluster": cluster
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Cluster '{cluster_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting cluster: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get cluster: {str(e)}"
        )


@router.post("/k8s-manager/deployments/create")
async def k8s_manager_create_deployment(request: CreateDeploymentRequest):
    """Create a Kubernetes deployment"""
    try:
        result = k8s_manager_service.create_deployment(
            cluster_id=request.cluster_id,
            deployment_name=request.deployment_name,
            image=request.image,
            replicas=request.replicas,
            ports=request.ports
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create deployment")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Deployment creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create deployment: {str(e)}"
        )


@router.post("/k8s-manager/services/create")
async def k8s_manager_create_service(request: CreateServiceRequest):
    """Create a Kubernetes service"""
    try:
        result = k8s_manager_service.create_service(
            cluster_id=request.cluster_id,
            service_name=request.service_name,
            selector=request.selector,
            ports=request.ports,
            service_type=request.service_type
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create service")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Service creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create service: {str(e)}"
        )


# CI/CD Automator
@router.post("/cicd-automator/create", response_model=PipelineResponse)
async def cicd_automator_create(request: CreatePipelineRequest):
    """
    CI/CD Automator - Create a CI/CD pipeline
    
    Create pipelines for:
    - GitHub Actions
    - GitLab CI
    - Jenkins
    - Custom configurations
    """
    try:
        result = cicd_automator_service.create_pipeline(
            pipeline_name=request.pipeline_name,
            framework=request.framework,
            config=request.config
        )
        
        if result.get("success"):
            return PipelineResponse(**result)
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create pipeline")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"CI/CD pipeline creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create pipeline: {str(e)}"
        )


@router.get("/cicd-automator/pipelines", response_model=List[PipelineInfo])
async def cicd_automator_pipelines():
    """List all CI/CD pipelines"""
    try:
        pipelines = cicd_automator_service.list_pipelines()
        return [PipelineInfo(**pipeline) for pipeline in pipelines]
    except Exception as e:
        logger.error(f"Error listing pipelines: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list pipelines: {str(e)}"
        )


@router.get("/cicd-automator/pipelines/{pipeline_id}")
async def cicd_automator_get_pipeline(pipeline_id: str):
    """Get pipeline configuration"""
    try:
        pipeline = cicd_automator_service.get_pipeline(pipeline_id)
        if pipeline:
            return {
                "status": "success",
                "pipeline": pipeline
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Pipeline '{pipeline_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting pipeline: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get pipeline: {str(e)}"
        )


@router.get("/cicd-automator/frameworks")
async def cicd_automator_frameworks():
    """Get available CI/CD frameworks"""
    try:
        frameworks = cicd_automator_service.get_available_frameworks()
        return {
            "status": "success",
            "frameworks": frameworks,
            "count": len(frameworks)
        }
    except Exception as e:
        logger.error(f"Error getting frameworks: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get frameworks: {str(e)}"
        )

