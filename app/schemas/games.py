"""
Games Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class CreateGameRequest(BaseModel):
    """Create game request schema"""
    game_name: str = Field(..., description="Game name")
    game_type: str = Field("2d", description="Game type: 2d, 2.5d")
    physics_enabled: bool = Field(True, description="Enable physics engine")
    sprites: Optional[List[Dict[str, Any]]] = Field(None, description="Sprite definitions")
    scenes: Optional[List[Dict[str, Any]]] = Field(None, description="Scene definitions")


class AddSpriteRequest(BaseModel):
    """Add sprite request schema"""
    game_id: str = Field(..., description="Game ID")
    sprite_name: str = Field(..., description="Sprite name")
    sprite_type: str = Field(..., description="Sprite type: player, enemy, collectible, obstacle")
    position: Dict[str, float] = Field(..., description="Sprite position")
    size: Dict[str, float] = Field(..., description="Sprite size")
    image_url: Optional[str] = Field(None, description="Sprite image URL")


class CreateAnimationRequest(BaseModel):
    """Create animation request schema"""
    game_id: str = Field(..., description="Game ID")
    animation_name: str = Field(..., description="Animation name")
    frames: List[Dict[str, Any]] = Field(..., description="Animation frames")
    duration: float = Field(..., description="Animation duration in seconds")
    loop: bool = Field(True, description="Whether animation loops")


class GameInfo(BaseModel):
    """Game information schema"""
    game_id: str
    game_name: str
    game_type: str
    physics_enabled: bool
    sprite_count: int
    scene_count: int
    animation_count: int
    created_at: str


class CreateVRExperienceRequest(BaseModel):
    """Create VR experience request schema"""
    experience_name: str = Field(..., description="Experience name")
    template: str = Field("gallery", description="Template: gallery, tour, simulation, game")
    environment: Optional[Dict[str, Any]] = Field(None, description="Environment configuration")
    objects: Optional[List[Dict[str, Any]]] = Field(None, description="3D objects")
    interactions: Optional[List[Dict[str, Any]]] = Field(None, description="Interactions")


class AddObjectRequest(BaseModel):
    """Add object request schema"""
    experience_id: str = Field(..., description="Experience ID")
    object_name: str = Field(..., description="Object name")
    object_type: str = Field(..., description="Object type: mesh, light, camera, audio")
    position: Dict[str, float] = Field(..., description="Object position")
    rotation: Optional[Dict[str, float]] = Field(None, description="Object rotation")
    scale: Optional[Dict[str, float]] = Field(None, description="Object scale")
    model_url: Optional[str] = Field(None, description="3D model URL")


class AddInteractionRequest(BaseModel):
    """Add interaction request schema"""
    experience_id: str = Field(..., description="Experience ID")
    interaction_type: str = Field(..., description="Interaction type: click, gaze, proximity, gesture")
    trigger_object: str = Field(..., description="Object that triggers interaction")
    action: Dict[str, Any] = Field(..., description="Action to perform")


class VRExperienceInfo(BaseModel):
    """VR experience information schema"""
    experience_id: str
    experience_name: str
    template: str
    object_count: int
    interaction_count: int
    created_at: str

