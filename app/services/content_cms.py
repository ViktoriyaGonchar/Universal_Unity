"""
Content CMS service - Content management system with block editor and SEO optimization
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings


class ContentCMSService:
    """Service for content management"""
    
    def __init__(self):
        self.cms_dir = Path(settings.UPLOAD_DIR) / "content_cms"
        self.cms_dir.mkdir(parents=True, exist_ok=True)
        self.content_file = self.cms_dir / "content.json"
        self._content = self._load_content()
        self._block_types = ["text", "heading", "image", "video", "code", "quote", "list", "table"]
    
    def _load_content(self) -> Dict[str, Any]:
        """Load content from file"""
        if self.content_file.exists():
            try:
                with open(self.content_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_content(self):
        """Save content to file"""
        try:
            with open(self.content_file, 'w', encoding='utf-8') as f:
                json.dump(self._content, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving content: {e}")
    
    def create_content(
        self,
        title: str,
        content_type: str = "post",
        blocks: Optional[List[Dict[str, Any]]] = None,
        seo: Optional[Dict[str, Any]] = None,
        author: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create content
        
        Args:
            title: Content title
            content_type: Content type (post, page, article)
            blocks: Optional content blocks
            seo: Optional SEO metadata
            author: Optional author name
        
        Returns:
            Dictionary with content creation result
        """
        try:
            content_id = f"content_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            # Generate slug from title
            slug = title.lower().replace(" ", "-").replace("_", "-")
            
            content_data = {
                "content_id": content_id,
                "title": title,
                "slug": slug,
                "content_type": content_type,
                "blocks": blocks or [],
                "seo": seo or {
                    "meta_title": title,
                    "meta_description": "",
                    "meta_keywords": [],
                    "og_image": None
                },
                "author": author,
                "status": "draft",
                "published_at": None,
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat(),
                "views": 0
            }
            
            self._content[content_id] = content_data
            self._save_content()
            
            return {
                "success": True,
                "message": f"Content '{title}' created successfully",
                "content_id": content_id,
                "content_url": f"/content/{slug}",
                "content": content_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def add_block(
        self,
        content_id: str,
        block_type: str,
        block_data: Dict[str, Any],
        position: Optional[int] = None
    ) -> Dict[str, Any]:
        """Add block to content"""
        try:
            content = self._content.get(content_id)
            if not content:
                return {
                    "success": False,
                    "error": f"Content '{content_id}' not found"
                }
            
            if block_type not in self._block_types:
                return {
                    "success": False,
                    "error": f"Invalid block type: {block_type}"
                }
            
            block_id = f"block_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            block = {
                "block_id": block_id,
                "block_type": block_type,
                "data": block_data,
                "created_at": datetime.now().isoformat()
            }
            
            if position is not None:
                content["blocks"].insert(position, block)
            else:
                content["blocks"].append(block)
            
            content["updated_at"] = datetime.now().isoformat()
            self._save_content()
            
            return {
                "success": True,
                "message": "Block added successfully",
                "block_id": block_id,
                "block": block
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def update_seo(
        self,
        content_id: str,
        seo_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update SEO metadata"""
        try:
            content = self._content.get(content_id)
            if not content:
                return {
                    "success": False,
                    "error": f"Content '{content_id}' not found"
                }
            
            content["seo"].update(seo_data)
            content["updated_at"] = datetime.now().isoformat()
            self._save_content()
            
            return {
                "success": True,
                "message": "SEO updated successfully",
                "seo": content["seo"]
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def publish_content(self, content_id: str) -> Dict[str, Any]:
        """Publish content"""
        try:
            content = self._content.get(content_id)
            if not content:
                return {
                    "success": False,
                    "error": f"Content '{content_id}' not found"
                }
            
            content["status"] = "published"
            content["published_at"] = datetime.now().isoformat()
            content["updated_at"] = datetime.now().isoformat()
            self._save_content()
            
            return {
                "success": True,
                "message": "Content published successfully",
                "content": content
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_content(self, content_id: str) -> Optional[Dict[str, Any]]:
        """Get content by ID"""
        return self._content.get(content_id)
    
    def get_content_by_slug(self, slug: str) -> Optional[Dict[str, Any]]:
        """Get content by slug"""
        for content in self._content.values():
            if content.get("slug") == slug:
                return content
        return None
    
    def list_content(
        self,
        content_type: Optional[str] = None,
        status: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """List content with optional filters"""
        content_list = list(self._content.values())
        
        if content_type:
            content_list = [c for c in content_list if c.get("content_type") == content_type]
        
        if status:
            content_list = [c for c in content_list if c.get("status") == status]
        
        return [
            {
                "content_id": content["content_id"],
                "title": content.get("title", ""),
                "slug": content.get("slug", ""),
                "content_type": content.get("content_type", ""),
                "status": content.get("status", ""),
                "author": content.get("author", ""),
                "views": content.get("views", 0),
                "published_at": content.get("published_at"),
                "created_at": content.get("created_at", "")
            }
            for content in content_list
        ]
    
    def get_block_types(self) -> List[str]:
        """Get available block types"""
        return self._block_types

