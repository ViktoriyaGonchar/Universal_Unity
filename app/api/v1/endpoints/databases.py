"""
Databases & Backend endpoints
"""
from fastapi import APIRouter, HTTPException
from typing import Optional, Dict, Any, List
from app.schemas.backend_service import (
    CreateServiceRequest,
    ServiceInfo,
    CRUDEndpoints
)
from app.services.backend_service import BackendServiceManager
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize service manager
backend_service_manager = BackendServiceManager()


# BackendAsService
@router.post("/backend-as-service/create")
async def backend_service_create(request: CreateServiceRequest):
    """
    BackendAsService - Create a ready-to-use backend service
    
    Create a backend service with:
    - PostgreSQL database
    - Auto-generated CRUD API
    - Optional authentication
    - Custom schema definition
    """
    try:
        # Convert Pydantic models to dict for schema
        schema_dict = {}
        for table_name, table_def in request.schema.items():
            schema_dict[table_name] = {
                "fields": {
                    field_name: field_def.model_dump()
                    for field_name, field_def in table_def.fields.items()
                }
            }
        
        result = backend_service_manager.create_service(
            service_id=request.service_id,
            service_name=request.service_name,
            schema=schema_dict,
            auth_enabled=request.auth_enabled,
            database_url=request.database_url
        )
        
        if result.get("success"):
            # Generate CRUD endpoints info
            service = result["service"]
            endpoints_info = {}
            for table_name in schema_dict.keys():
                endpoints_info[table_name] = backend_service_manager.create_crud_endpoints(
                    request.service_id,
                    table_name
                )
            
            return {
                **result,
                "endpoints": endpoints_info
            }
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create service")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Backend service creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create service: {str(e)}"
        )


@router.get("/backend-as-service/list", response_model=List[ServiceInfo])
async def backend_service_list():
    """List all backend services"""
    try:
        services = backend_service_manager.list_services()
        return [ServiceInfo(**service) for service in services]
    except Exception as e:
        logger.error(f"Error listing services: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list services: {str(e)}"
        )


@router.get("/backend-as-service/{service_id}")
async def backend_service_get(service_id: str):
    """Get backend service configuration"""
    try:
        service = backend_service_manager.get_service(service_id)
        if service:
            # Generate endpoints for all tables
            endpoints_info = {}
            schema = service.get("schema", {})
            for table_name in schema.keys():
                endpoints_info[table_name] = backend_service_manager.create_crud_endpoints(
                    service_id,
                    table_name
                )
            
            return {
                "status": "success",
                "service": service,
                "endpoints": endpoints_info
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Service '{service_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting service: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get service: {str(e)}"
        )


@router.delete("/backend-as-service/{service_id}")
async def backend_service_delete(service_id: str):
    """Delete a backend service"""
    try:
        success = backend_service_manager.delete_service(service_id)
        if success:
            return {
                "status": "success",
                "message": f"Service '{service_id}' deleted successfully"
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Service '{service_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting service: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete service: {str(e)}"
        )


# Generic CRUD endpoints for services
@router.get("/backend-as-service/{service_id}/{table_name}")
async def backend_service_list_items(service_id: str, table_name: str):
    """List items from a service table"""
    try:
        service = backend_service_manager.get_service(service_id)
        if not service:
            raise HTTPException(status_code=404, detail=f"Service '{service_id}' not found")
        
        # Try to query the table using raw SQL
        try:
            engine = backend_service_manager._engines.get(service_id)
            if engine:
                table_name_prefixed = f"{service_id}_{table_name}"
                from sqlalchemy import text
                with engine.connect() as conn:
                    result = conn.execute(text(f"SELECT * FROM {table_name_prefixed} LIMIT 100"))
                    columns = result.keys()
                    items = [dict(zip(columns, row)) for row in result]
                
                return {
                    "status": "success",
                    "service_id": service_id,
                    "table_name": table_name,
                    "items": items,
                    "count": len(items)
                }
        except Exception as db_error:
            # If table doesn't exist or query fails, return empty list with info
            logger.warning(f"Could not query table {table_name}: {str(db_error)}")
            return {
                "status": "success",
                "service_id": service_id,
                "table_name": table_name,
                "items": [],
                "message": f"Table '{table_name}' exists but is empty or not yet created. Use POST endpoint to create items."
            }
        
        return {
            "status": "success",
            "service_id": service_id,
            "table_name": table_name,
            "items": [],
            "message": "Service found but database connection not available."
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error listing items: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list items: {str(e)}"
        )


