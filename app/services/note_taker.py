"""
Note Taker service - Smart note-taking application with text recognition and synchronization
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings


class NoteTakerService:
    """Service for smart note-taking"""
    
    def __init__(self):
        self.notes_dir = Path(settings.UPLOAD_DIR) / "note_taker"
        self.notes_dir.mkdir(parents=True, exist_ok=True)
        self.notes_file = self.notes_dir / "notes.json"
        self.notebooks_file = self.notes_dir / "notebooks.json"
        self._notes = self._load_notes()
        self._notebooks = self._load_notebooks()
    
    def _load_notes(self) -> Dict[str, Any]:
        """Load notes from file"""
        if self.notes_file.exists():
            try:
                with open(self.notes_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_notes(self):
        """Save notes to file"""
        try:
            with open(self.notes_file, 'w', encoding='utf-8') as f:
                json.dump(self._notes, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving notes: {e}")
    
    def _load_notebooks(self) -> Dict[str, Any]:
        """Load notebooks from file"""
        if self.notebooks_file.exists():
            try:
                with open(self.notebooks_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_notebooks(self):
        """Save notebooks to file"""
        try:
            with open(self.notebooks_file, 'w', encoding='utf-8') as f:
                json.dump(self._notebooks, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving notebooks: {e}")
    
    def create_notebook(
        self,
        notebook_name: str,
        description: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create a notebook"""
        try:
            notebook_id = f"notebook_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            notebook_data = {
                "notebook_id": notebook_id,
                "notebook_name": notebook_name,
                "description": description or "",
                "notes": [],
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
            
            self._notebooks[notebook_id] = notebook_data
            self._save_notebooks()
            
            return {
                "success": True,
                "message": f"Notebook '{notebook_name}' created successfully",
                "notebook_id": notebook_id,
                "notebook": notebook_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def create_note(
        self,
        notebook_id: Optional[str],
        note_title: str,
        content: str,
        tags: Optional[List[str]] = None,
        attachments: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Create a note
        
        Args:
            notebook_id: Optional notebook ID
            note_title: Note title
            content: Note content
            tags: Optional tags
            attachments: Optional attachment URLs
        
        Returns:
            Dictionary with note creation result
        """
        try:
            note_id = f"note_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            # Extract keywords from content (simplified)
            keywords = self._extract_keywords(content)
            
            note_data = {
                "note_id": note_id,
                "notebook_id": notebook_id,
                "note_title": note_title,
                "content": content,
                "tags": tags or [],
                "keywords": keywords,
                "attachments": attachments or [],
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat(),
                "synced": False
            }
            
            self._notes[note_id] = note_data
            
            # Add to notebook if specified
            if notebook_id:
                notebook = self._notebooks.get(notebook_id)
                if notebook:
                    notebook["notes"].append(note_id)
                    notebook["updated_at"] = datetime.now().isoformat()
                    self._save_notebooks()
            
            self._save_notes()
            
            return {
                "success": True,
                "message": "Note created successfully",
                "note_id": note_id,
                "note": note_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _extract_keywords(self, content: str) -> List[str]:
        """Extract keywords from content (simplified)"""
        # Simple keyword extraction - in production, use NLP libraries
        words = content.lower().split()
        # Filter common words
        common_words = {"the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by"}
        keywords = [w for w in words if len(w) > 3 and w not in common_words]
        # Return top 10 unique keywords
        return list(set(keywords))[:10]
    
    def search_notes(
        self,
        query: str,
        notebook_id: Optional[str] = None,
        tags: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """Search notes"""
        results = []
        query_lower = query.lower()
        
        for note in self._notes.values():
            # Filter by notebook
            if notebook_id and note.get("notebook_id") != notebook_id:
                continue
            
            # Filter by tags
            if tags:
                note_tags = note.get("tags", [])
                if not any(tag in note_tags for tag in tags):
                    continue
            
            # Search in title, content, and keywords
            title_match = query_lower in note.get("note_title", "").lower()
            content_match = query_lower in note.get("content", "").lower()
            keyword_match = any(query_lower in kw.lower() for kw in note.get("keywords", []))
            
            if title_match or content_match or keyword_match:
                results.append(note)
        
        # Sort by relevance (title matches first)
        results.sort(key=lambda x: (
            query_lower not in x.get("note_title", "").lower(),
            x.get("created_at", "")
        ))
        
        return results
    
    def get_note(self, note_id: str) -> Optional[Dict[str, Any]]:
        """Get note information"""
        return self._notes.get(note_id)
    
    def list_notes(
        self,
        notebook_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """List notes with optional filter"""
        notes = list(self._notes.values())
        
        if notebook_id:
            notes = [n for n in notes if n.get("notebook_id") == notebook_id]
        
        # Sort by date (newest first)
        notes.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        
        return [
            {
                "note_id": note["note_id"],
                "note_title": note.get("note_title", ""),
                "notebook_id": note.get("notebook_id"),
                "tags": note.get("tags", []),
                "created_at": note.get("created_at", ""),
                "updated_at": note.get("updated_at", "")
            }
            for note in notes
        ]
    
    def list_notebooks(self) -> List[Dict[str, Any]]:
        """List all notebooks"""
        return [
            {
                "notebook_id": notebook["notebook_id"],
                "notebook_name": notebook.get("notebook_name", ""),
                "description": notebook.get("description", ""),
                "note_count": len(notebook.get("notes", [])),
                "created_at": notebook.get("created_at", "")
            }
            for notebook in self._notebooks.values()
        ]
    
    def sync_notes(self, user_id: str) -> Dict[str, Any]:
        """Sync notes (mark as synced)"""
        try:
            synced_count = 0
            for note in self._notes.values():
                if not note.get("synced", False):
                    note["synced"] = True
                    synced_count += 1
            
            self._save_notes()
            
            return {
                "success": True,
                "message": f"Synced {synced_count} notes",
                "synced_count": synced_count
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

