"""
Social Connect service - Social network platform with feed, messenger and notifications
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings


class SocialConnectService:
    """Service for social network platform"""
    
    def __init__(self):
        self.social_dir = Path(settings.UPLOAD_DIR) / "social_connect"
        self.social_dir.mkdir(parents=True, exist_ok=True)
        self.users_file = self.social_dir / "users.json"
        self.posts_file = self.social_dir / "posts.json"
        self.messages_file = self.social_dir / "messages.json"
        self.notifications_file = self.social_dir / "notifications.json"
        self._users = self._load_users()
        self._posts = self._load_posts()
        self._messages = self._load_messages()
        self._notifications = self._load_notifications()
    
    def _load_users(self) -> Dict[str, Any]:
        """Load users from file"""
        if self.users_file.exists():
            try:
                with open(self.users_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_users(self):
        """Save users to file"""
        try:
            with open(self.users_file, 'w', encoding='utf-8') as f:
                json.dump(self._users, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving users: {e}")
    
    def _load_posts(self) -> Dict[str, Any]:
        """Load posts from file"""
        if self.posts_file.exists():
            try:
                with open(self.posts_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_posts(self):
        """Save posts to file"""
        try:
            with open(self.posts_file, 'w', encoding='utf-8') as f:
                json.dump(self._posts, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving posts: {e}")
    
    def _load_messages(self) -> Dict[str, Any]:
        """Load messages from file"""
        if self.messages_file.exists():
            try:
                with open(self.messages_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_messages(self):
        """Save messages to file"""
        try:
            with open(self.messages_file, 'w', encoding='utf-8') as f:
                json.dump(self._messages, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving messages: {e}")
    
    def _load_notifications(self) -> Dict[str, Any]:
        """Load notifications from file"""
        if self.notifications_file.exists():
            try:
                with open(self.notifications_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_notifications(self):
        """Save notifications to file"""
        try:
            with open(self.notifications_file, 'w', encoding='utf-8') as f:
                json.dump(self._notifications, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving notifications: {e}")
    
    def create_user(
        self,
        username: str,
        email: str,
        profile: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Create a new user"""
        try:
            user_id = f"user_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            user_data = {
                "user_id": user_id,
                "username": username,
                "email": email,
                "profile": profile or {},
                "friends": [],
                "followers": [],
                "following": [],
                "created_at": datetime.now().isoformat()
            }
            
            self._users[user_id] = user_data
            self._save_users()
            
            return {
                "success": True,
                "message": f"User '{username}' created successfully",
                "user_id": user_id,
                "user": user_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def create_post(
        self,
        user_id: str,
        content: str,
        media: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Create a new post"""
        try:
            post_id = f"post_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            post_data = {
                "post_id": post_id,
                "user_id": user_id,
                "content": content,
                "media": media or [],
                "likes": [],
                "comments": [],
                "shares": 0,
                "created_at": datetime.now().isoformat()
            }
            
            self._posts[post_id] = post_data
            self._save_posts()
            
            # Create notification for followers
            user = self._users.get(user_id)
            if user:
                for follower_id in user.get("followers", []):
                    self._create_notification(
                        follower_id,
                        "new_post",
                        f"{user.get('username', 'User')} posted something new",
                        {"post_id": post_id}
                    )
            
            return {
                "success": True,
                "message": "Post created successfully",
                "post_id": post_id,
                "post": post_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_feed(self, user_id: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Get user feed"""
        try:
            user = self._users.get(user_id)
            if not user:
                return []
            
            # Get posts from user and following
            following_ids = user.get("following", [])
            feed_posts = []
            
            for post in self._posts.values():
                if post["user_id"] == user_id or post["user_id"] in following_ids:
                    feed_posts.append(post)
            
            # Sort by date (newest first)
            feed_posts.sort(key=lambda x: x["created_at"], reverse=True)
            
            return feed_posts[:limit]
        
        except Exception as e:
            return []
    
    def send_message(
        self,
        from_user_id: str,
        to_user_id: str,
        message: str
    ) -> Dict[str, Any]:
        """Send a message"""
        try:
            message_id = f"msg_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            message_data = {
                "message_id": message_id,
                "from_user_id": from_user_id,
                "to_user_id": to_user_id,
                "message": message,
                "read": False,
                "created_at": datetime.now().isoformat()
            }
            
            conversation_id = f"{min(from_user_id, to_user_id)}_{max(from_user_id, to_user_id)}"
            if conversation_id not in self._messages:
                self._messages[conversation_id] = []
            
            self._messages[conversation_id].append(message_data)
            self._save_messages()
            
            # Create notification
            self._create_notification(
                to_user_id,
                "new_message",
                f"You have a new message from {self._users.get(from_user_id, {}).get('username', 'User')}",
                {"message_id": message_id, "from_user_id": from_user_id}
            )
            
            return {
                "success": True,
                "message": "Message sent successfully",
                "message_id": message_id,
                "message_data": message_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _create_notification(
        self,
        user_id: str,
        notification_type: str,
        message: str,
        data: Optional[Dict[str, Any]] = None
    ):
        """Create a notification"""
        notification_id = f"notif_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
        
        notification = {
            "notification_id": notification_id,
            "user_id": user_id,
            "type": notification_type,
            "message": message,
            "data": data or {},
            "read": False,
            "created_at": datetime.now().isoformat()
        }
        
        if user_id not in self._notifications:
            self._notifications[user_id] = []
        
        self._notifications[user_id].append(notification)
        self._save_notifications()
    
    def get_notifications(self, user_id: str, unread_only: bool = False) -> List[Dict[str, Any]]:
        """Get user notifications"""
        notifications = self._notifications.get(user_id, [])
        
        if unread_only:
            notifications = [n for n in notifications if not n.get("read", False)]
        
        # Sort by date (newest first)
        notifications.sort(key=lambda x: x["created_at"], reverse=True)
        
        return notifications
    
    def follow_user(self, user_id: str, follow_user_id: str) -> Dict[str, Any]:
        """Follow a user"""
        try:
            user = self._users.get(user_id)
            follow_user = self._users.get(follow_user_id)
            
            if not user or not follow_user:
                return {
                    "success": False,
                    "error": "User not found"
                }
            
            if follow_user_id not in user["following"]:
                user["following"].append(follow_user_id)
                follow_user["followers"].append(user_id)
                self._save_users()
                
                # Create notification
                self._create_notification(
                    follow_user_id,
                    "new_follower",
                    f"{user.get('username', 'User')} started following you",
                    {"user_id": user_id}
                )
            
            return {
                "success": True,
                "message": "User followed successfully"
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

