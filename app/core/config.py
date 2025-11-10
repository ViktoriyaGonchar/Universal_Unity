"""
Application configuration
"""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings"""
    
    # App settings
    APP_NAME: str = "Universal Unity"
    DEBUG: bool = False
    SECRET_KEY: str = "your-secret-key-change-in-production"
    
    # Database
    DATABASE_URL: str = "postgresql://user:password@localhost/universal_unity"
    MONGODB_URL: str = "mongodb://localhost:27017/universal_unity"
    REDIS_URL: str = "redis://localhost:6379/0"
    NEO4J_URL: str = "bolt://localhost:7687"
    NEO4J_USER: str = "neo4j"
    NEO4J_PASSWORD: str = "password"
    
    # CORS
    CORS_ORIGINS: List[str] = ["*"]
    
    # AI Settings
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""
    
    # Security
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALGORITHM: str = "HS256"
    
    # File storage
    UPLOAD_DIR: str = "./uploads"
    MAX_UPLOAD_SIZE: int = 100 * 1024 * 1024  # 100MB
    
    # BrowserAutomator settings
    BROWSER_AUTOMATOR_TIMEOUT: int = 30000  # 30 seconds
    BROWSER_AUTOMATOR_HEADLESS: bool = True
    BROWSER_AUTOMATOR_VIEWPORT_WIDTH: int = 1920
    BROWSER_AUTOMATOR_VIEWPORT_HEIGHT: int = 1080
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

