/**
 * Main drone control system using WebSocket communication
 */

window.DroneControls = (function() {
    let ws = null;
    let isConnected = false;
    let reconnectAttempts = 0;
    const maxReconnectAttempts = 5;
    const reconnectDelay = 3000;
    
    // DOM elements
    let elements = {};
    
    // State tracking
    let droneState = {
        connected: false,
        flying: false,
        battery: 0,
        temperature: 0,
        height: 0,
        speed: 30,
        videoStreaming: false
    };
    
    /**
     * Initialize the control system
     */
    function init() {
        console.log('Initializing Drone Controls...');
        
        // Cache DOM elements
        cacheElements();
        
        // Set up event listeners
        setupEventListeners();
        
        // Initialize WebSocket connection
        connectWebSocket();
        
        // Set up periodic status updates
        setInterval(updateUI, 1000);
        
        console.log('Drone Controls initialized');
    }
    
    /**
     * Cache frequently used DOM elements
     */
    function cacheElements() {
        elements = {
            // Connection controls
            connectBtn: document.getElementById('connect-btn'),
            disconnectBtn: document.getElementById('disconnect-btn'),
            
            // Flight controls
            takeoffBtn: document.getElementById('takeoff-btn'),
            landBtn: document.getElementById('land-btn'),
            emergencyBtn: document.getElementById('emergency-btn'),
            
            // Advanced controls
            flipForward: document.getElementById('flip-forward'),
            flipBack: document.getElementById('flip-back'),
            flipLeft: document.getElementById('flip-left'),
            flipRight: document.getElementById('flip-right'),
            
            // Speed controls
            movementSpeed: document.getElementById('movement-speed'),
            movementSpeedValue: document.getElementById('movement-speed-value'),
            
            // Status elements
            connectionStatus: document.getElementById('connection-status'),
            droneStatus: document.getElementById('drone-status'),
            batteryStatus: document.getElementById('battery-status'),
            videoStatus: document.getElementById('video-status'),
            
            statusBattery: document.getElementById('status-battery'),
            statusHeight: document.getElementById('status-height'),
            statusTemperature: document.getElementById('status-temperature'),
            statusSpeed: document.getElementById('status-speed'),
            
            // Activity log
            activityLog: document.getElementById('activity-log')
        };
    }
    
    /**
     * Set up event listeners for controls
     */
    function setupEventListeners() {
        // Connection controls
        elements.connectBtn.addEventListener('click', connectDrone);
        elements.disconnectBtn.addEventListener('click', disconnectDrone);
        
        // Flight controls
        elements.takeoffBtn.addEventListener('click', takeoff);
        elements.landBtn.addEventListener('click', land);
        elements.emergencyBtn.addEventListener('click', emergencyStop);
        
        // Advanced controls
        elements.flipForward.addEventListener('click', () => flip('f'));
        elements.flipBack.addEventListener('click', () => flip('b'));
        elements.flipLeft.addEventListener('click', () => flip('l'));
        elements.flipRight.addEventListener('click', () => flip('r'));
        
        // Speed control
        elements.movementSpeed.addEventListener('input', updateMovementSpeed);
        elements.movementSpeed.addEventListener('change', setDroneSpeed);
    }
    
    /**
     * Connect to WebSocket server
     */
    function connectWebSocket() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/ws/control`;
        
        try {
            ws = new WebSocket(wsUrl);
            
            ws.onopen = function(event) {
                console.log('WebSocket connected');
                isConnected = true;
                reconnectAttempts = 0;
                updateConnectionStatus(true);
                logActivity('WebSocket connected', 'success');
            };
            
            ws.onmessage = function(event) {
                handleWebSocketMessage(event.data);
            };
            
            ws.onclose = function(event) {
                console.log('WebSocket disconnected:', event.code, event.reason);
                isConnected = false;
                updateConnectionStatus(false);
                logActivity('WebSocket disconnected', 'warning');
                
                // Attempt to reconnect
                if (reconnectAttempts < maxReconnectAttempts) {
                    setTimeout(reconnectWebSocket, reconnectDelay);
                }
            };
            
            ws.onerror = function(error) {
                console.error('WebSocket error:', error);
                logActivity('WebSocket error occurred', 'error');
            };
            
        } catch (error) {
            console.error('Failed to create WebSocket connection:', error);
            logActivity('Failed to connect to server', 'error');
        }
    }
    
    /**
     * Attempt to reconnect WebSocket
     */
    function reconnectWebSocket() {
        reconnectAttempts++;
        console.log(`Attempting to reconnect (${reconnectAttempts}/${maxReconnectAttempts})...`);
        logActivity(`Reconnecting... (${reconnectAttempts}/${maxReconnectAttempts})`, 'warning');
        connectWebSocket();
    }
    
    /**
     * Handle incoming WebSocket messages
     */
    function handleWebSocketMessage(data) {
        try {
            const message = JSON.parse(data);
            
            if (message.type === 'status_update') {
                updateDroneState(message.data);
            } else {
                // Handle command responses
                if (message.status === 'success') {
                    logActivity(message.message, 'success');
                } else if (message.status === 'error') {
                    logActivity(`Error: ${message.message}`, 'error');
                } else {
                    logActivity(message.message || 'Command executed');
                }
            }
            
        } catch (error) {
            console.error('Error parsing WebSocket message:', error);
        }
    }
    
    /**
     * Send command to drone via WebSocket
     */
    function sendCommand(command) {
        if (!isConnected || !ws) {
            logActivity('Not connected to server', 'error');
            showToast('Not connected to server', 'error');
            return;
        }
        
        try {
            ws.send(JSON.stringify(command));
            console.log('Command sent:', command);
        } catch (error) {
            console.error('Error sending command:', error);
            logActivity('Failed to send command', 'error');
        }
    }
    
    /**
     * Connect to drone
     */
    function connectDrone() {
        logActivity('Connecting to drone...');
        sendCommand({ type: 'connect' });
    }
    
    /**
     * Disconnect from drone
     */
    function disconnectDrone() {
        logActivity('Disconnecting from drone...');
        sendCommand({ type: 'disconnect' });
    }
    
    /**
     * Take off drone
     */
    function takeoff() {
        if (!droneState.connected) {
            showToast('Drone not connected', 'error');
            return;
        }
        
        logActivity('Initiating takeoff...');
        sendCommand({ type: 'takeoff' });
    }
    
    /**
     * Land drone
     */
    function land() {
        if (!droneState.connected) {
            showToast('Drone not connected', 'error');
            return;
        }
        
        logActivity('Initiating landing...');
        sendCommand({ type: 'land' });
    }
    
    /**
     * Emergency stop
     */
    function emergencyStop() {
        logActivity('EMERGENCY STOP ACTIVATED!', 'error');
        sendCommand({ type: 'emergency' });
        showToast('EMERGENCY STOP!', 'error');
    }
    
    /**
     * Move drone in specified direction
     */
    function moveDrone(direction, distance = 20) {
        if (!droneState.connected || !droneState.flying) {
            return;
        }
        
        sendCommand({
            type: 'move',
            direction: direction,
            speed: distance
        });
    }
    
    /**
     * Rotate drone
     */
    function rotateDrone(direction, angle = 90) {
        if (!droneState.connected || !droneState.flying) {
            return;
        }
        
        sendCommand({
            type: 'rotate',
            direction: direction,
            angle: angle
        });
    }
    
    /**
     * Flip drone
     */
    function flip(direction) {
        if (!droneState.connected || !droneState.flying) {
            showToast('Drone must be flying to flip', 'error');
            return;
        }
        
        sendCommand({
            type: 'flip',
            direction: direction
        });
    }
    
    /**
     * Update movement speed display
     */
    function updateMovementSpeed() {
        const speed = elements.movementSpeed.value;\n        elements.movementSpeedValue.textContent = speed;\n        droneState.speed = parseInt(speed);\n    }\n    \n    /**\n     * Set drone speed\n     */\n    function setDroneSpeed() {\n        const speed = parseInt(elements.movementSpeed.value);\n        sendCommand({\n            type: 'set_speed',\n            speed: speed\n        });\n    }\n    \n    /**\n     * Update drone state from server\n     */\n    function updateDroneState(data) {\n        if (data.drone) {\n            droneState.connected = data.drone.connected;\n            droneState.flying = data.drone.flying;\n            droneState.battery = data.drone.battery;\n            droneState.temperature = data.drone.temperature;\n            droneState.height = data.drone.height;\n            droneState.speed = data.drone.speed;\n        }\n        \n        if (data.video) {\n            droneState.videoStreaming = data.video.streaming;\n        }\n        \n        updateUI();\n    }\n    \n    /**\n     * Update UI elements based on current state\n     */\n    function updateUI() {\n        // Update connection status\n        if (droneState.connected) {\n            elements.connectionStatus.className = 'status-item connected';\n            elements.connectionStatus.querySelector('.status-text').textContent = 'Connected';\n            elements.connectBtn.disabled = true;\n            elements.disconnectBtn.disabled = false;\n        } else {\n            elements.connectionStatus.className = 'status-item disconnected';\n            elements.connectionStatus.querySelector('.status-text').textContent = 'Disconnected';\n            elements.connectBtn.disabled = false;\n            elements.disconnectBtn.disabled = true;\n        }\n        \n        // Update drone status\n        if (droneState.flying) {\n            elements.droneStatus.className = 'status-item flying';\n            elements.droneStatus.querySelector('.status-text').textContent = 'Flying';\n            elements.takeoffBtn.disabled = true;\n            elements.landBtn.disabled = false;\n        } else {\n            elements.droneStatus.className = 'status-item';\n            elements.droneStatus.querySelector('.status-text').textContent = droneState.connected ? 'Landed' : 'Not Flying';\n            elements.takeoffBtn.disabled = !droneState.connected;\n            elements.landBtn.disabled = true;\n        }\n        \n        // Update battery status\n        const batteryClass = droneState.battery < 20 ? 'low-battery' : '';\n        elements.batteryStatus.className = `status-item ${batteryClass}`;\n        elements.batteryStatus.querySelector('.status-text').textContent = `${droneState.battery}%`;\n        \n        // Update video status\n        elements.videoStatus.querySelector('.status-text').textContent = droneState.videoStreaming ? 'Streaming' : 'No Video';\n        \n        // Update detailed status\n        elements.statusBattery.textContent = `${droneState.battery}%`;\n        elements.statusHeight.textContent = `${droneState.height}cm`;\n        elements.statusTemperature.textContent = `${droneState.temperature}°C`;\n        elements.statusSpeed.textContent = droneState.speed;\n        \n        // Update control availability\n        const canFly = droneState.connected && droneState.flying;\n        elements.emergencyBtn.disabled = !droneState.connected;\n        elements.flipForward.disabled = !canFly;\n        elements.flipBack.disabled = !canFly;\n        elements.flipLeft.disabled = !canFly;\n        elements.flipRight.disabled = !canFly;\n    }\n    \n    /**\n     * Update connection status indicator\n     */\n    function updateConnectionStatus(connected) {\n        const status = connected ? 'Connected to server' : 'Disconnected from server';\n        const type = connected ? 'success' : 'error';\n        \n        // Don't log if state hasn't changed\n        if (connected !== isConnected) {\n            logActivity(status, type);\n        }\n    }\n    \n    /**\n     * Add entry to activity log\n     */\n    function logActivity(message, type = 'info') {\n        const timestamp = new Date().toLocaleTimeString();\n        const logEntry = document.createElement('p');\n        logEntry.className = `log-entry ${type}`;\n        logEntry.textContent = `[${timestamp}] ${message}`;\n        \n        elements.activityLog.insertBefore(logEntry, elements.activityLog.firstChild);\n        \n        // Keep only last 50 entries\n        while (elements.activityLog.children.length > 50) {\n            elements.activityLog.removeChild(elements.activityLog.lastChild);\n        }\n    }\n    \n    /**\n     * Show toast notification\n     */\n    function showToast(message, type = 'info') {\n        const toast = document.createElement('div');\n        toast.className = `toast ${type}`;\n        toast.textContent = message;\n        \n        const container = document.getElementById('toast-container');\n        container.appendChild(toast);\n        \n        // Remove toast after 4 seconds\n        setTimeout(() => {\n            toast.classList.add('fade-out');\n            setTimeout(() => {\n                if (container.contains(toast)) {\n                    container.removeChild(toast);\n                }\n            }, 300);\n        }, 4000);\n    }\n    \n    /**\n     * Get current drone state\n     */\n    function getDroneState() {\n        return { ...droneState };\n    }\n    \n    /**\n     * Check if WebSocket is connected\n     */\n    function isWebSocketConnected() {\n        return isConnected && ws && ws.readyState === WebSocket.OPEN;\n    }\n    \n    // Public API\n    return {\n        init,\n        moveDrone,\n        rotateDrone,\n        getDroneState,\n        isWebSocketConnected,\n        sendCommand,\n        showToast,\n        logActivity\n    };\n})();