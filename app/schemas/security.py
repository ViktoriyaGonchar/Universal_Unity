"""
Security Pydantic schemas
"""
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, Dict, Any, List


class RegisterUserRequest(BaseModel):
    """Register user request schema"""
    username: str = Field(..., description="Username")
    email: EmailStr = Field(..., description="Email address")
    password: str = Field(..., description="Password")
    mfa_enabled: bool = Field(False, description="Enable multi-factor authentication")
    biometric_enabled: bool = Field(False, description="Enable biometric authentication")


class AuthenticateRequest(BaseModel):
    """Authenticate request schema"""
    username: str = Field(..., description="Username")
    password: str = Field(..., description="Password")
    mfa_code: Optional[str] = Field(None, description="MFA code (if MFA enabled)")
    biometric_token: Optional[str] = Field(None, description="Biometric token (if biometric enabled)")


class AuthResponse(BaseModel):
    """Authentication response schema"""
    success: bool
    message: Optional[str] = None
    token: Optional[str] = None
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    mfa_required: Optional[bool] = None
    biometric_required: Optional[bool] = None
    error: Optional[str] = None


class RegisterResponse(BaseModel):
    """Registration response schema"""
    success: bool
    message: Optional[str] = None
    user_id: Optional[str] = None
    mfa_secret: Optional[str] = None
    error: Optional[str] = None


class UserInfo(BaseModel):
    """User information schema"""
    user_id: str
    username: str
    email: str
    mfa_enabled: bool
    biometric_enabled: bool
    created_at: str
    last_login: Optional[str] = None


class ScanCodeRequest(BaseModel):
    """Scan code request schema"""
    code: str = Field(..., description="Source code to scan")
    language: str = Field("python", description="Programming language")
    file_path: Optional[str] = Field(None, description="Optional file path")


class Vulnerability(BaseModel):
    """Vulnerability schema"""
    id: str
    name: str
    severity: str
    description: str
    line: int
    column: Optional[int] = None
    code_snippet: Optional[str] = None
    file: Optional[str] = None


class ScanResponse(BaseModel):
    """Security scan response schema"""
    success: bool
    audit_id: Optional[str] = None
    vulnerabilities: List[Vulnerability]
    vulnerability_count: int
    security_score: int
    error: Optional[str] = None


class AuditInfo(BaseModel):
    """Audit information schema"""
    audit_id: str
    file_path: Optional[str]
    language: str
    vulnerability_count: int
    security_score: int
    scan_date: str

