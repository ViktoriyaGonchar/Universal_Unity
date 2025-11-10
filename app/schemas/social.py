"""
Social Networks Pydantic schemas
"""
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, Dict, Any, List


class CreateUserRequest(BaseModel):
    """Create user request schema"""
    username: str = Field(..., description="Username")
    email: EmailStr = Field(..., description="Email address")
    profile: Optional[Dict[str, Any]] = Field(None, description="User profile")


class CreatePostRequest(BaseModel):
    """Create post request schema"""
    user_id: str = Field(..., description="User ID")
    content: str = Field(..., description="Post content")
    media: Optional[List[str]] = Field(None, description="Media URLs")


class SendMessageRequest(BaseModel):
    """Send message request schema"""
    from_user_id: str = Field(..., description="From user ID")
    to_user_id: str = Field(..., description="To user ID")
    message: str = Field(..., description="Message content")


class FollowUserRequest(BaseModel):
    """Follow user request schema"""
    user_id: str = Field(..., description="User ID")
    follow_user_id: str = Field(..., description="User ID to follow")


class CreateCommunityRequest(BaseModel):
    """Create community request schema"""
    name: str = Field(..., description="Community name")
    description: str = Field(..., description="Community description")
    creator_id: str = Field(..., description="Creator user ID")
    rules: Optional[List[str]] = Field(None, description="Community rules")


class CreateForumRequest(BaseModel):
    """Create forum request schema"""
    community_id: str = Field(..., description="Community ID")
    forum_name: str = Field(..., description="Forum name")
    description: str = Field(..., description="Forum description")
    creator_id: str = Field(..., description="Creator user ID")


class CreateTopicRequest(BaseModel):
    """Create topic request schema"""
    forum_id: str = Field(..., description="Forum ID")
    topic_title: str = Field(..., description="Topic title")
    content: str = Field(..., description="Topic content")
    author_id: str = Field(..., description="Author user ID")


class CreateEventRequest(BaseModel):
    """Create event request schema"""
    community_id: str = Field(..., description="Community ID")
    event_name: str = Field(..., description="Event name")
    description: str = Field(..., description="Event description")
    event_date: str = Field(..., description="Event date (ISO format)")
    location: Optional[str] = Field(None, description="Event location")
    creator_id: Optional[str] = Field(None, description="Creator user ID")


class ModerateContentRequest(BaseModel):
    """Moderate content request schema"""
    community_id: str = Field(..., description="Community ID")
    moderator_id: str = Field(..., description="Moderator user ID")
    content_id: str = Field(..., description="Content ID")
    action: str = Field(..., description="Action: delete, hide, approve")
    reason: Optional[str] = Field(None, description="Reason for moderation")


class CommunityInfo(BaseModel):
    """Community information schema"""
    community_id: str
    name: str
    description: str
    member_count: int
    forum_count: int
    event_count: int
    created_at: str

