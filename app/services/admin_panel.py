"""
AdminPanel Builder service - Constructor for admin panels with auto CRUD generation
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings


class AdminPanelService:
    """Service for building admin panels"""
    
    def __init__(self):
        self.panels_dir = Path(settings.UPLOAD_DIR) / "admin_panel"
        self.panels_dir.mkdir(parents=True, exist_ok=True)
        self.panels_file = self.panels_dir / "panels.json"
        self._panels = self._load_panels()
    
    def _load_panels(self) -> Dict[str, Any]:
        """Load panel definitions from file"""
        if self.panels_file.exists():
            try:
                with open(self.panels_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_panels(self):
        """Save panel definitions to file"""
        try:
            with open(self.panels_file, 'w', encoding='utf-8') as f:
                json.dump(self._panels, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving panels: {e}")
    
    def create_panel(
        self,
        name: str,
        models: List[Dict[str, Any]],
        permissions: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a new admin panel
        
        Args:
            name: Panel name
            models: List of data models for CRUD operations
            permissions: Optional permissions configuration
        
        Returns:
            Dictionary with panel creation result
        """
        try:
            panel_id = f"panel_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            # Generate CRUD endpoints for each model
            endpoints = {}
            for model in models:
                model_name = model.get("name", "")
                endpoints[model_name] = {
                    "list": f"GET /api/v1/admin/{panel_id}/{model_name}",
                    "create": f"POST /api/v1/admin/{panel_id}/{model_name}",
                    "read": f"GET /api/v1/admin/{panel_id}/{model_name}/{{id}}",
                    "update": f"PUT /api/v1/admin/{panel_id}/{model_name}/{{id}}",
                    "delete": f"DELETE /api/v1/admin/{panel_id}/{model_name}/{{id}}"
                }
            
            panel_config = {
                "panel_id": panel_id,
                "name": name,
                "models": models,
                "permissions": permissions or {},
                "endpoints": endpoints,
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
            
            self._panels[panel_id] = panel_config
            self._save_panels()
            
            return {
                "success": True,
                "message": f"Admin panel '{name}' created successfully",
                "panel_id": panel_id,
                "admin_url": f"/admin/{panel_id}",
                "panel": panel_config
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_panel(self, panel_id: str) -> Optional[Dict[str, Any]]:
        """Get panel configuration"""
        return self._panels.get(panel_id)
    
    def list_panels(self) -> List[Dict[str, Any]]:
        """List all admin panels"""
        return [
            {
                "panel_id": panel_id,
                "name": panel.get("name", ""),
                "model_count": len(panel.get("models", [])),
                "created_at": panel.get("created_at", "")
            }
            for panel_id, panel in self._panels.items()
        ]
    
    def delete_panel(self, panel_id: str) -> bool:
        """Delete an admin panel"""
        if panel_id in self._panels:
            del self._panels[panel_id]
            self._save_panels()
            return True
        return False
    
    def generate_panel_code(self, panel_id: str) -> Optional[str]:
        """Generate React code for admin panel"""
        panel = self._panels.get(panel_id)
        if not panel:
            return None
        
        # Generate React component code
        models_code = []
        for model in panel.get("models", []):
            model_name = model.get("name", "")
            fields = model.get("fields", [])
            
            model_code = f"""
  // {model_name} CRUD
  const [_{model_name.lower()}s, set{model_name}s] = useState([]);
  
  const fetch{model_name}s = async () => {{
    // Fetch {model_name} list
  }};
  
  const create{model_name} = async (data) => {{
    // Create {model_name}
  }};
  
  const update{model_name} = async (id, data) => {{
    // Update {model_name}
  }};
  
  const delete{model_name} = async (id) => {{
    // Delete {model_name}
  }};"""
            models_code.append(model_code)
        
        panel_code = f"""import React, {{ useState, useEffect }} from 'react';

const AdminPanel = () => {{
{chr(10).join(models_code)}
  
  return (
    <div className="admin-panel">
      <h1>Admin Panel</h1>
      {/* Admin panel UI */}
    </div>
  );
}};

export default AdminPanel;"""
        
        return panel_code

