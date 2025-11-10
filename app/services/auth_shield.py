"""
Auth Shield service - Comprehensive authentication system with MFA and biometrics
"""
import json
import hashlib
import secrets
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings
from jose import jwt


class AuthShieldService:
    """Service for comprehensive authentication"""
    
    def __init__(self):
        self.auth_dir = Path(settings.UPLOAD_DIR) / "auth_shield"
        self.auth_dir.mkdir(parents=True, exist_ok=True)
        self.users_file = self.auth_dir / "users.json"
        self.sessions_file = self.auth_dir / "sessions.json"
        self._users = self._load_users()
        self._sessions = self._load_sessions()
        self.secret_key = settings.SECRET_KEY if hasattr(settings, 'SECRET_KEY') else secrets.token_hex(32)
    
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
    
    def _load_sessions(self) -> Dict[str, Any]:
        """Load sessions from file"""
        if self.sessions_file.exists():
            try:
                with open(self.sessions_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_sessions(self):
        """Save sessions to file"""
        try:
            with open(self.sessions_file, 'w', encoding='utf-8') as f:
                json.dump(self._sessions, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving sessions: {e}")
    
    def _hash_password(self, password: str) -> str:
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def register_user(
        self,
        username: str,
        email: str,
        password: str,
        mfa_enabled: bool = False,
        biometric_enabled: bool = False
    ) -> Dict[str, Any]:
        """
        Register a new user
        
        Args:
            username: Username
            email: Email address
            password: Password
            mfa_enabled: Enable multi-factor authentication
            biometric_enabled: Enable biometric authentication
        
        Returns:
            Dictionary with registration result
        """
        try:
            # Check if user already exists
            if username in self._users:
                return {
                    "success": False,
                    "error": "Username already exists"
                }
            
            # Check email
            for user in self._users.values():
                if user.get("email") == email:
                    return {
                        "success": False,
                        "error": "Email already registered"
                    }
            
            user_id = f"user_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            user_data = {
                "user_id": user_id,
                "username": username,
                "email": email,
                "password_hash": self._hash_password(password),
                "mfa_enabled": mfa_enabled,
                "biometric_enabled": biometric_enabled,
                "mfa_secret": secrets.token_hex(16) if mfa_enabled else None,
                "created_at": datetime.now().isoformat(),
                "last_login": None,
                "failed_login_attempts": 0,
                "locked_until": None
            }
            
            self._users[username] = user_data
            self._save_users()
            
            return {
                "success": True,
                "message": f"User '{username}' registered successfully",
                "user_id": user_id,
                "mfa_secret": user_data["mfa_secret"] if mfa_enabled else None
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def authenticate(
        self,
        username: str,
        password: str,
        mfa_code: Optional[str] = None,
        biometric_token: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Authenticate user
        
        Args:
            username: Username
            password: Password
            mfa_code: MFA code (if MFA enabled)
            biometric_token: Biometric token (if biometric enabled)
        
        Returns:
            Dictionary with authentication result
        """
        try:
            user = self._users.get(username)
            if not user:
                return {
                    "success": False,
                    "error": "Invalid credentials"
                }
            
            # Check if account is locked
            if user.get("locked_until"):
                locked_until = datetime.fromisoformat(user["locked_until"])
                if datetime.now() < locked_until:
                    return {
                        "success": False,
                        "error": f"Account locked until {locked_until.isoformat()}"
                    }
                else:
                    # Unlock account
                    user["locked_until"] = None
                    user["failed_login_attempts"] = 0
            
            # Verify password
            password_hash = self._hash_password(password)
            if user["password_hash"] != password_hash:
                # Increment failed attempts
                user["failed_login_attempts"] = user.get("failed_login_attempts", 0) + 1
                
                # Lock account after 5 failed attempts
                if user["failed_login_attempts"] >= 5:
                    user["locked_until"] = (datetime.now() + timedelta(minutes=30)).isoformat()
                    self._save_users()
                    return {
                        "success": False,
                        "error": "Account locked due to too many failed attempts"
                    }
                
                self._save_users()
                return {
                    "success": False,
                    "error": "Invalid credentials"
                }
            
            # Verify MFA if enabled
            if user.get("mfa_enabled"):
                if not mfa_code:
                    return {
                        "success": False,
                        "error": "MFA code required",
                        "mfa_required": True
                    }
                # Simplified MFA verification (in production, use proper TOTP)
                if mfa_code != "123456":  # Placeholder
                    return {
                        "success": False,
                        "error": "Invalid MFA code"
                    }
            
            # Verify biometric if enabled
            if user.get("biometric_enabled"):
                if not biometric_token:
                    return {
                        "success": False,
                        "error": "Biometric authentication required",
                        "biometric_required": True
                    }
                # Simplified biometric verification
                if not self._verify_biometric(biometric_token):
                    return {
                        "success": False,
                        "error": "Biometric verification failed"
                    }
            
            # Generate JWT token
            token = self._generate_token(user["user_id"], username)
            
            # Create session
            session_id = secrets.token_hex(32)
            session_data = {
                "session_id": session_id,
                "user_id": user["user_id"],
                "username": username,
                "token": token,
                "created_at": datetime.now().isoformat(),
                "expires_at": (datetime.now() + timedelta(hours=24)).isoformat()
            }
            self._sessions[session_id] = session_data
            self._save_sessions()
            
            # Update user
            user["last_login"] = datetime.now().isoformat()
            user["failed_login_attempts"] = 0
            self._save_users()
            
            return {
                "success": True,
                "message": "Authentication successful",
                "token": token,
                "session_id": session_id,
                "user_id": user["user_id"]
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _verify_biometric(self, token: str) -> bool:
        """Verify biometric token (simplified)"""
        # In production, implement proper biometric verification
        return len(token) > 10
    
    def _generate_token(self, user_id: str, username: str) -> str:
        """Generate JWT token"""
        payload = {
            "user_id": user_id,
            "username": username,
            "exp": datetime.utcnow() + timedelta(hours=24),
            "iat": datetime.utcnow()
        }
        return jwt.encode(payload, self.secret_key, algorithm="HS256")
    
    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Verify JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=["HS256"])
            return payload
        except Exception:
            return None
    
    def get_user(self, username: str) -> Optional[Dict[str, Any]]:
        """Get user information (without sensitive data)"""
        user = self._users.get(username)
        if user:
            return {
                "user_id": user["user_id"],
                "username": user["username"],
                "email": user["email"],
                "mfa_enabled": user.get("mfa_enabled", False),
                "biometric_enabled": user.get("biometric_enabled", False),
                "created_at": user.get("created_at"),
                "last_login": user.get("last_login")
            }
        return None
    
    def list_users(self) -> List[Dict[str, Any]]:
        """List all users (without sensitive data)"""
        return [
            {
                "user_id": user["user_id"],
                "username": user["username"],
                "email": user["email"],
                "mfa_enabled": user.get("mfa_enabled", False),
                "biometric_enabled": user.get("biometric_enabled", False),
                "created_at": user.get("created_at")
            }
            for user in self._users.values()
        ]

