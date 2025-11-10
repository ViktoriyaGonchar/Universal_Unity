"""
Frontend & UI endpoints
"""
from fastapi import APIRouter, HTTPException
from typing import Optional, Dict, Any, List
from app.schemas.component_library import (
    CreateComponentRequest,
    ComponentInfo,
    ComponentResponse
)
from app.services.component_library import ComponentLibraryService
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize service
component_library_service = ComponentLibraryService()


# ComponentLibrary
@router.post("/component-library/create", response_model=ComponentResponse)
async def component_library_create(request: CreateComponentRequest):
    """
    ComponentLibrary - Create a React component
    
    Generate React component code with:
    - Pre-built templates for common components
    - Full customization support
    - Theme support
    - Accessible by default
    """
    try:
        result = component_library_service.create_component(
            component_type=request.component_type,
            props=request.props,
            theme=request.theme,
            custom_code=request.custom_code
        )
        
        if result.get("success"):
            return ComponentResponse(**result)
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create component")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Component creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create component: {str(e)}"
        )


@router.get("/component-library/components", response_model=List[ComponentInfo])
async def component_library_list():
    """List all available component types with descriptions and props"""
    try:
        components = component_library_service.list_components()
        return [ComponentInfo(**comp) for comp in components]
    except Exception as e:
        logger.error(f"Error listing components: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list components: {str(e)}"
        )


# DataDashboard Maker
from app.schemas.dashboard_maker import (
    CreateDashboardRequest,
    DashboardInfo,
    DashboardResponse,
    WidgetConfig
)
from app.services.dashboard_maker import DashboardMakerService

# Initialize service
dashboard_maker_service = DashboardMakerService()


@router.post("/dashboard-maker/create", response_model=DashboardResponse)
async def dashboard_maker_create(request: CreateDashboardRequest):
    """
    DataDashboard Maker - Create an interactive dashboard
    
    Create dashboards with:
    - Multiple widget types (charts, tables, metrics)
    - Custom layouts
    - Data source integration
    - Interactive visualizations
    """
    try:
        # Convert Pydantic models to dict
        widgets = [widget.model_dump() for widget in request.widgets]
        
        result = dashboard_maker_service.create_dashboard(
            name=request.name,
            widgets=widgets,
            data_source=request.data_source,
            layout=request.layout
        )
        
        if result.get("success"):
            return DashboardResponse(**result)
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create dashboard")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Dashboard creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create dashboard: {str(e)}"
        )


@router.get("/dashboard-maker/dashboards", response_model=List[DashboardInfo])
async def dashboard_maker_list():
    """List all dashboards"""
    try:
        dashboards = dashboard_maker_service.list_dashboards()
        return [DashboardInfo(**dashboard) for dashboard in dashboards]
    except Exception as e:
        logger.error(f"Error listing dashboards: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list dashboards: {str(e)}"
        )


@router.get("/dashboard-maker/dashboards/{dashboard_id}")
async def dashboard_maker_get(dashboard_id: str):
    """Get dashboard configuration"""
    try:
        dashboard = dashboard_maker_service.get_dashboard(dashboard_id)
        if dashboard:
            return {
                "status": "success",
                "dashboard": dashboard
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Dashboard '{dashboard_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting dashboard: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get dashboard: {str(e)}"
        )


@router.get("/dashboard-maker/widget-types")
async def dashboard_maker_widget_types():
    """Get available widget types"""
    try:
        widget_types = dashboard_maker_service.get_widget_types()
        return {
            "status": "success",
            "widget_types": widget_types,
            "count": len(widget_types)
        }
    except Exception as e:
        logger.error(f"Error getting widget types: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get widget types: {str(e)}"
        )


# AdminPanel Builder
from app.schemas.admin_panel import (
    CreateAdminPanelRequest,
    PanelInfo,
    PanelResponse,
    ModelDefinition,
    ModelField
)
from app.services.admin_panel import AdminPanelService

# Initialize service
admin_panel_service = AdminPanelService()


@router.post("/admin-panel/create", response_model=PanelResponse)
async def admin_panel_create(request: CreateAdminPanelRequest):
    """
    AdminPanel Builder - Create an admin panel
    
    Create admin panels with:
    - Auto-generated CRUD interfaces
    - Model-based configuration
    - Permission management
    - Ready-to-use admin UI
    """
    try:
        # Convert Pydantic models to dict
        models = [model.model_dump() for model in request.models]
        
        result = admin_panel_service.create_panel(
            name=request.name,
            models=models,
            permissions=request.permissions
        )
        
        if result.get("success"):
            return PanelResponse(**result)
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create admin panel")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Admin panel creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create admin panel: {str(e)}"
        )


@router.get("/admin-panel/panels", response_model=List[PanelInfo])
async def admin_panel_list():
    """List all admin panels"""
    try:
        panels = admin_panel_service.list_panels()
        return [PanelInfo(**panel) for panel in panels]
    except Exception as e:
        logger.error(f"Error listing panels: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list panels: {str(e)}"
        )


@router.get("/admin-panel/panels/{panel_id}")
async def admin_panel_get(panel_id: str):
    """Get admin panel configuration"""
    try:
        panel = admin_panel_service.get_panel(panel_id)
        if panel:
            return {
                "status": "success",
                "panel": panel
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Panel '{panel_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting panel: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get panel: {str(e)}"
        )