# UniversalDB
from app.schemas.universal_db import (
    UniversalDBQueryRequest,
    CreateCollectionRequest,
    InsertDocumentRequest,
    CreateRelationshipRequest,
    CollectionInfo,
    QueryResponse
)
from app.services.universal_db import UniversalDBService

# Initialize service
universal_db_service = UniversalDBService()


@router.post("/universal-db/query", response_model=QueryResponse)
async def universal_db_query(request: UniversalDBQueryRequest):
    """
    UniversalDB - Execute query on hybrid database
    
    Execute queries on:
    - Document database (MongoDB) - JSON queries
    - Graph database (Neo4j) - Cypher queries
    - Hybrid - Both databases
    """
    try:
        result = universal_db_service.query(
            query=request.query,
            db_type=request.db_type,
            collection=request.collection
        )
        
        if result.get("success"):
            return QueryResponse(**result)
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Query failed")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"UniversalDB query error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Query failed: {str(e)}"
        )


@router.post("/universal-db/create-collection")
async def universal_db_create_collection(request: CreateCollectionRequest):
    """
    UniversalDB - Create a new collection
    
    Create collections in:
    - Document database (MongoDB)
    - Graph database (Neo4j)
    - Hybrid (both)
    """
    try:
        result = universal_db_service.create_collection(
            name=request.name,
            db_type=request.db_type,
            schema=request.schema
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create collection")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"UniversalDB collection creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create collection: {str(e)}"
        )


@router.get("/universal-db/collections", response_model=List[CollectionInfo])
async def universal_db_collections():
    """List all collections from both document and graph databases"""
    try:
        collections = universal_db_service.list_collections()
        return [CollectionInfo(**coll) for coll in collections]
    except Exception as e:
        logger.error(f"Error listing collections: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list collections: {str(e)}"
        )


@router.get("/universal-db/collections/{name}")
async def universal_db_get_collection(name: str):
    """Get collection information"""
    try:
        collection = universal_db_service.get_collection(name)
        if collection:
            return {
                "status": "success",
                "collection": collection
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Collection '{name}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting collection: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get collection: {str(e)}"
        )


@router.delete("/universal-db/collections/{name}")
async def universal_db_delete_collection(name: str):
    """Delete a collection"""
    try:
        success = universal_db_service.delete_collection(name)
        if success:
            return {
                "status": "success",
                "message": f"Collection '{name}' deleted successfully"
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Collection '{name}' not found or deletion failed"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting collection: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete collection: {str(e)}"
        )


@router.post("/universal-db/insert")
async def universal_db_insert_document(request: InsertDocumentRequest):
    """Insert a document into collection"""
    try:
        result = universal_db_service.insert_document(
            collection=request.collection,
            document=request.document,
            db_type=request.db_type
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to insert document")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"UniversalDB insert error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to insert document: {str(e)}"
        )


@router.post("/universal-db/relationships")
async def universal_db_create_relationship(request: CreateRelationshipRequest):
    """Create a relationship between nodes in graph database"""
    try:
        result = universal_db_service.create_relationship(
            from_node=request.from_node,
            to_node=request.to_node,
            relationship_type=request.relationship_type,
            properties=request.properties
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create relationship")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"UniversalDB relationship creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create relationship: {str(e)}"
        )

