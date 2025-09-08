import asyncio
import logging
from typing import Optional
from djitellopy import Tello
import time
import threading
from contextlib import suppress

logger = logging.getLogger(__name__)

class TelloController:
    """Controller class for DJI Tello drone operations"""
    
    def __init__(self):
        self.tello: Optional[Tello] = None
        self._connected = False
        self._flying = False
        self._speed = 10
        self._lock = threading.Lock()
        
        # Suppress UTF-8 decode errors from djitellopy
        tello_logger = logging.getLogger("djitellopy")
        tello_logger.addFilter(self._utf8_error_filter)
        
    def _utf8_error_filter(self, record):
        """Filter out UTF-8 decode error messages"""
        return "'utf-8' codec can't decode" not in record.getMessage()
    
    async def connect(self) -> bool:
        """Connect to the Tello drone"""
        try:
            with self._lock:
                if self._connected:
                    logger.info("Already connected to Tello")
                    return True
                
                logger.info("Attempting to connect to Tello...")
                self.tello = Tello()
                
                # Run blocking connect in thread pool
                loop = asyncio.get_event_loop()
                await loop.run_in_executor(
                    None, 
                    lambda: self.tello.connect()
                )
                
                # Test connection with battery check
                battery = await loop.run_in_executor(None, self.tello.get_battery)
                
                self._connected = True
                logger.info(f"Successfully connected to Tello (Battery: {battery}%)")
                return True
                
        except Exception as e:
            logger.error(f"Failed to connect to Tello: {e}")
            self.tello = None
            self._connected = False
            return False
    
    async def disconnect(self):
        """Disconnect from the Tello drone"""
        try:
            with self._lock:
                if self.tello and self._connected:
                    if self._flying:
                        logger.info("Landing drone before disconnect...")
                        await self.land()
                    
                    loop = asyncio.get_event_loop()
                    await loop.run_in_executor(None, self.tello.end)
                    
                    self.tello = None
                    self._connected = False
                    self._flying = False
                    logger.info("Disconnected from Tello")
                    
        except Exception as e:
            logger.error(f"Error during disconnect: {e}")
            self.tello = None
            self._connected = False
            self._flying = False
    
    def is_connected(self) -> bool:
        """Check if connected to drone"""
        return self._connected and self.tello is not None
    
    def is_flying(self) -> bool:
        """Check if drone is currently flying"""
        return self._flying
    
    async def takeoff(self) -> bool:
        """Take off the drone"""
        if not self.is_connected():
            logger.error("Not connected to Tello")
            return False
        
        if self._flying:
            logger.warning("Drone is already flying")
            return True
        
        try:
            logger.info("Taking off...")
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self.tello.takeoff)
            self._flying = True
            logger.info("Takeoff successful")
            return True
            
        except Exception as e:
            logger.error(f"Takeoff failed: {e}")
            return False
    
    async def land(self) -> bool:
        """Land the drone"""
        if not self.is_connected():
            logger.error("Not connected to Tello")
            return False
        
        if not self._flying:
            logger.warning("Drone is not flying")
            return True
        
        try:
            logger.info("Landing...")
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self.tello.land)
            self._flying = False
            logger.info("Landing successful")
            return True
            
        except Exception as e:
            logger.error(f"Landing failed: {e}")
            return False
    
    async def emergency_stop(self):
        """Emergency stop - immediately stop all motors"""
        if not self.is_connected():
            logger.error("Not connected to Tello")
            return
        
        try:
            logger.warning("EMERGENCY STOP activated!")
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self.tello.emergency)
            self._flying = False
            
        except Exception as e:
            logger.error(f"Emergency stop failed: {e}")
    
    async def move(self, direction: str, distance: int = 20) -> bool:
        """Move the drone in specified direction"""
        if not self.is_connected() or not self._flying:
            logger.error("Drone not connected or not flying")
            return False
        
        try:
            loop = asyncio.get_event_loop()
            
            if direction == "forward":
                await loop.run_in_executor(None, self.tello.move_forward, distance)
            elif direction == "backward":
                await loop.run_in_executor(None, self.tello.move_back, distance)
            elif direction == "left":
                await loop.run_in_executor(None, self.tello.move_left, distance)
            elif direction == "right":
                await loop.run_in_executor(None, self.tello.move_right, distance)
            elif direction == "up":
                await loop.run_in_executor(None, self.tello.move_up, distance)
            elif direction == "down":
                await loop.run_in_executor(None, self.tello.move_down, distance)
            else:
                logger.error(f"Invalid direction: {direction}")
                return False
            
            logger.info(f"Moved {direction} {distance}cm")
            return True
            
        except Exception as e:
            logger.error(f"Move {direction} failed: {e}")
            return False
    
    async def rotate(self, direction: str, angle: int = 90) -> bool:
        """Rotate the drone"""
        if not self.is_connected() or not self._flying:
            logger.error("Drone not connected or not flying")
            return False
        
        try:
            loop = asyncio.get_event_loop()
            
            if direction == "cw":
                await loop.run_in_executor(None, self.tello.rotate_clockwise, angle)
            elif direction == "ccw":
                await loop.run_in_executor(None, self.tello.rotate_counter_clockwise, angle)
            else:
                logger.error(f"Invalid rotation direction: {direction}")
                return False
            
            logger.info(f"Rotated {direction} {angle}°")
            return True
            
        except Exception as e:
            logger.error(f"Rotate {direction} failed: {e}")
            return False
    
    async def flip(self, direction: str) -> bool:
        """Perform a flip"""
        if not self.is_connected() or not self._flying:
            logger.error("Drone not connected or not flying")
            return False
        
        try:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self.tello.flip, direction)
            logger.info(f"Flipped {direction}")
            return True
            
        except Exception as e:
            logger.error(f"Flip {direction} failed: {e}")
            return False
    
    async def set_speed(self, speed: int) -> bool:
        """Set drone speed (10-100)"""
        if not self.is_connected():
            logger.error("Not connected to Tello")
            return False
        
        try:
            speed = max(10, min(100, speed))  # Clamp to valid range
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self.tello.set_speed, speed)
            self._speed = speed
            logger.info(f"Speed set to {speed}")
            return True
            
        except Exception as e:
            logger.error(f"Set speed failed: {e}")
            return False
    
    def get_battery(self) -> int:
        """Get battery level"""
        if not self.is_connected():
            return 0
        
        try:
            return self.tello.get_battery()
        except Exception as e:
            logger.error(f"Failed to get battery: {e}")
            return 0
    
    def get_temperature(self) -> int:
        """Get drone temperature"""
        if not self.is_connected():
            return 0
        
        try:
            return self.tello.get_temperature()
        except Exception as e:
            logger.error(f"Failed to get temperature: {e}")
            return 0
    
    def get_height(self) -> int:
        """Get current height"""
        if not self.is_connected():
            return 0
        
        try:
            return self.tello.get_height()
        except Exception as e:
            logger.error(f"Failed to get height: {e}")
            return 0
    
    def get_speed(self) -> int:
        """Get current speed setting"""
        return self._speed
    
    async def send_rc_control(self, left_right: int, forward_backward: int, up_down: int, yaw: int):
        """Send RC control values for continuous movement"""
        if not self.is_connected():
            return
        
        try:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None, 
                self.tello.send_rc_control,
                left_right, forward_backward, up_down, yaw
            )
        except Exception as e:
            logger.error(f"RC control failed: {e}")
    
    async def stop_rc_control(self):
        """Stop all RC control movement"""
        await self.send_rc_control(0, 0, 0, 0)