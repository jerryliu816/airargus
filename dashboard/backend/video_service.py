import cv2
import asyncio
import logging
import threading
import time
from typing import Optional, Generator
from fastapi.responses import StreamingResponse
import io
import base64
from djitellopy import Tello

logger = logging.getLogger(__name__)

class VideoService:
    """Service for handling Tello video streaming"""
    
    def __init__(self):
        self.tello: Optional[Tello] = None
        self._streaming = False
        self._frame = None
        self._fps = 0
        self._frame_lock = threading.Lock()
        self._stream_thread = None
        self._stop_event = threading.Event()
        self._frame_count = 0
        self._last_fps_time = time.time()
        
    def start_stream(self, tello: Tello):
        """Start video streaming from Tello"""
        if self._streaming:
            logger.warning("Video stream already running")
            return
            
        try:
            self.tello = tello
            logger.info("Starting video stream...")
            
            # Start Tello video stream
            self.tello.streamon()
            time.sleep(2)  # Give time for stream to initialize
            
            # Start background thread for frame capture
            self._stop_event.clear()
            self._stream_thread = threading.Thread(target=self._capture_frames)
            self._stream_thread.daemon = True
            self._stream_thread.start()
            
            self._streaming = True
            logger.info("Video stream started successfully")
            
        except Exception as e:
            logger.error(f"Failed to start video stream: {e}")
            self._streaming = False
    
    def stop(self):
        """Stop video streaming"""
        if not self._streaming:
            return
            
        try:
            logger.info("Stopping video stream...")
            self._stop_event.set()
            
            if self._stream_thread and self._stream_thread.is_alive():
                self._stream_thread.join(timeout=5)
            
            if self.tello:
                self.tello.streamoff()
            
            self._streaming = False
            self._frame = None
            self.tello = None
            logger.info("Video stream stopped")
            
        except Exception as e:
            logger.error(f"Error stopping video stream: {e}")
    
    def _capture_frames(self):
        """Background thread for capturing video frames"""
        if not self.tello:
            return
            
        frame_reader = self.tello.get_frame_read()
        
        while not self._stop_event.is_set():
            try:
                # Get frame from Tello
                frame = frame_reader.frame
                
                if frame is not None:
                    # Resize frame for better streaming performance
                    frame = cv2.resize(frame, (640, 480))
                    
                    with self._frame_lock:
                        self._frame = frame.copy()
                        self._update_fps()
                
                time.sleep(0.033)  # ~30 FPS
                
            except Exception as e:
                if not self._stop_event.is_set():
                    logger.error(f"Frame capture error: {e}")
                    time.sleep(0.1)
    
    def _update_fps(self):
        """Update FPS calculation"""
        self._frame_count += 1
        current_time = time.time()
        
        if current_time - self._last_fps_time >= 1.0:
            self._fps = self._frame_count
            self._frame_count = 0
            self._last_fps_time = current_time
    
    def is_streaming(self) -> bool:
        """Check if video stream is active"""
        return self._streaming
    
    def get_fps(self) -> int:
        """Get current FPS"""
        return self._fps
    
    def get_current_frame(self) -> Optional[bytes]:
        """Get current frame as JPEG bytes"""
        with self._frame_lock:
            if self._frame is None:
                return None
            
            try:
                # Encode frame as JPEG
                _, buffer = cv2.imencode('.jpg', self._frame)
                return buffer.tobytes()
            except Exception as e:
                logger.error(f"Frame encoding error: {e}")
                return None
    
    def get_current_frame_base64(self) -> Optional[str]:
        """Get current frame as base64 encoded string"""
        frame_bytes = self.get_current_frame()
        if frame_bytes:
            return base64.b64encode(frame_bytes).decode('utf-8')
        return None
    
    def frame_generator(self) -> Generator[bytes, None, None]:
        """Generator for streaming video frames"""
        while self._streaming:
            frame_bytes = self.get_current_frame()
            
            if frame_bytes:
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
            else:
                # Send placeholder frame if no video available
                placeholder = self._create_placeholder_frame()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + placeholder + b'\r\n')
            
            time.sleep(0.033)  # ~30 FPS
    
    def _create_placeholder_frame(self) -> bytes:
        """Create a placeholder frame when video is not available"""
        try:
            # Create a black frame with text
            frame = cv2.zeros((480, 640, 3), dtype='uint8')
            
            # Add text
            font = cv2.FONT_HERSHEY_SIMPLEX
            text = "Video Stream Not Available"
            text_size = cv2.getTextSize(text, font, 1, 2)[0]
            text_x = (frame.shape[1] - text_size[0]) // 2
            text_y = (frame.shape[0] + text_size[1]) // 2
            
            cv2.putText(frame, text, (text_x, text_y), font, 1, (255, 255, 255), 2)
            
            # Encode as JPEG
            _, buffer = cv2.imencode('.jpg', frame)
            return buffer.tobytes()
            
        except Exception:
            # Return minimal placeholder
            return b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x01\x00H\x00H\x00\x00\xff\xdb\x00C\x00\x08\x06\x06\x07\x06\x05\x08\x07\x07\x07\t\t\x08\n\x0c\x14\r\x0c\x0b\x0b\x0c\x19\x12\x13\x0f\x14\x1d\x1a\x1f\x1e\x1d\x1a\x1c\x1c $.\' ",#\x1c\x1c(7),01444\x1f\'9=82<.342\xff\xc0\x00\x11\x08\x00\x01\x00\x01\x01\x01\x11\x00\x02\x11\x01\x03\x11\x01\xff\xc4\x00\x14\x00\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x08\xff\xc4\x00\x14\x10\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\xff\xda\x00\x0c\x03\x01\x00\x02\x11\x03\x11\x00\x3f\x00\xaa\xff\xd9'
    
    def get_stream_response(self) -> StreamingResponse:
        """Get FastAPI StreamingResponse for video feed"""
        return StreamingResponse(
            self.frame_generator(),
            media_type="multipart/x-mixed-replace; boundary=frame"
        )


class TelloVideoService(VideoService):
    """Specialized video service that can automatically connect to Tello"""
    
    def __init__(self, tello_controller=None):
        super().__init__()
        self.tello_controller = tello_controller
    
    async def auto_start(self):
        """Automatically start streaming if Tello is connected"""
        if self.tello_controller and self.tello_controller.is_connected():
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None, 
                self.start_stream, 
                self.tello_controller.tello
            )
    
    async def get_snapshot(self) -> Optional[bytes]:
        """Get a single snapshot image"""
        if not self.is_streaming():
            await self.auto_start()
            await asyncio.sleep(1)  # Give time for first frame
        
        return self.get_current_frame()
    
    async def get_snapshot_base64(self) -> Optional[str]:
        """Get a single snapshot as base64"""
        snapshot_bytes = await self.get_snapshot()
        if snapshot_bytes:
            return base64.b64encode(snapshot_bytes).decode('utf-8')
        return None