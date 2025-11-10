"""
BackendAsService - Platform with ready-to-use backend on PostgreSQL with authentication and API
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, JSON, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.sql import func
from app.core.config import settings
from app.core.database import Base

# Dynamic base for service-specific models
ServiceBase = declarative_base()


class ServiceModel(ServiceBase):
    """Base model for service-generated tables"""
    __abstract__ = True
    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class BackendServiceManager:
    """Manager for backend services"""
    
    def __init__(self):
        self.services_dir = Path(settings.UPLOAD_DIR) / "backend_service"
        self.services_dir.mkdir(parents=True, exist_ok=True)
        self.services_file = self.services_dir / "services.json"
        self._services = self._load_services()
        self._engines = {}  # Cache for database engines
        self._sessions = {}  # Cache for session makers
    
    def _load_services(self) -> Dict[str, Any]:
        """Load service definitions from file"""
        if self.services_file.exists():
            try:
                with open(self.services_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_services(self):
        """Save service definitions to file"""
        try:
            with open(self.services_file, 'w', encoding='utf-8') as f:
                json.dump(self._services, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving services: {e}")
    
    def create_service(
        self,
        service_id: str,
        service_name: str,
        schema: Dict[str, Any],
        auth_enabled: bool = True,
        database_url: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create a new backend service
        
        Args:
            service_id: Unique identifier for the service
            service_name: Service name
            schema: Database schema definition
            auth_enabled: Whether to enable authentication
            database_url: Custom database URL (optional)
        
        Returns:
            Dictionary with service creation result
        """
        try:
            # Use custom database URL or default
            db_url = database_url or settings.DATABASE_URL
            
            # Create engine for this service
            # In production, each service should have its own database
            # For now, we'll use table prefixes
            engine = create_engine(db_url)
            
            # Generate models from schema
            models = self._generate_models_from_schema(schema, service_id)
            
            # Create tables
            ServiceBase.metadata.create_all(engine)
            
            # Create session maker
            SessionLocal = sessionmaker(bind=engine)
            
            # Store service configuration
            service_config = {
                "service_id": service_id,
                "service_name": service_name,
                "schema": schema,
                "auth_enabled": auth_enabled,
                "database_url": db_url,
                "api_url": f"/api/v1/databases/backend-as-service/{service_id}",
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
            
            self._services[service_id] = service_config
            self._engines[service_id] = engine
            self._sessions[service_id] = SessionLocal
            self._save_services()
            
            return {
                "success": True,
                "message": f"Backend service '{service_name}' created successfully",
                "service_id": service_id,
                "service": service_config
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _generate_models_from_schema(self, schema: Dict[str, Any], service_id: str) -> Dict[str, type]:
        """Generate SQLAlchemy models from schema definition"""
        models = {}
        
        for table_name, table_def in schema.items():
            # Create dynamic model class
            class_name = f"{table_name.capitalize()}Model"
            table_name_prefixed = f"{service_id}_{table_name}"
            
            # Define columns
            columns = {
                '__tablename__': table_name_prefixed,
                '__table_args__': {'extend_existing': True}
            }
            
            # Add id column (inherited from ServiceModel)
            # Add other columns from schema
            if "fields" in table_def:
                for field_name, field_def in table_def["fields"].items():
                    field_type = field_def.get("type", "string")
                    nullable = field_def.get("nullable", True)
                    
                    if field_type == "integer":
                        columns[field_name] = Column(Integer, nullable=nullable)
                    elif field_type == "string":
                        max_length = field_def.get("max_length", 255)
                        columns[field_name] = Column(String(max_length), nullable=nullable)
                    elif field_type == "text":
                        columns[field_name] = Column(Text, nullable=nullable)
                    elif field_type == "json":
                        columns[field_name] = Column(JSON, nullable=nullable)
                    elif field_type == "boolean":
                        columns[field_name] = Column(Boolean, nullable=nullable)
                    elif field_type == "datetime":
                        columns[field_name] = Column(DateTime(timezone=True), nullable=nullable)
            
            # Create model class dynamically
            model_class = type(class_name, (ServiceModel,), columns)
            models[table_name] = model_class
        
        return models
    
    def get_service(self, service_id: str) -> Optional[Dict[str, Any]]:
        """Get service configuration"""
        return self._services.get(service_id)
    
    def list_services(self) -> List[Dict[str, Any]]:
        """List all services"""
        return [
            {
                "service_id": service_id,
                "service_name": service.get("service_name", ""),
                "auth_enabled": service.get("auth_enabled", False),
                "api_url": service.get("api_url", ""),
                "created_at": service.get("created_at", "")
            }
            for service_id, service in self._services.items()
        ]
    
    def delete_service(self, service_id: str) -> bool:
        """Delete a service"""
        if service_id in self._services:
            # Drop tables if needed
            if service_id in self._engines:
                engine = self._engines[service_id]
                # Drop all tables with service prefix
                # Note: This is simplified - in production, be more careful
                ServiceBase.metadata.drop_all(engine)
                del self._engines[service_id]
            
            if service_id in self._sessions:
                del self._sessions[service_id]
            
            del self._services[service_id]
            self._save_services()
            return True
        return False
    
    def get_session(self, service_id: str) -> Optional[Session]:
        """Get database session for service"""
        if service_id in self._sessions:
            SessionLocal = self._sessions[service_id]
            return SessionLocal()
        return None
    
    def create_crud_endpoints(self, service_id: str, table_name: str) -> Dict[str, str]:
        """Generate CRUD endpoint URLs for a table"""
        base_url = f"/api/v1/databases/backend-as-service/{service_id}/{table_name}"
        return {
            "create": f"POST {base_url}",
            "read": f"GET {base_url}/{{id}}",
            "list": f"GET {base_url}",
            "update": f"PUT {base_url}/{{id}}",
            "delete": f"DELETE {base_url}/{{id}}"
        }

