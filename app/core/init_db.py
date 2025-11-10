"""
Initialize database and create necessary directories
"""
import os
from app.core.config import settings


def init_app():
    """Initialize application directories"""
    # Create upload directory if it doesn't exist
    upload_dir = settings.UPLOAD_DIR
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)
        print(f"Created upload directory: {upload_dir}")
    
    # Create other necessary directories
    directories = [
        "logs",
        "reports",
        "temp"
    ]
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"Created directory: {directory}")


if __name__ == "__main__":
    init_app()

