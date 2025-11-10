"""
SecurityScanner Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class ScanRequest(BaseModel):
    """Security scan request schema"""
    project_path: str = Field(..., description="Path to project directory")
    scan_type: str = Field("dependencies", description="Scan type: dependencies, code, full")


class Vulnerability(BaseModel):
    """Vulnerability schema"""
    type: str  # dependency, code
    severity: str  # critical, high, medium, low
    package: Optional[str] = None
    installed_version: Optional[str] = None
    vulnerable_spec: Optional[str] = None
    advisory: Optional[str] = None
    test_id: Optional[str] = None
    test_name: Optional[str] = None
    file: Optional[str] = None
    line: Optional[int] = None
    description: Optional[str] = None
    scanner: Optional[str] = None
    message: Optional[str] = None


class ScanResponse(BaseModel):
    """Security scan response schema"""
    success: bool
    scan_id: Optional[str] = None
    vulnerabilities: List[Vulnerability]
    vulnerability_count: int
    security_score: int
    scan_type: str
    error: Optional[str] = None


class ReportInfo(BaseModel):
    """Report information schema"""
    scan_id: str
    project_path: str
    scan_type: str
    vulnerability_count: int
    security_score: int
    scan_date: str

