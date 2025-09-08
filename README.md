# 🚁 Tello Drone Dashboard

A comprehensive web-based control dashboard for DJI Tello drones with real-time video streaming, keyboard/touch controls, and Progressive Web App (PWA) capabilities.

![Dashboard Screenshot](docs/dashboard.png)

## 🌟 Features

### 🎮 Dual Control Modes
- **Desktop**: Full keyboard controls with WASD movement and dedicated flight keys
- **Mobile**: Touch-based virtual joystick with responsive design

### 📹 Live Video Streaming
- Real-time camera feed from Tello's onboard camera
- Snapshot capture functionality
- Fullscreen modal view
- Automatic retry and error handling

### 🕹️ Comprehensive Flight Controls
- Connect/Disconnect from drone
- Takeoff and landing commands
- Emergency stop functionality
- 6-axis movement control (forward/back, left/right, up/down, rotate)
- Advanced maneuvers (flips in all directions)
- Adjustable speed control

### 📱 Progressive Web App (PWA)
- Install on mobile devices as native app
- Offline capability planning
- Native mobile experience

### ⚡ Real-time Communication
- WebSocket-based control with sub-second latency
- Live status updates (battery, height, temperature)
- Activity logging with timestamps
- Toast notifications for user feedback

## 🏗️ Architecture

### Backend (`dashboard/backend/`)
Built with **FastAPI** and **WebSocket** technology:

- **`main.py`**: FastAPI server with WebSocket endpoints
- **`tello_controller.py`**: DJI Tello drone integration using djitellopy
- **`video_service.py`**: Video streaming service with OpenCV
- **`requirements.txt`**: Python dependencies

### Frontend (`dashboard/frontend/`)
Modern web technologies with responsive design:

- **`index.html`**: Main dashboard interface
- **`css/main.css`**: Responsive styling for desktop and mobile
- **`js/controls.js`**: Main WebSocket control system
- **`js/keyboard.js`**: Desktop keyboard controls
- **`js/touch.js`**: Mobile touch/joystick controls
- **`js/video.js`**: Video streaming and snapshot functionality
- **`manifest.json`**: PWA configuration

### Test Scripts (`/`)
- **`test1.py`**: Basic flight with live video feed
- **`test2.py`**: Simple takeoff, rotate, and land sequence
- **`test3.py`**: Takeoff, backward movement, and land

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- DJI Tello drone
- WiFi connection to Tello network

### Installation

1. **Clone the repository**:
   ```bash
   cd /mnt/c/dev/airargus
   ```

2. **Install Python dependencies**:
   ```bash
   cd dashboard/backend
   pip install -r requirements.txt
   ```

3. **Connect to Tello WiFi**:
   - Turn on your Tello drone
   - Connect your computer to the Tello WiFi network (usually named "TELLO-XXXXXX")

### Running the Dashboard

1. **Start the backend server**:
   ```bash
   cd dashboard/backend
   python main.py
   ```

2. **Access the dashboard**:
   - Open your web browser
   - Navigate to `http://localhost:8000`
   - The dashboard will automatically detect your device type (desktop/mobile)

### Quick Test Flight

1. Click **"Connect"** to establish connection with the drone
2. Once connected, click **"Take Off"** to launch the drone
3. Use controls to fly:
   - **Desktop**: WASD keys for movement, QE for rotation, RF for up/down
   - **Mobile**: Touch and drag the virtual joystick
4. Click **"Start Video"** to begin live video streaming
5. Click **"Land"** when finished flying

## 🎮 Controls Reference

### Desktop Keyboard Controls
| Key | Action |
|-----|--------|
| **W/S** | Forward/Backward |
| **A/D** | Left/Right |
| **Q/E** | Rotate Left/Right |
| **R/F** | Up/Down |
| **T** | Take Off |
| **L** | Land |
| **G/Space** | Emergency Stop |
| **1/2/3/4** | Flip Forward/Back/Left/Right |
| **-/=** | Decrease/Increase Speed |
| **H** | Show Help |

### Mobile Touch Controls
- **Virtual Joystick**: Drag to control movement direction
- **Touch Buttons**: Tap for takeoff, landing, emergency stop
- **Speed Slider**: Adjust movement speed
- **Video**: Tap to view fullscreen

