"""
Media & Content endpoints
"""
from fastapi import APIRouter, HTTPException, UploadFile, File
from typing import Optional, Dict, Any, List
from app.schemas.media import (
    CreateStreamRequest,
    UploadVideoRequest,
    StreamInfo,
    VideoInfo,
    CreateContentRequest,
    AddBlockRequest,
    UpdateSEORequest,
    ContentInfo
)
from app.services.video_streamer import VideoStreamerService
from app.services.content_cms import ContentCMSService
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize services
video_streamer_service = VideoStreamerService()
content_cms_service = ContentCMSService()


# Video Streamer
@router.post("/video-streamer/create-stream")
async def video_streamer_create_stream(request: CreateStreamRequest):
    """
    Video Streamer - Create a video stream
    
    Create streams with:
    - Live or on-demand streaming
    - Adaptive bitrate support
    - Interactive elements
    - Multiple quality options
    """
    try:
        result = video_streamer_service.create_stream(
            stream_title=request.stream_title,
            description=request.description,
            stream_type=request.stream_type,
            adaptive_bitrate=request.adaptive_bitrate,
            interactive_elements=request.interactive_elements
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create stream")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Stream creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create stream: {str(e)}"
        )


@router.post("/video-streamer/upload")
async def video_streamer_upload(request: UploadVideoRequest):
    """Upload a video for on-demand streaming"""
    try:
        result = video_streamer_service.upload_video(
            video_title=request.video_title,
            description=request.description,
            file_path=request.file_path,
            adaptive_bitrate=request.adaptive_bitrate
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to upload video")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Video upload error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to upload video: {str(e)}"
        )


@router.get("/video-streamer/streams", response_model=List[StreamInfo])
async def video_streamer_list(stream_type: Optional[str] = None):
    """List all video streams"""
    try:
        streams = video_streamer_service.list_streams(stream_type=stream_type)
        return [StreamInfo(**stream) for stream in streams]
    except Exception as e:
        logger.error(f"Error listing streams: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list streams: {str(e)}"
        )


@router.get("/video-streamer/streams/{stream_id}")
async def video_streamer_get_stream(stream_id: str):
    """Get stream information"""
    try:
        stream = video_streamer_service.get_stream(stream_id)
        if stream:
            return {
                "status": "success",
                "stream": stream
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Stream '{stream_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting stream: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get stream: {str(e)}"
        )


@router.post("/video-streamer/streams/{stream_id}/start")
async def video_streamer_start_stream(stream_id: str):
    """Start a live stream"""
    try:
        result = video_streamer_service.start_stream(stream_id)
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to start stream")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Stream start error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to start stream: {str(e)}"
        )


@router.post("/video-streamer/streams/{stream_id}/stop")
async def video_streamer_stop_stream(stream_id: str):
    """Stop a live stream"""
    try:
        result = video_streamer_service.stop_stream(stream_id)
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to stop stream")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Stream stop error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to stop stream: {str(e)}"
        )


@router.get("/video-streamer/videos", response_model=List[VideoInfo])
async def video_streamer_list_videos():
    """List all videos"""
    try:
        videos = video_streamer_service.list_videos()
        return [VideoInfo(**video) for video in videos]
    except Exception as e:
        logger.error(f"Error listing videos: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list videos: {str(e)}"
        )


# Content CMS
@router.post("/content-cms/create")
async def content_cms_create(request: CreateContentRequest):
    """
    Content CMS - Create content
    
    Create content with:
    - Block-based editor
    - SEO optimization
    - Multiple content types
    - Draft/published status
    """
    try:
        result = content_cms_service.create_content(
            title=request.title,
            content_type=request.content_type,
            blocks=request.blocks,
            seo=request.seo,
            author=request.author
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create content")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Content creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create content: {str(e)}"
        )


@router.get("/content-cms/content", response_model=List[ContentInfo])
async def content_cms_list(
    content_type: Optional[str] = None,
    status: Optional[str] = None
):
    """List all content with optional filters"""
    try:
        content = content_cms_service.list_content(
            content_type=content_type,
            status=status
        )
        return [ContentInfo(**item) for item in content]
    except Exception as e:
        logger.error(f"Error listing content: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list content: {str(e)}"
        )


@router.get("/content-cms/content/{content_id}")
async def content_cms_get_content(content_id: str):
    """Get content by ID"""
    try:
        content = content_cms_service.get_content(content_id)
        if content:
            return {
                "status": "success",
                "content": content
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Content '{content_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting content: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get content: {str(e)}"
        )


@router.get("/content-cms/content/slug/{slug}")
async def content_cms_get_content_by_slug(slug: str):
    """Get content by slug"""
    try:
        content = content_cms_service.get_content_by_slug(slug)
        if content:
            return {
                "status": "success",
                "content": content
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Content with slug '{slug}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting content: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get content: {str(e)}"
        )


@router.post("/content-cms/blocks/add")
async def content_cms_add_block(request: AddBlockRequest):
    """Add block to content"""
    try:
        result = content_cms_service.add_block(
            content_id=request.content_id,
            block_type=request.block_type,
            block_data=request.block_data,
            position=request.position
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to add block")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Block addition error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to add block: {str(e)}"
        )


@router.post("/content-cms/seo/update")
async def content_cms_update_seo(request: UpdateSEORequest):
    """Update SEO metadata"""
    try:
        result = content_cms_service.update_seo(
            content_id=request.content_id,
            seo_data=request.seo_data
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to update SEO")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"SEO update error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update SEO: {str(e)}"
        )


@router.post("/content-cms/content/{content_id}/publish")
async def content_cms_publish_content(content_id: str):
    """Publish content"""
    try:
        result = content_cms_service.publish_content(content_id)
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to publish content")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Content publish error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to publish content: {str(e)}"
        )


@router.get("/content-cms/blocks")
async def content_cms_blocks():
    """Get available content blocks"""
    try:
        block_types = content_cms_service.get_block_types()
        return {
            "status": "success",
            "blocks": block_types,
            "count": len(block_types)
        }
    except Exception as e:
        logger.error(f"Error getting blocks: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get blocks: {str(e)}"
        )
