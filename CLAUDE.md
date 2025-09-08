# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview
This repo contains a browser-based control dashboard for DJI Tello drones with real-time video streaming and dual control modes (keyboard/touch). The main project is in `dashboard/` directory with FastAPI backend and responsive web frontend. The root also contains working test scripts for basic drone operations.

## Code Architecture

### Dashboard Structure
- `dashboard/backend/`: FastAPI server with WebSocket support for real-time drone control
  - `main.py`: Main server with WebSocket endpoints and static file serving
  - `tello_controller.py`: DJI Tello integration using djitellopy with async support
  - `video_service.py`: Video streaming service using OpenCV and threading
  - `requirements.txt`: Python dependencies

- `dashboard/frontend/`: Modern web interface with PWA capabilities
  - `index.html`: Main dashboard with responsive design
  - `css/main.css`: Comprehensive styling for desktop/mobile with CSS Grid/Flexbox
  - `js/controls.js`: WebSocket-based control system with state management
  - `js/keyboard.js`: Desktop keyboard controls with continuous movement
  - `js/touch.js`: Mobile virtual joystick with touch/gesture support
  - `js/video.js`: Live video streaming with snapshot functionality
  - `manifest.json`: Progressive Web App configuration

### Test Scripts (Root Directory)
- `test1.py`: Basic flight test with live video streaming
- `test2.py`: Simple takeoff, rotate, and land sequence  
- `test3.py`: Takeoff with backward movement test

## Development Commands

### Running the Dashboard
```bash
# Install dependencies
cd dashboard/backend
pip install -r requirements.txt

# Start development server (with auto-reload)
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Start production server
python main.py
```

### Quick Testing
```bash
# Test basic drone operations
python test1.py  # Flight with video
python test2.py  # Simple maneuvers
python test3.py  # Movement test
```

### Development Setup
- Connect computer to Tello WiFi network (TELLO-XXXXXX)
- Backend runs on `http://localhost:8000` 
- WebSocket endpoint: `ws://localhost:8000/ws/control`
- Video stream: `http://localhost:8000/video/feed`

## Key Dependencies
- **Backend**: FastAPI, djitellopy, OpenCV, WebSockets, uvicorn
- **Frontend**: Vanilla JavaScript (no frameworks), Progressive Web App APIs
- **Drone Control**: djitellopy library for DJI Tello communication
- **Video**: OpenCV for camera streaming and image processing

## API Structure

### WebSocket Commands (JSON)
```json
{"type": "connect"}                              // Connect to drone
{"type": "takeoff"}                             // Take off
{"type": "land"}                                // Land
{"type": "emergency"}                           // Emergency stop
{"type": "move", "direction": "forward", "speed": 30}  // Movement
{"type": "rotate", "direction": "cw", "angle": 90}     // Rotation
{"type": "flip", "direction": "f"}              // Flips
{"type": "set_speed", "speed": 50}              // Speed control
```

### REST Endpoints
- `GET /`: Main dashboard interface
- `GET /api/status`: Drone status (battery, height, temperature, connection)
- `GET /video/feed`: Live video stream (multipart/x-mixed-replace)
- `GET /static/*`: Frontend static files

## Control Modes
- **Desktop**: Full keyboard controls (WASD movement, QE rotation, T takeoff, L land, Space emergency)
- **Mobile**: Touch-based virtual joystick with gesture support
- **Both**: WebSocket real-time communication with <100ms latency

## Safety Features
- Emergency stop (Space key or button)
- Battery monitoring with low-battery warnings
- Connection state tracking with auto-reconnect
- Error handling with user notifications
- Activity logging with timestamps







