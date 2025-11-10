"""
FileManager Plus service - Modern file manager with tabs, plugins and improved UX
"""
import os
import shutil
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings


class FileManagerService:
    """Service for file management operations"""
    
    def __init__(self):
        self.base_dir = Path(settings.UPLOAD_DIR) / "file_manager"
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.tabs_file = self.base_dir / "tabs.json"
        self.plugins_file = self.base_dir / "plugins.json"
        self._tabs = self._load_tabs()
        self._plugins = self._load_plugins()
    
    def _load_tabs(self) -> Dict[str, Any]:
        """Load tabs configuration from file"""
        if self.tabs_file.exists():
            try:
                with open(self.tabs_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_tabs(self):
        """Save tabs configuration to file"""
        try:
            with open(self.tabs_file, 'w', encoding='utf-8') as f:
                json.dump(self._tabs, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving tabs: {e}")
    
    def _load_plugins(self) -> Dict[str, Any]:
        """Load plugins configuration from file"""
        if self.plugins_file.exists():
            try:
                with open(self.plugins_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def list_directory(
        self,
        path: str = "/",
        show_hidden: bool = False,
        sort_by: str = "name",
        order: str = "asc"
    ) -> Dict[str, Any]:
        """
        List directory contents
        
        Args:
            path: Directory path
            show_hidden: Whether to show hidden files
            sort_by: Sort by (name, size, modified, type)
            order: Sort order (asc, desc)
        
        Returns:
            Dictionary with directory contents
        """
        try:
            # Resolve path
            if path == "/" or path == "":
                target_path = self.base_dir
            else:
                target_path = self.base_dir / path.lstrip("/")
            
            # Security check - ensure path is within base directory
            target_path = target_path.resolve()
            base_path = self.base_dir.resolve()
            if not str(target_path).startswith(str(base_path)):
                return {
                    "success": False,
                    "error": "Access denied: Path outside base directory"
                }
            
            if not target_path.exists():
                return {
                    "success": False,
                    "error": f"Path '{path}' does not exist"
                }
            
            if not target_path.is_dir():
                return {
                    "success": False,
                    "error": f"Path '{path}' is not a directory"
                }
            
            # List files and directories
            items = []
            for item in target_path.iterdir():
                # Skip hidden files if not requested
                if not show_hidden and item.name.startswith('.'):
                    continue
                
                stat = item.stat()
                item_info = {
                    "name": item.name,
                    "path": str(item.relative_to(base_path)),
                    "type": "directory" if item.is_dir() else "file",
                    "size": stat.st_size if item.is_file() else None,
                    "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                    "permissions": oct(stat.st_mode)[-3:]
                }
                
                # Add file extension for files
                if item.is_file():
                    item_info["extension"] = item.suffix
                    item_info["mime_type"] = self._get_mime_type(item)
                
                items.append(item_info)
            
            # Sort items
            reverse = order.lower() == "desc"
            if sort_by == "name":
                items.sort(key=lambda x: x["name"].lower(), reverse=reverse)
            elif sort_by == "size":
                items.sort(key=lambda x: x["size"] or 0, reverse=reverse)
            elif sort_by == "modified":
                items.sort(key=lambda x: x["modified"], reverse=reverse)
            elif sort_by == "type":
                items.sort(key=lambda x: (x["type"], x["name"].lower()), reverse=reverse)
            
            # Separate files and directories
            directories = [item for item in items if item["type"] == "directory"]
            files = [item for item in items if item["type"] == "file"]
            
            return {
                "success": True,
                "path": path,
                "directories": directories,
                "files": files,
                "total_directories": len(directories),
                "total_files": len(files),
                "total_size": sum(f["size"] or 0 for f in files)
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _get_mime_type(self, file_path: Path) -> str:
        """Get MIME type for file"""
        try:
            import mimetypes
            mime_type, _ = mimetypes.guess_type(str(file_path))
            return mime_type or "application/octet-stream"
        except:
            return "application/octet-stream"
    
    def create_directory(self, path: str, name: str) -> Dict[str, Any]:
        """Create a new directory"""
        try:
            if path == "/" or path == "":
                target_path = self.base_dir / name
            else:
                target_path = self.base_dir / path.lstrip("/") / name
            
            # Security check
            target_path = target_path.resolve()
            base_path = self.base_dir.resolve()
            if not str(target_path).startswith(str(base_path)):
                return {
                    "success": False,
                    "error": "Access denied"
                }
            
            target_path.mkdir(parents=True, exist_ok=True)
            
            return {
                "success": True,
                "message": f"Directory '{name}' created successfully",
                "path": str(target_path.relative_to(base_path))
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def delete_item(self, path: str) -> Dict[str, Any]:
        """Delete a file or directory"""
        try:
            target_path = self.base_dir / path.lstrip("/")
            
            # Security check
            target_path = target_path.resolve()
            base_path = self.base_dir.resolve()
            if not str(target_path).startswith(str(base_path)):
                return {
                    "success": False,
                    "error": "Access denied"
                }
            
            if not target_path.exists():
                return {
                    "success": False,
                    "error": "Item does not exist"
                }
            
            if target_path.is_dir():
                shutil.rmtree(target_path)
            else:
                target_path.unlink()
            
            return {
                "success": True,
                "message": "Item deleted successfully"
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def move_item(self, source_path: str, destination_path: str) -> Dict[str, Any]:
        """Move or rename a file or directory"""
        try:
            source = self.base_dir / source_path.lstrip("/")
            destination = self.base_dir / destination_path.lstrip("/")
            
            # Security checks
            source = source.resolve()
            destination = destination.resolve()
            base_path = self.base_dir.resolve()
            
            if not str(source).startswith(str(base_path)) or not str(destination).startswith(str(base_path)):
                return {
                    "success": False,
                    "error": "Access denied"
                }
            
            if not source.exists():
                return {
                    "success": False,
                    "error": "Source item does not exist"
                }
            
            shutil.move(str(source), str(destination))
            
            return {
                "success": True,
                "message": "Item moved successfully"
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def copy_item(self, source_path: str, destination_path: str) -> Dict[str, Any]:
        """Copy a file or directory"""
        try:
            source = self.base_dir / source_path.lstrip("/")
            destination = self.base_dir / destination_path.lstrip("/")
            
            # Security checks
            source = source.resolve()
            destination = destination.resolve()
            base_path = self.base_dir.resolve()
            
            if not str(source).startswith(str(base_path)) or not str(destination).startswith(str(base_path)):
                return {
                    "success": False,
                    "error": "Access denied"
                }
            
            if not source.exists():
                return {
                    "success": False,
                    "error": "Source item does not exist"
                }
            
            if source.is_dir():
                shutil.copytree(str(source), str(destination))
            else:
                shutil.copy2(str(source), str(destination))
            
            return {
                "success": True,
                "message": "Item copied successfully"
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_file_info(self, path: str) -> Dict[str, Any]:
        """Get detailed information about a file"""
        try:
            target_path = self.base_dir / path.lstrip("/")
            
            # Security check
            target_path = target_path.resolve()
            base_path = self.base_dir.resolve()
            if not str(target_path).startswith(str(base_path)):
                return {
                    "success": False,
                    "error": "Access denied"
                }
            
            if not target_path.exists():
                return {
                    "success": False,
                    "error": "File does not exist"
                }
            
            stat = target_path.stat()
            info = {
                "success": True,
                "name": target_path.name,
                "path": str(target_path.relative_to(base_path)),
                "type": "directory" if target_path.is_dir() else "file",
                "size": stat.st_size if target_path.is_file() else None,
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                "permissions": oct(stat.st_mode)[-3:]
            }
            
            if target_path.is_file():
                info["extension"] = target_path.suffix
                info["mime_type"] = self._get_mime_type(target_path)
            
            return info
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def create_tab(self, tab_id: str, path: str, label: Optional[str] = None) -> Dict[str, Any]:
        """Create a new tab"""
        try:
            tab = {
                "tab_id": tab_id,
                "path": path,
                "label": label or path,
                "created_at": datetime.now().isoformat()
            }
            
            self._tabs[tab_id] = tab
            self._save_tabs()
            
            return {
                "success": True,
                "message": f"Tab '{tab_id}' created successfully",
                "tab": tab
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def list_tabs(self) -> List[Dict[str, Any]]:
        """List all tabs"""
        return list(self._tabs.values())
    
    def delete_tab(self, tab_id: str) -> bool:
        """Delete a tab"""
        if tab_id in self._tabs:
            del self._tabs[tab_id]
            self._save_tabs()
            return True
        return False
    
    def register_plugin(self, plugin_id: str, plugin_config: Dict[str, Any]) -> Dict[str, Any]:
        """Register a file manager plugin"""
        try:
            plugin = {
                "plugin_id": plugin_id,
                **plugin_config,
                "registered_at": datetime.now().isoformat()
            }
            
            self._plugins[plugin_id] = plugin
            self._save_plugins()
            
            return {
                "success": True,
                "message": f"Plugin '{plugin_id}' registered successfully",
                "plugin": plugin
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _save_plugins(self):
        """Save plugins configuration"""
        try:
            with open(self.plugins_file, 'w', encoding='utf-8') as f:
                json.dump(self._plugins, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving plugins: {e}")
    
    def list_plugins(self) -> List[Dict[str, Any]]:
        """List all registered plugins"""
        return list(self._plugins.values())

