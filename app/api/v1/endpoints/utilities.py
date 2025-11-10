"""
Utilities endpoints
"""
from fastapi import APIRouter, HTTPException, UploadFile, File
from typing import Optional, List
from app.schemas.file_manager import (
    ListDirectoryRequest,
    DirectoryResponse,
    CreateDirectoryRequest,
    MoveItemRequest,
    CopyItemRequest,
    TabInfo,
    PluginInfo,
    FileItem
)
from app.schemas.security_scanner import (
    ScanRequest,
    ScanResponse,
    ReportInfo,
    Vulnerability
)
from app.services.file_manager import FileManagerService
from app.services.security_scanner import SecurityScannerService
from app.core.config import settings
from pathlib import Path
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize services
file_manager_service = FileManagerService()
security_scanner_service = SecurityScannerService()


# FileManager Plus
@router.get("/file-manager/list", response_model=DirectoryResponse)
async def file_manager_list(
    path: str = "/",
    show_hidden: bool = False,
    sort_by: str = "name",
    order: str = "asc"
):
    """
    FileManager Plus - List directory contents
    
    List files and directories with:
    - Sorting options
    - Hidden file filtering
    - File metadata
    - Security checks
    """
    try:
        result = file_manager_service.list_directory(
            path=path,
            show_hidden=show_hidden,
            sort_by=sort_by,
            order=order
        )
        
        if result.get("success"):
            return DirectoryResponse(**result)
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to list directory")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"File manager list error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list directory: {str(e)}"
        )


@router.post("/file-manager/upload")
async def file_manager_upload(
    file: UploadFile = File(...),
    path: str = "/"
):
    """Upload a file to the file manager"""
    try:
        # Get base directory from service
        base_dir = Path(settings.UPLOAD_DIR) / "file_manager"
        
        # Save uploaded file
        if path == "/" or path == "":
            target_path = base_dir / file.filename
        else:
            target_path = base_dir / path.lstrip("/") / file.filename
        
        # Security check
        target_path = target_path.resolve()
        base_path = base_dir.resolve()
        if not str(target_path).startswith(str(base_path)):
            raise HTTPException(
                status_code=403,
                detail="Access denied"
            )
        
        # Ensure parent directory exists
        target_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Write file
        with open(target_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        return {
            "status": "success",
            "message": f"File '{file.filename}' uploaded successfully",
            "filename": file.filename,
            "path": str(target_path.relative_to(base_path)),
            "size": len(content)
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"File upload error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to upload file: {str(e)}"
        )


@router.post("/file-manager/create-folder")
async def file_manager_create_folder(request: CreateDirectoryRequest):
    """Create a new folder"""
    try:
        result = file_manager_service.create_directory(
            path=request.path,
            name=request.name
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create folder")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Folder creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create folder: {str(e)}"
        )


@router.delete("/file-manager/delete")
async def file_manager_delete(path: str):
    """Delete a file or directory"""
    try:
        result = file_manager_service.delete_item(path)
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to delete item")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Delete error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete item: {str(e)}"
        )


@router.post("/file-manager/move")
async def file_manager_move(request: MoveItemRequest):
    """Move or rename a file or directory"""
    try:
        result = file_manager_service.move_item(
            source_path=request.source_path,
            destination_path=request.destination_path
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to move item")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Move error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to move item: {str(e)}"
        )


@router.post("/file-manager/copy")
async def file_manager_copy(request: CopyItemRequest):
    """Copy a file or directory"""
    try:
        result = file_manager_service.copy_item(
            source_path=request.source_path,
            destination_path=request.destination_path
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to copy item")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Copy error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to copy item: {str(e)}"
        )


@router.get("/file-manager/info")
async def file_manager_info(path: str):
    """Get file or directory information"""
    try:
        result = file_manager_service.get_file_info(path)
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=404,
                detail=result.get("error", "File not found")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"File info error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get file info: {str(e)}"
        )


@router.get("/file-manager/tabs", response_model=List[TabInfo])
async def file_manager_list_tabs():
    """List all file manager tabs"""
    try:
        tabs = file_manager_service.list_tabs()
        return [TabInfo(**tab) for tab in tabs]
    except Exception as e:
        logger.error(f"Error listing tabs: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list tabs: {str(e)}"
        )


@router.get("/file-manager/plugins", response_model=List[PluginInfo])
async def file_manager_list_plugins():
    """List all registered plugins"""
    try:
        plugins = file_manager_service.list_plugins()
        return [PluginInfo(**plugin) for plugin in plugins]
    except Exception as e:
        logger.error(f"Error listing plugins: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list plugins: {str(e)}"
        )


# SecurityScanner
@router.post("/security-scanner/scan", response_model=ScanResponse)
async def security_scanner_scan(request: ScanRequest):
    """
    SecurityScanner - Scan project for vulnerabilities
    
    Scan project with:
    - Dependency vulnerability scanning (safety)
    - Code security scanning (bandit)
    - Full scan (both)
    - Security score calculation
    """
    try:
        result = security_scanner_service.scan_dependencies(
            project_path=request.project_path,
            scan_type=request.scan_type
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


@router.get("/security-scanner/reports", response_model=List[ReportInfo])
async def security_scanner_reports():
    """Get all security scan reports"""
    try:
        reports = security_scanner_service.list_reports()
        return [ReportInfo(**report) for report in reports]
    except Exception as e:
        logger.error(f"Error listing reports: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list reports: {str(e)}"
        )


@router.get("/security-scanner/reports/{scan_id}")
async def security_scanner_get_report(scan_id: str):
    """Get a specific security scan report"""
    try:
        report = security_scanner_service.get_report(scan_id)
        if report:
            return {
                "status": "success",
                "report": report
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Report '{scan_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting report: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get report: {str(e)}"
        )

