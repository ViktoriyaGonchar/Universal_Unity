"""
UniversalDB service - Hybrid database combining document and graph models
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from pymongo import MongoClient
from motor.motor_asyncio import AsyncIOMotorClient
from neo4j import GraphDatabase
from app.core.config import settings


class UniversalDBService:
    """Service for hybrid database operations"""
    
    def __init__(self):
        self.data_dir = Path(settings.UPLOAD_DIR) / "universal_db"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.collections_file = self.data_dir / "collections.json"
        self._collections = self._load_collections()
        
        # Initialize connections
        self._mongo_client = None
        self._mongo_db = None
        self._neo4j_driver = None
        
        self._init_connections()
    
    def _load_collections(self) -> Dict[str, Any]:
        """Load collection definitions from file"""
        if self.collections_file.exists():
            try:
                with open(self.collections_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_collections(self):
        """Save collection definitions to file"""
        try:
            with open(self.collections_file, 'w', encoding='utf-8') as f:
                json.dump(self._collections, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving collections: {e}")
    
    def _init_connections(self):
        """Initialize database connections"""
        try:
            # MongoDB connection
            if settings.MONGODB_URL:
                self._mongo_client = MongoClient(settings.MONGODB_URL)
                db_name = settings.MONGODB_URL.split('/')[-1].split('?')[0]
                self._mongo_db = self._mongo_client[db_name]
        except Exception as e:
            print(f"Error connecting to MongoDB: {e}")
        
        try:
            # Neo4j connection
            if settings.NEO4J_URL and settings.NEO4J_USER and settings.NEO4J_PASSWORD:
                self._neo4j_driver = GraphDatabase.driver(
                    settings.NEO4J_URL,
                    auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
                )
        except Exception as e:
            print(f"Error connecting to Neo4j: {e}")
    
    def create_collection(
        self,
        name: str,
        db_type: str = "document",
        schema: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a new collection
        
        Args:
            name: Collection name
            db_type: Type of database (document, graph, hybrid)
            schema: Optional schema definition
        
        Returns:
            Dictionary with collection creation result
        """
        try:
            collection_config = {
                "name": name,
                "db_type": db_type,
                "schema": schema or {},
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
            
            if db_type == "document" or db_type == "hybrid":
                # Create MongoDB collection
                if self._mongo_db:
                    self._mongo_db.create_collection(name)
                    collection_config["mongo_collection"] = name
            
            if db_type == "graph" or db_type == "hybrid":
                # Create Neo4j index (collections are implicit in Neo4j)
                if self._neo4j_driver:
                    with self._neo4j_driver.session() as session:
                        # Create index for collection label
                        session.run(
                            f"CREATE INDEX IF NOT EXISTS FOR (n:{name}) ON (n.id)"
                        )
                    collection_config["neo4j_label"] = name
            
            self._collections[name] = collection_config
            self._save_collections()
            
            return {
                "success": True,
                "message": f"Collection '{name}' created successfully",
                "collection_name": name,
                "db_type": db_type
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def query(
        self,
        query: str,
        db_type: str = "document",
        collection: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Execute a query
        
        Args:
            query: Query string (JSON for document, Cypher for graph)
            db_type: Type of database (document, graph, hybrid)
            collection: Collection name (optional)
        
        Returns:
            Dictionary with query results
        """
        try:
            results = []
            
            if db_type == "document" or db_type == "hybrid":
                if not self._mongo_db:
                    return {
                        "success": False,
                        "error": "MongoDB not configured"
                    }
                
                # Parse query as MongoDB filter
                try:
                    query_dict = json.loads(query) if isinstance(query, str) else query
                except:
                    query_dict = {}
                
                # Execute query
                if collection:
                    mongo_collection = self._mongo_db[collection]
                    cursor = mongo_collection.find(query_dict)
                    results.extend(list(cursor))
                else:
                    # Query all collections
                    for coll_name in self._mongo_db.list_collection_names():
                        coll = self._mongo_db[coll_name]
                        cursor = coll.find(query_dict)
                        results.extend(list(cursor))
            
            if db_type == "graph" or db_type == "hybrid":
                if not self._neo4j_driver:
                    return {
                        "success": False,
                        "error": "Neo4j not configured"
                    }
                
                # Execute Cypher query
                with self._neo4j_driver.session() as session:
                    if collection:
                        # Query specific collection (label)
                        cypher_query = query if query.strip().upper().startswith("MATCH") else f"MATCH (n:{collection}) RETURN n"
                    else:
                        cypher_query = query if query.strip().upper().startswith("MATCH") else "MATCH (n) RETURN n LIMIT 100"
                    
                    result = session.run(cypher_query)
                    graph_results = []
                    for record in result:
                        node_data = {}
                        for key, value in record.items():
                            if hasattr(value, 'items'):
                                node_data[key] = dict(value.items())
                            else:
                                node_data[key] = value
                        graph_results.append(node_data)
                    results.extend(graph_results)
            
            return {
                "success": True,
                "results": results,
                "count": len(results),
                "db_type": db_type
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "results": []
            }
    
    def insert_document(
        self,
        collection: str,
        document: Dict[str, Any],
        db_type: str = "document"
    ) -> Dict[str, Any]:
        """Insert a document into collection"""
        try:
            if db_type == "document" or db_type == "hybrid":
                if not self._mongo_db:
                    return {
                        "success": False,
                        "error": "MongoDB not configured"
                    }
                
                # Add timestamp
                document["created_at"] = datetime.now().isoformat()
                document["updated_at"] = datetime.now().isoformat()
                
                # Insert into MongoDB
                mongo_collection = self._mongo_db[collection]
                result = mongo_collection.insert_one(document)
                document["_id"] = str(result.inserted_id)
            
            if db_type == "graph" or db_type == "hybrid":
                if not self._neo4j_driver:
                    return {
                        "success": False,
                        "error": "Neo4j not configured"
                    }
                
                # Insert into Neo4j as node
                with self._neo4j_driver.session() as session:
                    # Convert document to Cypher
                    properties = {k: v for k, v in document.items() if k != "_id"}
                    props_str = ", ".join([f"{k}: ${k}" for k in properties.keys()])
                    
                    cypher = f"CREATE (n:{collection} {{{props_str}}}) RETURN n"
                    result = session.run(cypher, properties)
                    record = result.single()
                    if record:
                        node = record["n"]
                        document["_id"] = node.id
            
            return {
                "success": True,
                "message": f"Document inserted into '{collection}'",
                "document": document
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def create_relationship(
        self,
        from_node: str,
        to_node: str,
        relationship_type: str,
        properties: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Create a relationship between nodes in graph database"""
        try:
            if not self._neo4j_driver:
                return {
                    "success": False,
                    "error": "Neo4j not configured"
                }
            
            with self._neo4j_driver.session() as session:
                props = properties or {}
                props_str = ", ".join([f"{k}: ${k}" for k in props.keys()]) if props else ""
                rel_str = f"{{ {props_str} }}" if props_str else ""
                
                cypher = f"""
                MATCH (a), (b)
                WHERE id(a) = $from_id AND id(b) = $to_id
                CREATE (a)-[r:{relationship_type} {rel_str}]->(b)
                RETURN r
                """
                
                result = session.run(cypher, {"from_id": int(from_node), "to_id": int(to_node), **props})
                record = result.single()
                
                if record:
                    return {
                        "success": True,
                        "message": f"Relationship '{relationship_type}' created",
                        "relationship": dict(record["r"].items())
                    }
                else:
                    return {
                        "success": False,
                        "error": "Nodes not found"
                    }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def list_collections(self) -> List[Dict[str, Any]]:
        """List all collections"""
        collections = []
        
        # MongoDB collections
        if self._mongo_db:
            for coll_name in self._mongo_db.list_collection_names():
                if coll_name not in ["system.indexes"]:
                    coll_info = self._collections.get(coll_name, {})
                    collections.append({
                        "name": coll_name,
                        "db_type": coll_info.get("db_type", "document"),
                        "type": "document",
                        "count": self._mongo_db[coll_name].count_documents({})
                    })
        
        # Neo4j labels (collections)
        if self._neo4j_driver:
            with self._neo4j_driver.session() as session:
                result = session.run("CALL db.labels()")
                for record in result:
                    label = record["label"]
                    if label not in [c["name"] for c in collections]:
                        coll_info = self._collections.get(label, {})
                        count_result = session.run(f"MATCH (n:{label}) RETURN count(n) as count")
                        count = count_result.single()["count"] if count_result.single() else 0
                        collections.append({
                            "name": label,
                            "db_type": coll_info.get("db_type", "graph"),
                            "type": "graph",
                            "count": count
                        })
        
        return collections
    
    def get_collection(self, name: str) -> Optional[Dict[str, Any]]:
        """Get collection information"""
        return self._collections.get(name)
    
    def delete_collection(self, name: str) -> bool:
        """Delete a collection"""
        try:
            # Delete from MongoDB
            if self._mongo_db and name in self._mongo_db.list_collection_names():
                self._mongo_db.drop_collection(name)
            
            # Delete from Neo4j (delete all nodes with label)
            if self._neo4j_driver:
                with self._neo4j_driver.session() as session:
                    session.run(f"MATCH (n:{name}) DETACH DELETE n")
            
            # Remove from collections
            if name in self._collections:
                del self._collections[name]
                self._save_collections()
            
            return True
        except Exception as e:
            print(f"Error deleting collection: {e}")
            return False

