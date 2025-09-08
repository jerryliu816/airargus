from djitellopy import Tello
import time
import logging
import cv2

# Counter for decode errors
decode_error_count = 0

# Custom logging filter
class DecodeErrorFilter(logging.Filter):
    def filter(self, record):
        global decode_error_count
        if "'utf-8' codec can't decode" in record.getMessage():
            decode_error_count += 1
            return False  # suppress from console
        return True

# Apply filter to djitellopy logger
logger = logging.getLogger("djitellopy")
logger.addFilter(DecodeErrorFilter())

tello = Tello()

try:
    tello.connect(wait_for_state=False)
    print("Starting battery:", tello.get_battery())

    # Start video stream
    tello.streamon()
    frame_reader = tello.get_frame_read()

    # Take off
    tello.takeoff()
    start_time = time.time()

    while True:
        # Show video frame
        frame = frame_reader.frame
        frame = cv2.resize(frame, (640, 480))
        cv2.imshow("Tello Camera", frame)

        # Hover for 3 seconds then land
        if time.time() - start_time > 3:
            tello.land()
            break

        # Exit early with 'q'
        if cv2.waitKey(1) & 0xFF == ord('q'):
            tello.land()
            break

except Exception as e:
    print("Error:", e)

finally:
    try:
        print("Final battery:", tello.get_battery())
    except Exception:
        print("Could not read final battery (drone may already be off).")

    # Cleanup
    tello.streamoff()
    tello.end()
    cv2.destroyAllWindows()
    print(f"\nFlight finished. Suppressed {decode_error_count} UTF-8 decode errors.")
