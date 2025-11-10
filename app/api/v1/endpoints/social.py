"""
Social Networks endpoints
"""
from fastapi import APIRouter, HTTPException
from typing import Optional, List, Dict, Any
from app.schemas.social import (
    CreateUserRequest,
    CreatePostRequest,
    SendMessageRequest,
    FollowUserRequest,
    CreateCommunityRequest,
    CreateForumRequest,
    CreateTopicRequest,
    CreateEventRequest,
    ModerateContentRequest,
    CommunityInfo
)
from app.services.social_connect import SocialConnectService
from app.services.community_hub import CommunityHubService
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize services
social_connect_service = SocialConnectService()
community_hub_service = CommunityHubService()


# Social Connect
@router.post("/social-connect/users/create")
async def social_connect_create_user(request: CreateUserRequest):
    """
    Social Connect - Create a new user
    
    Create users with:
    - Profile information
    - Friend system
    - Follow system
    """
    try:
        result = social_connect_service.create_user(
            username=request.username,
            email=request.email,
            profile=request.profile
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create user")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"User creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create user: {str(e)}"
        )


@router.post("/social-connect/posts/create")
async def social_connect_create_post(request: CreatePostRequest):
    """
    Social Connect - Create a post
    
    Create posts with:
    - Text content
    - Media attachments
    - Likes and comments
    - Sharing
    """
    try:
        result = social_connect_service.create_post(
            user_id=request.user_id,
            content=request.content,
            media=request.media
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create post")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Post creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create post: {str(e)}"
        )


@router.get("/social-connect/feed")
async def social_connect_feed(user_id: str, limit: int = 20):
    """Get user feed with posts from user and following"""
    try:
        feed = social_connect_service.get_feed(user_id, limit)
        return {
            "status": "success",
            "feed": feed,
            "count": len(feed)
        }
    except Exception as e:
        logger.error(f"Error getting feed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get feed: {str(e)}"
        )


@router.post("/social-connect/messages/send")
async def social_connect_send_message(request: SendMessageRequest):
    """
    Social Connect - Send a message
    
    Send messages with:
    - Direct messaging
    - Notifications
    - Read status
    """
    try:
        result = social_connect_service.send_message(
            from_user_id=request.from_user_id,
            to_user_id=request.to_user_id,
            message=request.message
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to send message")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Message sending error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to send message: {str(e)}"
        )


@router.get("/social-connect/notifications/{user_id}")
async def social_connect_get_notifications(user_id: str, unread_only: bool = False):
    """Get user notifications"""
    try:
        notifications = social_connect_service.get_notifications(user_id, unread_only)
        return {
            "status": "success",
            "notifications": notifications,
            "count": len(notifications)
        }
    except Exception as e:
        logger.error(f"Error getting notifications: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get notifications: {str(e)}"
        )


@router.post("/social-connect/follow")
async def social_connect_follow(request: FollowUserRequest):
    """Follow a user"""
    try:
        result = social_connect_service.follow_user(
            user_id=request.user_id,
            follow_user_id=request.follow_user_id
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to follow user")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Follow error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to follow user: {str(e)}"
        )


# Community Hub
@router.post("/community-hub/create")
async def community_hub_create(request: CreateCommunityRequest):
    """
    Community Hub - Create a community
    
    Create communities with:
    - Forums
    - Events
    - Moderation
    - Rules
    """
    try:
        result = community_hub_service.create_community(
            name=request.name,
            description=request.description,
            creator_id=request.creator_id,
            rules=request.rules
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create community")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Community creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create community: {str(e)}"
        )


@router.get("/community-hub/communities", response_model=List[CommunityInfo])
async def community_hub_list():
    """List all communities"""
    try:
        communities = community_hub_service.list_communities()
        return [CommunityInfo(**comm) for comm in communities]
    except Exception as e:
        logger.error(f"Error listing communities: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list communities: {str(e)}"
        )


@router.post("/community-hub/forums/create")
async def community_hub_create_forum(request: CreateForumRequest):
    """Create a forum in a community"""
    try:
        result = community_hub_service.create_forum(
            community_id=request.community_id,
            forum_name=request.forum_name,
            description=request.description,
            creator_id=request.creator_id
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create forum")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Forum creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create forum: {str(e)}"
        )


@router.post("/community-hub/topics/create")
async def community_hub_create_topic(request: CreateTopicRequest):
    """Create a topic in a forum"""
    try:
        result = community_hub_service.create_topic(
            forum_id=request.forum_id,
            topic_title=request.topic_title,
            content=request.content,
            author_id=request.author_id
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create topic")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Topic creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create topic: {str(e)}"
        )


@router.post("/community-hub/events/create")
async def community_hub_create_event(request: CreateEventRequest):
    """Create an event in a community"""
    try:
        result = community_hub_service.create_event(
            community_id=request.community_id,
            event_name=request.event_name,
            description=request.description,
            event_date=request.event_date,
            location=request.location,
            creator_id=request.creator_id
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create event")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Event creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create event: {str(e)}"
        )


@router.post("/community-hub/join")
async def community_hub_join(community_id: str, user_id: str):
    """Join a community"""
    try:
        result = community_hub_service.join_community(community_id, user_id)
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to join community")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Join error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to join community: {str(e)}"
        )


@router.post("/community-hub/moderate")
async def community_hub_moderate(request: ModerateContentRequest):
    """Moderate content in a community"""
    try:
        result = community_hub_service.moderate_content(
            community_id=request.community_id,
            moderator_id=request.moderator_id,
            content_id=request.content_id,
            action=request.action,
            reason=request.reason
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to moderate content")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Moderation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to moderate content: {str(e)}"
        )
