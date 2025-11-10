"""
Media & Content Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class CreateStreamRequest(BaseModel):
    """Create stream request schema"""
    stream_title: str = Field(..., description="Stream title")
    description: str = Field(..., description="Stream description")
    stream_type: str = Field("live", description="Stream type: live, vod")
    adaptive_bitrate: bool = Field(True, description="Enable adaptive bitrate")
    interactive_elements: Optional[List[Dict[str, Any]]] = Field(None, description="Interactive elements")


class UploadVideoRequest(BaseModel):
    """Upload video request schema"""
    video_title: str = Field(..., description="Video title")
    description: str = Field(..., description="Video description")
    file_path: str = Field(..., description="Video file path")
    adaptive_bitrate: bool = Field(True, description="Enable adaptive bitrate")


class StreamInfo(BaseModel):
    """Stream information schema"""
    stream_id: str
    stream_title: str
    stream_type: str
    status: str
    viewers: int
    created_at: str


class VideoInfo(BaseModel):
    """Video information schema"""
    video_id: str
    video_title: str
    status: str
    views: int
    created_at: str


class CreateContentRequest(BaseModel):
    """Create content request schema"""
    title: str = Field(..., description="Content title")
    content_type: str = Field("post", description="Content type: post, page, article")
    blocks: Optional[List[Dict[str, Any]]] = Field(None, description="Content blocks")
    seo: Optional[Dict[str, Any]] = Field(None, description="SEO metadata")
    author: Optional[str] = Field(None, description="Author name")


class AddBlockRequest(BaseModel):
    """Add block request schema"""
    content_id: str = Field(..., description="Content ID")
    block_type: str = Field(..., description="Block type: text, heading, image, video, etc.")
    block_data: Dict[str, Any] = Field(..., description="Block data")
    position: Optional[int] = Field(None, description="Position in content")


class UpdateSEORequest(BaseModel):
    """Update SEO request schema"""
    content_id: str = Field(..., description="Content ID")
    seo_data: Dict[str, Any] = Field(..., description="SEO data")


class ContentInfo(BaseModel):
    """Content information schema"""
    content_id: str
    title: str
    slug: str
    content_type: str
    status: str
    author: Optional[str]
    views: int
    published_at: Optional[str]
    created_at: str

