"""
Security endpoints
"""
from fastapi import APIRouter, HTTPException
from typing import Optional, List
from app.schemas.security import (
    RegisterUserRequest,
    AuthenticateRequest,
    AuthResponse,
    RegisterResponse,
    UserInfo,
    ScanCodeRequest,
    ScanResponse,
    AuditInfo,
    Vulnerability
)
from app.services.auth_shield import AuthShieldService
from app.services.security_auditor import SecurityAuditorService
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize services
auth_shield_service = AuthShieldService()
security_auditor_service = SecurityAuditorService()


# Auth Shield
@router.post("/auth-shield/register", response_model=RegisterResponse)
async def auth_shield_register(request: RegisterUserRequest):
    """
    Auth Shield - Register a new user
    
    Register users with:
    - Password hashing
    - Multi-factor authentication (MFA)
    - Biometric authentication
    - Account security
    """
    try:
        result = auth_shield_service.register_user(
            username=request.username,
            email=request.email,
            password=request.password,
            mfa_enabled=request.mfa_enabled,
            biometric_enabled=request.biometric_enabled
        )
        
        if result.get("success"):
            return RegisterResponse(**result)
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Registration failed")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Registration error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Registration failed: {str(e)}"
        )


@router.post("/auth-shield/login", response_model=AuthResponse)
async def auth_shield_login(request: AuthenticateRequest):
    """
    Auth Shield - Authenticate user
    
    Authenticate with:
    - Password verification
    - MFA support
    - Biometric support
    - JWT token generation
    - Session management
    """
    try:
        result = auth_shield_service.authenticate(
            username=request.username,
            password=request.password,
            mfa_code=request.mfa_code,
            biometric_token=request.biometric_token
        )
        
        if result.get("success"):
            return AuthResponse(**result)
        else:
            raise HTTPException(
                status_code=401,
                detail=result.get("error", "Authentication failed")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Authentication error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Authentication failed: {str(e)}"
        )


@router.get("/auth-shield/users", response_model=List[UserInfo])
async def auth_shield_list_users():
    """List all users (without sensitive data)"""
    try:
        users = auth_shield_service.list_users()
        return [UserInfo(**user) for user in users]
    except Exception as e:
        logger.error(f"Error listing users: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list users: {str(e)}"
        )


@router.get("/auth-shield/users/{username}")
async def auth_shield_get_user(username: str):
    """Get user information"""
    try:
        user = auth_shield_service.get_user(username)
        if user:
            return {
                "status": "success",
                "user": user
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"User '{username}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting user: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get user: {str(e)}"
        )


@router.post("/auth-shield/verify-token")
async def auth_shield_verify_token(token: str):
    """Verify JWT token"""
    try:
        payload = auth_shield_service.verify_token(token)
        if payload:
            return {
                "status": "success",
                "valid": True,
                "payload": payload
            }
        else:
            return {
                "status": "error",
                "valid": False,
                "message": "Invalid or expired token"
            }
    except Exception as e:
        logger.error(f"Token verification error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Token verification failed: {str(e)}"
        )


# Security Auditor
@router.post("/security-auditor/scan", response_model=ScanResponse)
async def security_auditor_scan(request: ScanCodeRequest):
    """
    Security Auditor - Scan code for vulnerabilities
    
    Scan code for:
    - SQL injection
    - XSS vulnerabilities
    - Hardcoded secrets
    - Weak cryptography
    - Command injection
    - Path traversal
    - Language-specific issues
    """
    try:
        result = security_auditor_service.scan_code(
            code=request.code,
            language=request.language,
            file_path=request.file_path
        )
        
        if result.get("success"):
            return ScanResponse(**result)
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Scan failed")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Security scan error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Scan failed: {str(e)}"
        )


@router.get("/security-auditor/reports", response_model=List[AuditInfo])
async def security_auditor_reports():
    """Get all security audit reports"""
    try:
        audits = security_auditor_service.list_audits()
        return [AuditInfo(**audit) for audit in audits]
    except Exception as e:
        logger.error(f"Error listing audits: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list audits: {str(e)}"
        )


@router.get("/security-auditor/reports/{audit_id}")
async def security_auditor_get_report(audit_id: str):
    """Get a specific security audit report"""
    try:
        audit = security_auditor_service.get_audit(audit_id)
        if audit:
            return {
                "status": "success",
                "audit": audit
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Audit '{audit_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting audit: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get audit: {str(e)}"
        )

