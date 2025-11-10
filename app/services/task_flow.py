"""
Task Flow service - Task management application with kanban boards, tags and collaboration
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings


class TaskFlowService:
    """Service for task management"""
    
    def __init__(self):
        self.tasks_dir = Path(settings.UPLOAD_DIR) / "task_flow"
        self.tasks_dir.mkdir(parents=True, exist_ok=True)
        self.boards_file = self.tasks_dir / "boards.json"
        self.tasks_file = self.tasks_dir / "tasks.json"
        self._boards = self._load_boards()
        self._tasks = self._load_tasks()
    
    def _load_boards(self) -> Dict[str, Any]:
        """Load boards from file"""
        if self.boards_file.exists():
            try:
                with open(self.boards_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_boards(self):
        """Save boards to file"""
        try:
            with open(self.boards_file, 'w', encoding='utf-8') as f:
                json.dump(self._boards, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving boards: {e}")
    
    def _load_tasks(self) -> Dict[str, Any]:
        """Load tasks from file"""
        if self.tasks_file.exists():
            try:
                with open(self.tasks_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_tasks(self):
        """Save tasks to file"""
        try:
            with open(self.tasks_file, 'w', encoding='utf-8') as f:
                json.dump(self._tasks, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving tasks: {e}")
    
    def create_board(
        self,
        board_name: str,
        description: Optional[str] = None,
        columns: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Create a kanban board
        
        Args:
            board_name: Board name
            description: Board description
            columns: Optional custom columns (default: To Do, In Progress, Done)
        
        Returns:
            Dictionary with board creation result
        """
        try:
            board_id = f"board_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            default_columns = ["To Do", "In Progress", "Done"]
            board_columns = columns or default_columns
            
            board_data = {
                "board_id": board_id,
                "board_name": board_name,
                "description": description or "",
                "columns": board_columns,
                "tasks": [],
                "members": [],
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
            
            self._boards[board_id] = board_data
            self._save_boards()
            
            return {
                "success": True,
                "message": f"Board '{board_name}' created successfully",
                "board_id": board_id,
                "board": board_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def create_task(
        self,
        board_id: str,
        task_title: str,
        description: Optional[str] = None,
        column: str = "To Do",
        tags: Optional[List[str]] = None,
        assignee: Optional[str] = None,
        due_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create a task"""
        try:
            board = self._boards.get(board_id)
            if not board:
                return {
                    "success": False,
                    "error": f"Board '{board_id}' not found"
                }
            
            if column not in board["columns"]:
                return {
                    "success": False,
                    "error": f"Column '{column}' not found in board"
                }
            
            task_id = f"task_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            task_data = {
                "task_id": task_id,
                "board_id": board_id,
                "task_title": task_title,
                "description": description or "",
                "column": column,
                "tags": tags or [],
                "assignee": assignee,
                "due_date": due_date,
                "status": "open",
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
            
            self._tasks[task_id] = task_data
            board["tasks"].append(task_id)
            board["updated_at"] = datetime.now().isoformat()
            self._save_tasks()
            self._save_boards()
            
            return {
                "success": True,
                "message": "Task created successfully",
                "task_id": task_id,
                "task": task_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def move_task(
        self,
        task_id: str,
        new_column: str
    ) -> Dict[str, Any]:
        """Move task to another column"""
        try:
            task = self._tasks.get(task_id)
            if not task:
                return {
                    "success": False,
                    "error": f"Task '{task_id}' not found"
                }
            
            board = self._boards.get(task["board_id"])
            if not board:
                return {
                    "success": False,
                    "error": "Board not found"
                }
            
            if new_column not in board["columns"]:
                return {
                    "success": False,
                    "error": f"Column '{new_column}' not found"
                }
            
            task["column"] = new_column
            task["updated_at"] = datetime.now().isoformat()
            self._save_tasks()
            
            return {
                "success": True,
                "message": "Task moved successfully",
                "task": task
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_board(self, board_id: str) -> Optional[Dict[str, Any]]:
        """Get board with tasks"""
        board = self._boards.get(board_id)
        if board:
            # Add task details
            board_tasks = []
            for task_id in board.get("tasks", []):
                task = self._tasks.get(task_id)
                if task:
                    board_tasks.append(task)
            board["task_details"] = board_tasks
        return board
    
    def list_boards(self) -> List[Dict[str, Any]]:
        """List all boards"""
        return [
            {
                "board_id": board["board_id"],
                "board_name": board.get("board_name", ""),
                "description": board.get("description", ""),
                "task_count": len(board.get("tasks", [])),
                "member_count": len(board.get("members", [])),
                "created_at": board.get("created_at", "")
            }
            for board in self._boards.values()
        ]
    
    def add_member(self, board_id: str, user_id: str) -> Dict[str, Any]:
        """Add member to board"""
        try:
            board = self._boards.get(board_id)
            if not board:
                return {
                    "success": False,
                    "error": f"Board '{board_id}' not found"
                }
            
            if user_id not in board["members"]:
                board["members"].append(user_id)
                board["updated_at"] = datetime.now().isoformat()
                self._save_boards()
            
            return {
                "success": True,
                "message": "Member added successfully"
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