### Safety Features
- **Emergency Stop**: Immediately stops all motors (Space key or button)
- **Connection Monitoring**: Automatic reconnection attempts
- **Battery Monitoring**: Low battery warnings
- **Error Handling**: Comprehensive error logging and user notifications

## 🔧 Development

### Project Structure
```
/mnt/c/dev/airargus/
├── dashboard/
│   ├── backend/
│   │   ├── main.py              # FastAPI server
│   │   ├── tello_controller.py  # Drone control logic
│   │   ├── video_service.py     # Video streaming
│   │   └── requirements.txt     # Dependencies
│   └── frontend/
│       ├── index.html           # Main dashboard
│       ├── css/main.css         # Responsive styling
│       ├── js/
│       │   ├── controls.js      # WebSocket control system
│       │   ├── keyboard.js      # Keyboard controls
│       │   ├── touch.js         # Touch/joystick controls
│       │   └── video.js         # Video streaming
│       └── manifest.json        # PWA configuration
├── test1.py                     # Test flight with video
├── test2.py                     # Simple flight test
├── test3.py                     # Movement test
├── README.md                    # This file
└── CLAUDE.md                    # Development guidelines
```

### Running Tests
```bash
# Test basic flight
python test1.py

# Test simple maneuvers
python test2.py

# Test movement
python test3.py
```

### Development Server
For development with auto-reload:
```bash
cd dashboard/backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### API Endpoints

#### WebSocket
- **`/ws/control`**: Real-time drone control WebSocket

#### HTTP
- **`GET /`**: Main dashboard interface
- **`GET /api/status`**: Drone and system status
- **`GET /video/feed`**: Live video stream
- **`GET /static/*`**: Static frontend files

#### WebSocket Commands
```json
// Connect to drone
{"type": "connect"}

// Take off
{"type": "takeoff"}

// Move drone
{"type": "move", "direction": "forward", "speed": 30}

// Rotate drone  
{"type": "rotate", "direction": "cw", "angle": 90}

// Land
{"type": "land"}

// Emergency stop
{"type": "emergency"}
```

## 🛠️ Technology Stack

### Backend
- **FastAPI**: Modern, fast web framework
- **WebSockets**: Real-time communication
- **djitellopy**: DJI Tello drone control library
- **OpenCV**: Video processing and streaming
- **asyncio**: Asynchronous programming

### Frontend  
- **Vanilla JavaScript**: No framework dependencies
- **CSS Grid/Flexbox**: Responsive layout
- **WebSocket API**: Real-time communication
- **Progressive Web App**: Native app experience
- **Touch Events**: Mobile gesture support

## 🔒 Safety Guidelines

⚠️ **Important Safety Information**:

1. **Always fly in open areas** away from people and obstacles
2. **Monitor battery levels** - land when battery is low (< 20%)
3. **Keep drone in sight** at all times during flight
4. **Use Emergency Stop** if drone behaves unexpectedly
5. **Check local regulations** before flying
6. **Practice in safe environment** before using advanced features

## 📋 Troubleshooting

### Connection Issues
- Ensure computer is connected to Tello WiFi network
- Try disconnecting and reconnecting to drone
- Restart the dashboard application

### Video Stream Problems
- Check that drone is connected and powered on
- Try stopping and starting video stream
- Refresh the browser page

### Control Responsiveness
- Check WebSocket connection status
- Monitor network latency
- Ensure drone has sufficient battery

### Mobile Interface Issues
- Try refreshing the page
- Check that touch events are enabled
- Ensure screen is not locked/dimmed

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit your changes: `git commit -m 'Add amazing feature'`
4. Push to the branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **DJITelloPy**: Python library for Tello drone control
- **FastAPI**: For the excellent web framework
- **DJI**: For creating the Tello drone platform
- **OpenCV**: For video processing capabilities

## 📞 Support

For issues, questions, or contributions:
- Create an issue in the GitHub repository
- Check the troubleshooting section above
- Review the CLAUDE.md file for development guidance

---

**Happy Flying! 🚁**