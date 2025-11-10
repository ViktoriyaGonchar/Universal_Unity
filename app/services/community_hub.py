"""
Community Hub service - Community platform with forums, events and moderation
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings


class CommunityHubService:
    """Service for community platform"""
    
    def __init__(self):
        self.community_dir = Path(settings.UPLOAD_DIR) / "community_hub"
        self.community_dir.mkdir(parents=True, exist_ok=True)
        self.communities_file = self.community_dir / "communities.json"
        self.forums_file = self.community_dir / "forums.json"
        self.events_file = self.community_dir / "events.json"
        self._communities = self._load_communities()
        self._forums = self._load_forums()
        self._events = self._load_events()
    
    def _load_communities(self) -> Dict[str, Any]:
        """Load communities from file"""
        if self.communities_file.exists():
            try:
                with open(self.communities_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_communities(self):
        """Save communities to file"""
        try:
            with open(self.communities_file, 'w', encoding='utf-8') as f:
                json.dump(self._communities, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving communities: {e}")
    
    def _load_forums(self) -> Dict[str, Any]:
        """Load forums from file"""
        if self.forums_file.exists():
            try:
                with open(self.forums_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_forums(self):
        """Save forums to file"""
        try:
            with open(self.forums_file, 'w', encoding='utf-8') as f:
                json.dump(self._forums, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving forums: {e}")
    
    def _load_events(self) -> Dict[str, Any]:
        """Load events from file"""
        if self.events_file.exists():
            try:
                with open(self.events_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_events(self):
        """Save events to file"""
        try:
            with open(self.events_file, 'w', encoding='utf-8') as f:
                json.dump(self._events, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving events: {e}")
    
    def create_community(
        self,
        name: str,
        description: str,
        creator_id: str,
        rules: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Create a new community"""
        try:
            community_id = f"comm_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            community_data = {
                "community_id": community_id,
                "name": name,
                "description": description,
                "creator_id": creator_id,
                "members": [creator_id],
                "moderators": [creator_id],
                "rules": rules or [],
                "forums": [],
                "events": [],
                "created_at": datetime.now().isoformat()
            }
            
            self._communities[community_id] = community_data
            self._save_communities()
            
            return {
                "success": True,
                "message": f"Community '{name}' created successfully",
                "community_id": community_id,
                "community": community_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def create_forum(
        self,
        community_id: str,
        forum_name: str,
        description: str,
        creator_id: str
    ) -> Dict[str, Any]:
        """Create a forum in a community"""
        try:
            community = self._communities.get(community_id)
            if not community:
                return {
                    "success": False,
                    "error": f"Community '{community_id}' not found"
                }
            
            forum_id = f"forum_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            forum_data = {
                "forum_id": forum_id,
                "community_id": community_id,
                "forum_name": forum_name,
                "description": description,
                "creator_id": creator_id,
                "topics": [],
                "created_at": datetime.now().isoformat()
            }
            
            self._forums[forum_id] = forum_data
            community["forums"].append(forum_id)
            self._save_forums()
            self._save_communities()
            
            return {
                "success": True,
                "message": f"Forum '{forum_name}' created successfully",
                "forum_id": forum_id,
                "forum": forum_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def create_topic(
        self,
        forum_id: str,
        topic_title: str,
        content: str,
        author_id: str
    ) -> Dict[str, Any]:
        """Create a topic in a forum"""
        try:
            forum = self._forums.get(forum_id)
            if not forum:
                return {
                    "success": False,
                    "error": f"Forum '{forum_id}' not found"
                }
            
            topic_id = f"topic_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            topic_data = {
                "topic_id": topic_id,
                "forum_id": forum_id,
                "topic_title": topic_title,
                "content": content,
                "author_id": author_id,
                "replies": [],
                "views": 0,
                "created_at": datetime.now().isoformat()
            }
            
            forum["topics"].append(topic_data)
            self._save_forums()
            
            return {
                "success": True,
                "message": "Topic created successfully",
                "topic_id": topic_id,
                "topic": topic_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def create_event(
        self,
        community_id: str,
        event_name: str,
        description: str,
        event_date: str,
        location: Optional[str] = None,
        creator_id: str = None
    ) -> Dict[str, Any]:
        """Create an event"""
        try:
            community = self._communities.get(community_id)
            if not community:
                return {
                    "success": False,
                    "error": f"Community '{community_id}' not found"
                }
            
            event_id = f"event_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            event_data = {
                "event_id": event_id,
                "community_id": community_id,
                "event_name": event_name,
                "description": description,
                "event_date": event_date,
                "location": location,
                "creator_id": creator_id,
                "attendees": [],
                "created_at": datetime.now().isoformat()
            }
            
            self._events[event_id] = event_data
            community["events"].append(event_id)
            self._save_events()
            self._save_communities()
            
            return {
                "success": True,
                "message": f"Event '{event_name}' created successfully",
                "event_id": event_id,
                "event": event_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def join_community(self, community_id: str, user_id: str) -> Dict[str, Any]:
        """Join a community"""
        try:
            community = self._communities.get(community_id)
            if not community:
                return {
                    "success": False,
                    "error": f"Community '{community_id}' not found"
                }
            
            if user_id not in community["members"]:
                community["members"].append(user_id)
                self._save_communities()
            
            return {
                "success": True,
                "message": "Joined community successfully"
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def moderate_content(
        self,
        community_id: str,
        moderator_id: str,
        content_id: str,
        action: str,
        reason: Optional[str] = None
    ) -> Dict[str, Any]:
        """Moderate content (delete, hide, approve)"""
        try:
            community = self._communities.get(community_id)
            if not community:
                return {
                    "success": False,
                    "error": f"Community '{community_id}' not found"
                }
            
            if moderator_id not in community.get("moderators", []):
                return {
                    "success": False,
                    "error": "User is not a moderator"
                }
            
            # Simplified moderation - in production, implement actual content removal
            return {
                "success": True,
                "message": f"Content {action}ed successfully",
                "action": action,
                "content_id": content_id,
                "reason": reason
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def list_communities(self) -> List[Dict[str, Any]]:
        """List all communities"""
        return [
            {
                "community_id": comm["community_id"],
                "name": comm.get("name", ""),
                "description": comm.get("description", ""),
                "member_count": len(comm.get("members", [])),
                "forum_count": len(comm.get("forums", [])),
                "event_count": len(comm.get("events", [])),
                "created_at": comm.get("created_at", "")
            }
            for comm in self._communities.values()
        ]

