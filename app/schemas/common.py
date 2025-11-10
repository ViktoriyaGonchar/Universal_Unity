"""
Common Pydantic schemas
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class BaseResponse(BaseModel):
    """Base response model"""
    status: str = "success"
    message: str = ""


class ErrorResponse(BaseResponse):
    """Error response model"""
    status: str = "error"
    error_code: Optional[str] = None
    details: Optional[dict] = None


class PaginationParams(BaseModel):
    """Pagination parameters"""
    page: int = 1
    page_size: int = 20


class PaginatedResponse(BaseModel):
    """Paginated response model"""
    items: list
    total: int
    page: int
    page_size: int
    pages: int

