"""
VR Builder service - Tool for creating VR experiences without deep programming knowledge
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings


class VRBuilderService:
    """Service for VR experience building"""
    
    def __init__(self):
        self.vr_dir = Path(settings.UPLOAD_DIR) / "vr_builder"
        self.vr_dir.mkdir(parents=True, exist_ok=True)
        self.experiences_file = self.vr_dir / "experiences.json"
        self._experiences = self._load_experiences()
        self._templates = self._load_templates()
    
    def _load_experiences(self) -> Dict[str, Any]:
        """Load experiences from file"""
        if self.experiences_file.exists():
            try:
                with open(self.experiences_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_experiences(self):
        """Save experiences to file"""
        try:
            with open(self.experiences_file, 'w', encoding='utf-8') as f:
                json.dump(self._experiences, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving experiences: {e}")
    
    def _load_templates(self) -> Dict[str, Any]:
        """Load VR templates"""
        return {
            "gallery": {
                "name": "3D Gallery",
                "description": "Interactive 3D gallery experience",
                "components": ["camera", "objects", "lighting", "navigation"]
            },
            "tour": {
                "name": "Virtual Tour",
                "description": "360-degree virtual tour",
                "components": ["camera", "hotspots", "audio", "navigation"]
            },
            "simulation": {
                "name": "Simulation",
                "description": "Interactive simulation experience",
                "components": ["physics", "interactions", "objects", "ui"]
            },
            "game": {
                "name": "VR Game",
                "description": "Simple VR game experience",
                "components": ["player", "enemies", "collectibles", "scoring"]
            }
        }
    
    def create_experience(
        self,
        experience_name: str,
        template: str = "gallery",
        environment: Optional[Dict[str, Any]] = None,
        objects: Optional[List[Dict[str, Any]]] = None,
        interactions: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Create a VR experience
        
        Args:
            experience_name: Experience name
            template: Template type (gallery, tour, simulation, game)
            environment: Optional environment configuration
            objects: Optional 3D objects
            interactions: Optional interaction definitions
        
        Returns:
            Dictionary with experience creation result
        """
        try:
            experience_id = f"vr_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            template_config = self._templates.get(template, self._templates["gallery"])
            
            experience_data = {
                "experience_id": experience_id,
                "experience_name": experience_name,
                "template": template,
                "template_config": template_config,
                "environment": environment or {
                    "skybox": "default",
                    "lighting": "natural",
                    "ambient_light": 0.5
                },
                "objects": objects or [],
                "interactions": interactions or [],
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
            
            self._experiences[experience_id] = experience_data
            self._save_experiences()
            
            return {
                "success": True,
                "message": f"VR experience '{experience_name}' created successfully",
                "experience_id": experience_id,
                "experience_url": f"/vr/{experience_id}",
                "experience": experience_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def add_object(
        self,
        experience_id: str,
        object_name: str,
        object_type: str,
        position: Dict[str, float],
        rotation: Optional[Dict[str, float]] = None,
        scale: Optional[Dict[str, float]] = None,
        model_url: Optional[str] = None
    ) -> Dict[str, Any]:
        """Add 3D object to experience"""
        try:
            experience = self._experiences.get(experience_id)
            if not experience:
                return {
                    "success": False,
                    "error": f"Experience '{experience_id}' not found"
                }
            
            object_id = f"obj_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            object_data = {
                "object_id": object_id,
                "object_name": object_name,
                "object_type": object_type,  # mesh, light, camera, audio
                "position": position,
                "rotation": rotation or {"x": 0, "y": 0, "z": 0},
                "scale": scale or {"x": 1, "y": 1, "z": 1},
                "model_url": model_url,
                "created_at": datetime.now().isoformat()
            }
            
            experience["objects"].append(object_data)
            experience["updated_at"] = datetime.now().isoformat()
            self._save_experiences()
            
            return {
                "success": True,
                "message": "Object added successfully",
                "object_id": object_id,
                "object": object_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def add_interaction(
        self,
        experience_id: str,
        interaction_type: str,
        trigger_object: str,
        action: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Add interaction to experience"""
        try:
            experience = self._experiences.get(experience_id)
            if not experience:
                return {
                    "success": False,
                    "error": f"Experience '{experience_id}' not found"
                }
            
            interaction_id = f"inter_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            interaction_data = {
                "interaction_id": interaction_id,
                "interaction_type": interaction_type,  # click, gaze, proximity, gesture
                "trigger_object": trigger_object,
                "action": action,
                "created_at": datetime.now().isoformat()
            }
            
            experience["interactions"].append(interaction_data)
            experience["updated_at"] = datetime.now().isoformat()
            self._save_experiences()
            
            return {
                "success": True,
                "message": "Interaction added successfully",
                "interaction_id": interaction_id,
                "interaction": interaction_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_experience(self, experience_id: str) -> Optional[Dict[str, Any]]:
        """Get experience information"""
        return self._experiences.get(experience_id)
    
    def list_experiences(self) -> List[Dict[str, Any]]:
        """List all experiences"""
        return [
            {
                "experience_id": exp["experience_id"],
                "experience_name": exp.get("experience_name", ""),
                "template": exp.get("template", ""),
                "object_count": len(exp.get("objects", [])),
                "interaction_count": len(exp.get("interactions", [])),
                "created_at": exp.get("created_at", "")
            }
            for exp in self._experiences.values()
        ]
    
    def get_templates(self) -> List[Dict[str, Any]]:
        """Get available templates"""
        return [
            {
                "id": template_id,
                **template_info
            }
            for template_id, template_info in self._templates.items()
        ]
    
    def generate_vr_code(self, experience_id: str) -> Optional[str]:
        """Generate VR experience code"""
        experience = self._experiences.get(experience_id)
        if not experience:
            return None
        
        # Generate simplified VR code (WebXR/Three.js style)
        code = f"""// {experience.get('experience_name', 'VR Experience')} - Generated by VR Builder
import * as THREE from 'three';
import {{ VRButton }} from 'three/examples/jsm/webxr/VRButton.js';

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
const renderer = new THREE.WebGLRenderer({{ antialias: true }});
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.xr.enabled = true;
document.body.appendChild(renderer.domElement);
document.body.appendChild(VRButton.createButton(renderer));

// Environment
{json.dumps(experience.get('environment', {}), indent=2)}

// Objects
{json.dumps(experience.get('objects', []), indent=2)}

// Interactions
{json.dumps(experience.get('interactions', []), indent=2)}

// Animation loop
renderer.setAnimationLoop(() => {{
    renderer.render(scene, camera);
}});"""
        
        return code

