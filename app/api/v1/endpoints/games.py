"""
Games endpoints
"""
from fastapi import APIRouter, HTTPException
from typing import Optional, Dict, Any, List
from app.schemas.games import (
    CreateGameRequest,
    AddSpriteRequest,
    CreateAnimationRequest,
    GameInfo,
    CreateVRExperienceRequest,
    AddObjectRequest,
    AddInteractionRequest,
    VRExperienceInfo
)
from app.services.game_engine import GameEngineService
from app.services.vr_builder import VRBuilderService
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize services
game_engine_service = GameEngineService()
vr_builder_service = VRBuilderService()


# Game Engine Lite
@router.post("/game-engine/create")
async def game_engine_create(request: CreateGameRequest):
    """
    Game Engine Lite - Create a 2D game
    
    Create games with:
    - Physics engine
    - Sprite management
    - Animation system
    - Scene management
    """
    try:
        result = game_engine_service.create_game(
            game_name=request.game_name,
            game_type=request.game_type,
            physics_enabled=request.physics_enabled,
            sprites=request.sprites,
            scenes=request.scenes
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create game")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Game creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create game: {str(e)}"
        )


@router.get("/game-engine/games", response_model=List[GameInfo])
async def game_engine_list():
    """List all games"""
    try:
        games = game_engine_service.list_games()
        return [GameInfo(**game) for game in games]
    except Exception as e:
        logger.error(f"Error listing games: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list games: {str(e)}"
        )


@router.get("/game-engine/games/{game_id}")
async def game_engine_get_game(game_id: str):
    """Get game information"""
    try:
        game = game_engine_service.get_game(game_id)
        if game:
            return {
                "status": "success",
                "game": game
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Game '{game_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting game: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get game: {str(e)}"
        )


@router.post("/game-engine/sprites/add")
async def game_engine_add_sprite(request: AddSpriteRequest):
    """Add sprite to game"""
    try:
        result = game_engine_service.add_sprite(
            game_id=request.game_id,
            sprite_name=request.sprite_name,
            sprite_type=request.sprite_type,
            position=request.position,
            size=request.size,
            image_url=request.image_url
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to add sprite")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Sprite addition error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to add sprite: {str(e)}"
        )


@router.post("/game-engine/animations/create")
async def game_engine_create_animation(request: CreateAnimationRequest):
    """Create animation"""
    try:
        result = game_engine_service.create_animation(
            game_id=request.game_id,
            animation_name=request.animation_name,
            frames=request.frames,
            duration=request.duration,
            loop=request.loop
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create animation")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Animation creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create animation: {str(e)}"
        )


@router.get("/game-engine/games/{game_id}/code")
async def game_engine_get_code(game_id: str):
    """Get generated game code"""
    try:
        code = game_engine_service.generate_game_code(game_id)
        if code:
            return {
                "status": "success",
                "code": code,
                "language": "javascript"
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Game '{game_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting code: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get code: {str(e)}"
        )


# VR Builder
@router.post("/vr-builder/create")
async def vr_builder_create(request: CreateVRExperienceRequest):
    """
    VR Builder - Create a VR experience
    
    Create VR experiences with:
    - Ready-to-use templates
    - 3D object management
    - Interaction system
    - Environment configuration
    """
    try:
        result = vr_builder_service.create_experience(
            experience_name=request.experience_name,
            template=request.template,
            environment=request.environment,
            objects=request.objects,
            interactions=request.interactions
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create VR experience")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"VR experience creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create VR experience: {str(e)}"
        )


@router.get("/vr-builder/experiences", response_model=List[VRExperienceInfo])
async def vr_builder_list():
    """List all VR experiences"""
    try:
        experiences = vr_builder_service.list_experiences()
        return [VRExperienceInfo(**exp) for exp in experiences]
    except Exception as e:
        logger.error(f"Error listing experiences: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list experiences: {str(e)}"
        )


@router.get("/vr-builder/experiences/{experience_id}")
async def vr_builder_get_experience(experience_id: str):
    """Get VR experience information"""
    try:
        experience = vr_builder_service.get_experience(experience_id)
        if experience:
            return {
                "status": "success",
                "experience": experience
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Experience '{experience_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting experience: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get experience: {str(e)}"
        )


@router.post("/vr-builder/objects/add")
async def vr_builder_add_object(request: AddObjectRequest):
    """Add 3D object to VR experience"""
    try:
        result = vr_builder_service.add_object(
            experience_id=request.experience_id,
            object_name=request.object_name,
            object_type=request.object_type,
            position=request.position,
            rotation=request.rotation,
            scale=request.scale,
            model_url=request.model_url
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to add object")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Object addition error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to add object: {str(e)}"
        )


@router.post("/vr-builder/interactions/add")
async def vr_builder_add_interaction(request: AddInteractionRequest):
    """Add interaction to VR experience"""
    try:
        result = vr_builder_service.add_interaction(
            experience_id=request.experience_id,
            interaction_type=request.interaction_type,
            trigger_object=request.trigger_object,
            action=request.action
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to add interaction")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Interaction addition error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to add interaction: {str(e)}"
        )


@router.get("/vr-builder/templates")
async def vr_builder_templates():
    """Get available VR templates"""
    try:
        templates = vr_builder_service.get_templates()
        return {
            "status": "success",
            "templates": templates,
            "count": len(templates)
        }
    except Exception as e:
        logger.error(f"Error getting templates: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get templates: {str(e)}"
        )


@router.get("/vr-builder/experiences/{experience_id}/code")
async def vr_builder_get_code(experience_id: str):
    """Get generated VR experience code"""
    try:
        code = vr_builder_service.generate_vr_code(experience_id)
        if code:
            return {
                "status": "success",
                "code": code,
                "language": "javascript"
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Experience '{experience_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting code: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get code: {str(e)}"
        )
