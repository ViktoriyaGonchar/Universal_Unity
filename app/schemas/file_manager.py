"""
FileManager Plus Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class FileItem(BaseModel):
    """File item schema"""
    name: str
    path: str
    type: str  # file or directory
    size: Optional[int] = None
    modified: str
    created: str
    permissions: str
    extension: Optional[str] = None
    mime_type: Optional[str] = None


class ListDirectoryRequest(BaseModel):
    """List directory request schema"""
    path: str = Field("/", description="Directory path")
    show_hidden: bool = Field(False, description="Whether to show hidden files")
    sort_by: str = Field("name", description="Sort by: name, size, modified, type")
    order: str = Field("asc", description="Sort order: asc, desc")


class DirectoryResponse(BaseModel):
    """Directory listing response schema"""
    success: bool
    path: str
    directories: List[FileItem]
    files: List[FileItem]
    total_directories: int
    total_files: int
    total_size: int
    error: Optional[str] = None


class CreateDirectoryRequest(BaseModel):
    """Create directory request schema"""
    path: str = Field(..., description="Parent directory path")
    name: str = Field(..., description="Directory name")


class MoveItemRequest(BaseModel):
    """Move item request schema"""
    source_path: str = Field(..., description="Source path")
    destination_path: str = Field(..., description="Destination path")


class CopyItemRequest(BaseModel):
    """Copy item request schema"""
    source_path: str = Field(..., description="Source path")
    destination_path: str = Field(..., description="Destination path")


class TabInfo(BaseModel):
    """Tab information schema"""
    tab_id: str
    path: str
    label: str
    created_at: str


class PluginInfo(BaseModel):
    """Plugin information schema"""
    plugin_id: str
    name: Optional[str] = None
    description: Optional[str] = None
    registered_at: str

