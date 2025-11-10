"""
Helper utility functions
"""
from typing import Any, Dict
import json


def format_response(data: Any, message: str = "Success") -> Dict[str, Any]:
    """Format API response"""
    return {
        "status": "success",
        "message": message,
        "data": data
    }


def format_error(message: str, error_code: str = None, details: Dict = None) -> Dict[str, Any]:
    """Format error response"""
    response = {
        "status": "error",
        "message": message
    }
    if error_code:
        response["error_code"] = error_code
    if details:
        response["details"] = details
    return response

