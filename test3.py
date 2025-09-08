from djitellopy import Tello
import time
import logging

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

    tello.takeoff()
    time.sleep(2)  # give it a moment to stabilize

    tello.move_back(50)  # go back 50 cm
    time.sleep(1)

    tello.land()

except Exception as e:
    print("Error:", e)

finally:
    try:
        print("Final battery:", tello.get_battery())
    except Exception:
        print("Could not read final battery (drone may already be off).")
    tello.end()
    print(f"\nFlight finished. Suppressed {decode_error_count} UTF-8 decode errors.")
