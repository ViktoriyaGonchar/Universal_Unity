"""
Productivity Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class CreateBoardRequest(BaseModel):
    """Create board request schema"""
    board_name: str = Field(..., description="Board name")
    description: Optional[str] = Field(None, description="Board description")
    columns: Optional[List[str]] = Field(None, description="Custom columns")


class CreateTaskRequest(BaseModel):
    """Create task request schema"""
    board_id: str = Field(..., description="Board ID")
    task_title: str = Field(..., description="Task title")
    description: Optional[str] = Field(None, description="Task description")
    column: str = Field("To Do", description="Column name")
    tags: Optional[List[str]] = Field(None, description="Task tags")
    assignee: Optional[str] = Field(None, description="Assignee user ID")
    due_date: Optional[str] = Field(None, description="Due date (ISO format)")


class MoveTaskRequest(BaseModel):
    """Move task request schema"""
    task_id: str = Field(..., description="Task ID")
    new_column: str = Field(..., description="New column name")


class BoardInfo(BaseModel):
    """Board information schema"""
    board_id: str
    board_name: str
    description: str
    task_count: int
    member_count: int
    created_at: str


class CreateNotebookRequest(BaseModel):
    """Create notebook request schema"""
    notebook_name: str = Field(..., description="Notebook name")
    description: Optional[str] = Field(None, description="Notebook description")


class CreateNoteRequest(BaseModel):
    """Create note request schema"""
    notebook_id: Optional[str] = Field(None, description="Notebook ID")
    note_title: str = Field(..., description="Note title")
    content: str = Field(..., description="Note content")
    tags: Optional[List[str]] = Field(None, description="Note tags")
    attachments: Optional[List[str]] = Field(None, description="Attachment URLs")


class SearchNotesRequest(BaseModel):
    """Search notes request schema"""
    query: str = Field(..., description="Search query")
    notebook_id: Optional[str] = Field(None, description="Filter by notebook ID")
    tags: Optional[List[str]] = Field(None, description="Filter by tags")


class NotebookInfo(BaseModel):
    """Notebook information schema"""
    notebook_id: str
    notebook_name: str
    description: str
    note_count: int
    created_at: str


class NoteInfo(BaseModel):
    """Note information schema"""
    note_id: str
    note_title: str
    notebook_id: Optional[str]
    tags: List[str]
    created_at: str
    updated_at: str

