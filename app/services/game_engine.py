"""
Game Engine Lite service - Simplified game engine for 2D games with physics and animations
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings


class GameEngineService:
    """Service for game engine"""
    
    def __init__(self):
        self.games_dir = Path(settings.UPLOAD_DIR) / "game_engine"
        self.games_dir.mkdir(parents=True, exist_ok=True)
        self.games_file = self.games_dir / "games.json"
        self._games = self._load_games()
    
    def _load_games(self) -> Dict[str, Any]:
        """Load games from file"""
        if self.games_file.exists():
            try:
                with open(self.games_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_games(self):
        """Save games to file"""
        try:
            with open(self.games_file, 'w', encoding='utf-8') as f:
                json.dump(self._games, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving games: {e}")
    
    def create_game(
        self,
        game_name: str,
        game_type: str = "2d",
        physics_enabled: bool = True,
        sprites: Optional[List[Dict[str, Any]]] = None,
        scenes: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Create a game
        
        Args:
            game_name: Game name
            game_type: Game type (2d, 2.5d)
            physics_enabled: Enable physics engine
            sprites: Optional sprite definitions
            scenes: Optional scene definitions
        
        Returns:
            Dictionary with game creation result
        """
        try:
            game_id = f"game_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            game_data = {
                "game_id": game_id,
                "game_name": game_name,
                "game_type": game_type,
                "physics_enabled": physics_enabled,
                "physics_config": {
                    "gravity": {"x": 0, "y": 9.8},
                    "friction": 0.1,
                    "restitution": 0.3
                } if physics_enabled else None,
                "sprites": sprites or [],
                "scenes": scenes or [{"scene_id": "main", "scene_name": "Main Scene"}],
                "animations": [],
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
            
            self._games[game_id] = game_data
            self._save_games()
            
            return {
                "success": True,
                "message": f"Game '{game_name}' created successfully",
                "game_id": game_id,
                "game": game_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def add_sprite(
        self,
        game_id: str,
        sprite_name: str,
        sprite_type: str,
        position: Dict[str, float],
        size: Dict[str, float],
        image_url: Optional[str] = None
    ) -> Dict[str, Any]:
        """Add sprite to game"""
        try:
            game = self._games.get(game_id)
            if not game:
                return {
                    "success": False,
                    "error": f"Game '{game_id}' not found"
                }
            
            sprite_id = f"sprite_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            sprite_data = {
                "sprite_id": sprite_id,
                "sprite_name": sprite_name,
                "sprite_type": sprite_type,  # player, enemy, collectible, obstacle
                "position": position,
                "size": size,
                "image_url": image_url,
                "velocity": {"x": 0, "y": 0},
                "rotation": 0,
                "created_at": datetime.now().isoformat()
            }
            
            game["sprites"].append(sprite_data)
            game["updated_at"] = datetime.now().isoformat()
            self._save_games()
            
            return {
                "success": True,
                "message": "Sprite added successfully",
                "sprite_id": sprite_id,
                "sprite": sprite_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def create_animation(
        self,
        game_id: str,
        animation_name: str,
        frames: List[Dict[str, Any]],
        duration: float,
        loop: bool = True
    ) -> Dict[str, Any]:
        """Create animation"""
        try:
            game = self._games.get(game_id)
            if not game:
                return {
                    "success": False,
                    "error": f"Game '{game_id}' not found"
                }
            
            animation_id = f"anim_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            animation_data = {
                "animation_id": animation_id,
                "animation_name": animation_name,
                "frames": frames,
                "duration": duration,
                "loop": loop,
                "created_at": datetime.now().isoformat()
            }
            
            game["animations"].append(animation_data)
            game["updated_at"] = datetime.now().isoformat()
            self._save_games()
            
            return {
                "success": True,
                "message": "Animation created successfully",
                "animation_id": animation_id,
                "animation": animation_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_game(self, game_id: str) -> Optional[Dict[str, Any]]:
        """Get game information"""
        return self._games.get(game_id)
    
    def list_games(self) -> List[Dict[str, Any]]:
        """List all games"""
        return [
            {
                "game_id": game["game_id"],
                "game_name": game.get("game_name", ""),
                "game_type": game.get("game_type", ""),
                "physics_enabled": game.get("physics_enabled", False),
                "sprite_count": len(game.get("sprites", [])),
                "scene_count": len(game.get("scenes", [])),
                "animation_count": len(game.get("animations", [])),
                "created_at": game.get("created_at", "")
            }
            for game in self._games.values()
        ]
    
    def generate_game_code(self, game_id: str) -> Optional[str]:
        """Generate game code"""
        game = self._games.get(game_id)
        if not game:
            return None
        
        # Generate simplified game code
        code = f"""// {game.get('game_name', 'Game')} - Generated by Game Engine Lite
const game = {{
    name: "{game.get('game_name', '')}",
    type: "{game.get('game_type', '2d')}",
    physics: {json.dumps(game.get('physics_config', {}))},
    sprites: {json.dumps(game.get('sprites', []))},
    scenes: {json.dumps(game.get('scenes', []))},
    animations: {json.dumps(game.get('animations', []))}
}};

// Game initialization
function initGame() {{
    // Initialize physics engine
    if (game.physics) {{
        // Setup physics
    }}
    
    // Load sprites
    game.sprites.forEach(sprite => {{
        // Load sprite
    }});
    
    // Start game loop
    gameLoop();
}}

function gameLoop() {{
    // Update physics
    // Update sprites
    // Render
    requestAnimationFrame(gameLoop);
}}

initGame();"""
        
        return code

