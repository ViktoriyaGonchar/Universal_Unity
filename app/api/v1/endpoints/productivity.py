"""
Productivity endpoints
"""
from fastapi import APIRouter, HTTPException
from typing import Optional, List, Dict, Any
from app.schemas.productivity import (
    CreateBoardRequest,
    CreateTaskRequest,
    MoveTaskRequest,
    BoardInfo,
    CreateNotebookRequest,
    CreateNoteRequest,
    SearchNotesRequest,
    NotebookInfo,
    NoteInfo
)
from app.services.task_flow import TaskFlowService
from app.services.note_taker import NoteTakerService
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize services
task_flow_service = TaskFlowService()
note_taker_service = NoteTakerService()


# Task Flow
@router.post("/task-flow/boards/create")
async def task_flow_create_board(request: CreateBoardRequest):
    """
    Task Flow - Create a kanban board
    
    Create boards with:
    - Custom columns
    - Task management
    - Collaboration
    - Tags
    """
    try:
        result = task_flow_service.create_board(
            board_name=request.board_name,
            description=request.description,
            columns=request.columns
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create board")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Board creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create board: {str(e)}"
        )


@router.get("/task-flow/boards", response_model=List[BoardInfo])
async def task_flow_boards():
    """List all kanban boards"""
    try:
        boards = task_flow_service.list_boards()
        return [BoardInfo(**board) for board in boards]
    except Exception as e:
        logger.error(f"Error listing boards: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list boards: {str(e)}"
        )


@router.get("/task-flow/boards/{board_id}")
async def task_flow_get_board(board_id: str):
    """Get board with tasks"""
    try:
        board = task_flow_service.get_board(board_id)
        if board:
            return {
                "status": "success",
                "board": board
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Board '{board_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting board: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get board: {str(e)}"
        )


@router.post("/task-flow/tasks/create")
async def task_flow_create_task(request: CreateTaskRequest):
    """Create a task"""
    try:
        result = task_flow_service.create_task(
            board_id=request.board_id,
            task_title=request.task_title,
            description=request.description,
            column=request.column,
            tags=request.tags,
            assignee=request.assignee,
            due_date=request.due_date
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create task")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Task creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create task: {str(e)}"
        )


@router.post("/task-flow/tasks/move")
async def task_flow_move_task(request: MoveTaskRequest):
    """Move task to another column"""
    try:
        result = task_flow_service.move_task(
            task_id=request.task_id,
            new_column=request.new_column
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to move task")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Task move error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to move task: {str(e)}"
        )


@router.post("/task-flow/boards/{board_id}/members/add")
async def task_flow_add_member(board_id: str, user_id: str):
    """Add member to board"""
    try:
        result = task_flow_service.add_member(board_id, user_id)
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to add member")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Member addition error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to add member: {str(e)}"
        )


# Note Taker
@router.post("/note-taker/notebooks/create")
async def note_taker_create_notebook(request: CreateNotebookRequest):
    """
    Note Taker - Create a notebook
    
    Create notebooks for organizing notes
    """
    try:
        result = note_taker_service.create_notebook(
            notebook_name=request.notebook_name,
            description=request.description
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create notebook")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Notebook creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create notebook: {str(e)}"
        )


@router.get("/note-taker/notebooks", response_model=List[NotebookInfo])
async def note_taker_list_notebooks():
    """List all notebooks"""
    try:
        notebooks = note_taker_service.list_notebooks()
        return [NotebookInfo(**notebook) for notebook in notebooks]
    except Exception as e:
        logger.error(f"Error listing notebooks: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list notebooks: {str(e)}"
        )


@router.post("/note-taker/notes/create")
async def note_taker_create_note(request: CreateNoteRequest):
    """
    Note Taker - Create a note
    
    Create notes with:
    - Text content
    - Tags
    - Attachments
    - Automatic keyword extraction
    """
    try:
        result = note_taker_service.create_note(
            notebook_id=request.notebook_id,
            note_title=request.note_title,
            content=request.content,
            tags=request.tags,
            attachments=request.attachments
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create note")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Note creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create note: {str(e)}"
        )


@router.get("/note-taker/notes", response_model=List[NoteInfo])
async def note_taker_list_notes(notebook_id: Optional[str] = None):
    """List all notes with optional filter"""
    try:
        notes = note_taker_service.list_notes(notebook_id=notebook_id)
        return [NoteInfo(**note) for note in notes]
    except Exception as e:
        logger.error(f"Error listing notes: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list notes: {str(e)}"
        )


@router.get("/note-taker/notes/{note_id}")
async def note_taker_get_note(note_id: str):
    """Get note information"""
    try:
        note = note_taker_service.get_note(note_id)
        if note:
            return {
                "status": "success",
                "note": note
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Note '{note_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting note: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get note: {str(e)}"
        )


@router.post("/note-taker/search")
async def note_taker_search(request: SearchNotesRequest):
    """
    Note Taker - Search notes
    
    Search with:
    - Full-text search
    - Tag filtering
    - Notebook filtering
    - Keyword matching
    """
    try:
        results = note_taker_service.search_notes(
            query=request.query,
            notebook_id=request.notebook_id,
            tags=request.tags
        )
        return {
            "status": "success",
            "results": results,
            "count": len(results),
            "query": request.query
        }
    except Exception as e:
        logger.error(f"Search error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )


@router.post("/note-taker/sync")
async def note_taker_sync(user_id: str):
    """Sync notes"""
    try:
        result = note_taker_service.sync_notes(user_id)
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Sync failed")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Sync error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Sync failed: {str(e)}"
        )
