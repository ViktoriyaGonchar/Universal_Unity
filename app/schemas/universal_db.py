"""
UniversalDB Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class UniversalDBQueryRequest(BaseModel):
    """UniversalDB query request schema"""
    query: str = Field(..., description="Query string (JSON for document, Cypher for graph)")
    db_type: str = Field("document", description="Database type: document, graph, hybrid")
    collection: Optional[str] = Field(None, description="Collection name (optional)")


class CreateCollectionRequest(BaseModel):
    """Create collection request schema"""
    name: str = Field(..., description="Collection name")
    db_type: str = Field("document", description="Database type: document, graph, hybrid")
    schema: Optional[Dict[str, Any]] = Field(None, description="Optional schema definition")


class InsertDocumentRequest(BaseModel):
    """Insert document request schema"""
    collection: str = Field(..., description="Collection name")
    document: Dict[str, Any] = Field(..., description="Document to insert")
    db_type: str = Field("document", description="Database type: document, graph, hybrid")


class CreateRelationshipRequest(BaseModel):
    """Create relationship request schema"""
    from_node: str = Field(..., description="From node ID")
    to_node: str = Field(..., description="To node ID")
    relationship_type: str = Field(..., description="Relationship type")
    properties: Optional[Dict[str, Any]] = Field(None, description="Relationship properties")


class CollectionInfo(BaseModel):
    """Collection information schema"""
    name: str
    db_type: str
    type: str
    count: int


class QueryResponse(BaseModel):
    """Query response schema"""
    success: bool
    results: List[Any]
    count: int
    db_type: str
    error: Optional[str] = None

