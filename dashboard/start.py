#!/usr/bin/env python3
"""
Startup script for Tello Dashboard
This script handles initial setup and starts the FastAPI server
"""

import os
import sys
import logging
from pathlib import Path

# Add the backend directory to Python path
backend_dir = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_dir))

# Change to backend directory
os.chdir(backend_dir)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def check_dependencies():
    """Check if required dependencies are installed"""
    required_packages = [
        'fastapi',
        'uvicorn',
        'websockets',
        'djitellopy',
        'cv2',  # opencv-python
        'numpy'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'cv2':
                import cv2
            else:
                __import__(package)
            logger.info(f"✓ {package} is installed")
        except ImportError:
            missing_packages.append(package)
            logger.error(f"✗ {package} is missing")
    
    if missing_packages:
        logger.error(f"Missing packages: {missing_packages}")
        logger.error("Please install missing packages with: pip install -r requirements.txt")
        return False
    
    logger.info("All required packages are installed!")
    return True

def check_frontend():
    """Check if frontend files exist"""
    frontend_path = Path(__file__).parent / "frontend"
    required_files = [
        "index.html",
        "css/main.css",
        "js/controls.js",
        "js/keyboard.js",
        "js/touch.js",
        "js/video.js"
    ]
    
    missing_files = []
    
    for file_path in required_files:
        full_path = frontend_path / file_path
        if full_path.exists():
            logger.info(f"✓ {file_path} exists")
        else:
            missing_files.append(file_path)
            logger.error(f"✗ {file_path} is missing")
    
    if missing_files:
        logger.error(f"Missing frontend files: {missing_files}")
        return False
    
    logger.info("All frontend files are present!")
    return True

def start_server():
    """Start the FastAPI server"""
    logger.info("Starting Tello Dashboard...")
    logger.info("Server will be available at: http://localhost:8000")
    logger.info("Press Ctrl+C to stop the server")
    
    try:
        import uvicorn
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Failed to start server: {e}")
        raise

def main():
    """Main startup function"""
    logger.info("=" * 50)
    logger.info("🚁 TELLO DASHBOARD STARTUP")
    logger.info("=" * 50)
    
    # Check dependencies
    logger.info("Checking dependencies...")
    if not check_dependencies():
        sys.exit(1)
    
    # Check frontend files
    logger.info("Checking frontend files...")
    if not check_frontend():
        sys.exit(1)
    
    # Start server
    logger.info("Starting server...")
    start_server()

if __name__ == "__main__":
    main()