"""
Mobile Development endpoints
"""
from fastapi import APIRouter, HTTPException
from typing import Optional, Dict, Any, List
from app.schemas.mobile import (
    CreateAppRequest,
    AppInfo,
    AppResponse,
    CreateRNComponentRequest,
    RNComponentInfo,
    RNComponentResponse
)
from app.services.crossplatform import CrossPlatformService
from app.services.reactnative_components import ReactNativeComponentsService
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize services
crossplatform_service = CrossPlatformService()
reactnative_components_service = ReactNativeComponentsService()


# CrossPlatform Builder
@router.post("/crossplatform/create", response_model=AppResponse)
async def crossplatform_create(request: CreateAppRequest):
    """
    CrossPlatform Builder - Create a cross-platform mobile app
    
    Create mobile apps with:
    - iOS support
    - Android support
    - Web support
    - Shared codebase
    - Native performance
    """
    try:
        result = crossplatform_service.create_app(
            app_name=request.app_name,
            platform=request.platform,
            features=request.features
        )
        
        if result.get("success"):
            return AppResponse(**result)
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create app")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Cross-platform app creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create app: {str(e)}"
        )


@router.get("/crossplatform/apps", response_model=List[AppInfo])
async def crossplatform_list():
    """List all cross-platform apps"""
    try:
        apps = crossplatform_service.list_apps()
        return [AppInfo(**app) for app in apps]
    except Exception as e:
        logger.error(f"Error listing apps: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list apps: {str(e)}"
        )


@router.get("/crossplatform/apps/{app_id}")
async def crossplatform_get_app(app_id: str):
    """Get app configuration"""
    try:
        app = crossplatform_service.get_app(app_id)
        if app:
            return {
                "status": "success",
                "app": app
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"App '{app_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting app: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get app: {str(e)}"
        )


# ReactNative Components
@router.post("/reactnative-components/create", response_model=RNComponentResponse)
async def reactnative_components_create(request: CreateRNComponentRequest):
    """
    ReactNative Components - Create a React Native component
    
    Generate React Native components with:
    - Pre-built templates
    - Custom props support
    - Style customization
    - Theme support
    - Animation ready
    """
    try:
        result = reactnative_components_service.create_component(
            component_type=request.component_type,
            props=request.props,
            style=request.style
        )
        
        if result.get("success"):
            return RNComponentResponse(**result)
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create component")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"React Native component creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create component: {str(e)}"
        )


@router.get("/reactnative-components/components", response_model=List[RNComponentInfo])
async def reactnative_components_list():
    """List all available React Native component types"""
    try:
        components = reactnative_components_service.list_components()
        return [RNComponentInfo(**comp) for comp in components]
    except Exception as e:
        logger.error(f"Error listing components: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list components: {str(e)}"
        )

