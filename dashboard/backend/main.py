from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import json
import asyncio
import logging
from typing import List
import uvicorn
from pathlib import Path

from tello_controller import TelloController
from video_service import VideoService

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global instances
tello_controller = None
video_service = None
active_connections: List[WebSocket] = []

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events"""
    global tello_controller, video_service
    
    # Startup
    try:
        logger.info("Initializing Tello controller...")
        tello_controller = TelloController()
        
        logger.info("Initializing video service...")
        video_service = VideoService()
        
        logger.info("Dashboard services initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize services: {e}")
    
    yield
    
    # Shutdown
    if tello_controller:
        await tello_controller.disconnect()
    if video_service:
        video_service.stop()
    logger.info("Dashboard services shut down")

app = FastAPI(
    title="DJI Tello Dashboard API", 
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.websocket("/ws/control")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time drone control"""
    await websocket.accept()
    active_connections.append(websocket)
    logger.info("WebSocket connection established")
    
    try:
        while True:
            data = await websocket.receive_text()
            command = json.loads(data)
            
            # Process the control command
            response = await process_control_command(command)
            
            # Send response back to client
            await websocket.send_text(json.dumps(response))
            
            # Broadcast status to all connected clients
            if response.get("broadcast", False):
                await broadcast_status()
                
    except WebSocketDisconnect:
        active_connections.remove(websocket)
        logger.info("WebSocket connection closed")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        if websocket in active_connections:
            active_connections.remove(websocket)

async def process_control_command(command: dict) -> dict:
    """Process incoming control commands"""
    global tello_controller
    
    if not tello_controller:
        return {"status": "error", "message": "Tello controller not initialized"}
    
    cmd_type = command.get("type")
    
    try:
        if cmd_type == "connect":
            success = await tello_controller.connect()
            return {
                "status": "success" if success else "error",
                "message": "Connected to drone" if success else "Failed to connect",
                "broadcast": True
            }
            
        elif cmd_type == "disconnect":
            await tello_controller.disconnect()
            return {"status": "success", "message": "Disconnected from drone", "broadcast": True}
            
        elif cmd_type == "takeoff":
            success = await tello_controller.takeoff()
            return {
                "status": "success" if success else "error",
                "message": "Takeoff initiated" if success else "Takeoff failed",
                "broadcast": True
            }
            
        elif cmd_type == "land":
            success = await tello_controller.land()
            return {
                "status": "success" if success else "error",
                "message": "Landing initiated" if success else "Landing failed",
                "broadcast": True
            }
            
        elif cmd_type == "emergency":
            await tello_controller.emergency_stop()
            return {"status": "success", "message": "Emergency stop activated", "broadcast": True}
            
        elif cmd_type == "move":
            direction = command.get("direction")
            speed = command.get("speed", 50)
            success = await tello_controller.move(direction, speed)
            return {
                "status": "success" if success else "error",
                "message": f"Move {direction}" if success else f"Move {direction} failed"
            }
            
        elif cmd_type == "rotate":
            direction = command.get("direction")  # "cw" or "ccw"
            angle = command.get("angle", 90)
            success = await tello_controller.rotate(direction, angle)
            return {
                "status": "success" if success else "error",
                "message": f"Rotate {direction}" if success else f"Rotate {direction} failed"
            }
            
        elif cmd_type == "flip":
            direction = command.get("direction")
            success = await tello_controller.flip(direction)
            return {
                "status": "success" if success else "error",
                "message": f"Flip {direction}" if success else f"Flip {direction} failed"
            }
            
        elif cmd_type == "set_speed":
            speed = command.get("speed", 10)
            success = await tello_controller.set_speed(speed)
            return {
                "status": "success" if success else "error",
                "message": f"Speed set to {speed}" if success else "Failed to set speed"
            }
            
        else:
            return {"status": "error", "message": f"Unknown command type: {cmd_type}"}
            
    except Exception as e:
        logger.error(f"Error processing command {cmd_type}: {e}")
        return {"status": "error", "message": str(e)}

async def broadcast_status():
    """Broadcast current status to all connected clients"""
    if not tello_controller:
        return
        
    status = await get_drone_status()
    message = json.dumps({"type": "status_update", "data": status})
    
    # Remove disconnected clients
    disconnected = []
    for connection in active_connections:
        try:
            await connection.send_text(message)
        except:
            disconnected.append(connection)
    
    for conn in disconnected:
        active_connections.remove(conn)

@app.get("/api/status")
async def get_status():
    """Get current system and drone status"""
    return await get_drone_status()

async def get_drone_status():
    """Get comprehensive drone status"""
    global tello_controller, video_service
    
    status = {
        "drone": {
            "connected": False,
            "flying": False,
            "battery": 0,
            "temperature": 0,
            "height": 0,
            "speed": 10
        },
        "video": {
            "streaming": False,
            "fps": 0
        },
        "system": {
            "active_connections": len(active_connections)
        }
    }
    
    if tello_controller and tello_controller.is_connected():
        try:
            status["drone"]["connected"] = True
            status["drone"]["flying"] = tello_controller.is_flying()
            status["drone"]["battery"] = tello_controller.get_battery()
            status["drone"]["temperature"] = tello_controller.get_temperature()
            status["drone"]["height"] = tello_controller.get_height()
            status["drone"]["speed"] = tello_controller.get_speed()
        except Exception as e:
            logger.error(f"Error getting drone status: {e}")
    
    if video_service:
        status["video"]["streaming"] = video_service.is_streaming()
        status["video"]["fps"] = video_service.get_fps()
    
    return status

@app.get("/api/video/stream")
async def get_video_stream():
    """Get video stream URL"""
    global video_service
    if video_service and video_service.is_streaming():
        return {"stream_url": "/video/feed"}
    return {"error": "Video stream not available"}

@app.get("/video/feed")
async def video_feed():
    """Video streaming endpoint"""
    global video_service
    if not video_service:
        raise HTTPException(status_code=503, detail="Video service not available")
    
    return video_service.get_stream_response()

# Mount static files (frontend)
frontend_path = Path(__file__).parent.parent / "frontend"
if frontend_path.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_path)), name="static")
    
    @app.get("/", response_class=HTMLResponse)
    async def root():
        """Serve the main dashboard page"""
        index_path = frontend_path / "index.html"
        if index_path.exists():
            return HTMLResponse(content=index_path.read_text(encoding='utf-8'), status_code=200)
        return HTMLResponse(content="<h1>Dashboard frontend not found</h1>", status_code=404)

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )