"""
Analytics endpoints
"""
from fastapi import APIRouter, HTTPException
from typing import Optional, Dict, Any, List
from app.schemas.analytics import (
    RegisterSiteRequest,
    TrackEventRequest,
    GetHeatmapRequest,
    CreateABTestRequest,
    SiteInfo,
    ABTestInfo
)
from app.services.analytics_pro import AnalyticsProService
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize service
analytics_pro_service = AnalyticsProService()


# Analytics Pro
@router.post("/analytics-pro/sites/register")
async def analytics_pro_register_site(request: RegisterSiteRequest):
    """
    Analytics Pro - Register a website for analytics
    
    Register sites with:
    - Tracking code generation
    - Event tracking
    - Dashboard access
    """
    try:
        result = analytics_pro_service.register_site(
            site_name=request.site_name,
            site_url=request.site_url,
            description=request.description
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to register site")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Site registration error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to register site: {str(e)}"
        )


@router.get("/analytics-pro/sites", response_model=List[SiteInfo])
async def analytics_pro_list_sites():
    """List all registered sites"""
    try:
        sites = analytics_pro_service.list_sites()
        return [SiteInfo(**site) for site in sites]
    except Exception as e:
        logger.error(f"Error listing sites: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list sites: {str(e)}"
        )


@router.post("/analytics-pro/track")
async def analytics_pro_track(request: TrackEventRequest):
    """
    Analytics Pro - Track an analytics event
    
    Track events:
    - Pageviews
    - Clicks
    - Scrolls
    - Conversions
    """
    try:
        result = analytics_pro_service.track_event(
            site_id=request.site_id,
            event_type=request.event_type,
            event_data=request.event_data
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to track event")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Event tracking error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to track event: {str(e)}"
        )


@router.get("/analytics-pro/dashboard")
async def analytics_pro_dashboard(
    site_id: str,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None
):
    """Get analytics dashboard data"""
    try:
        result = analytics_pro_service.get_analytics_dashboard(
            site_id=site_id,
            date_from=date_from,
            date_to=date_to
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to get dashboard")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Dashboard error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get dashboard: {str(e)}"
        )


@router.post("/analytics-pro/heatmap")
async def analytics_pro_heatmap(request: GetHeatmapRequest):
    """Generate heatmap for a page"""
    try:
        result = analytics_pro_service.get_heatmap_data(
            site_id=request.site_id,
            page_url=request.page_url,
            date_from=request.date_from,
            date_to=request.date_to
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to get heatmap")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Heatmap error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get heatmap: {str(e)}"
        )


@router.post("/analytics-pro/ab-test")
async def analytics_pro_ab_test(request: CreateABTestRequest):
    """Create an A/B test"""
    try:
        result = analytics_pro_service.create_ab_test(
            site_id=request.site_id,
            test_name=request.test_name,
            variants=request.variants,
            traffic_split=request.traffic_split
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create A/B test")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"A/B test creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create A/B test: {str(e)}"
        )
