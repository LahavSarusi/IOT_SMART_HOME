# Test 2: control the RELAY.
# Run RELAY.py and press Enable/Connect before this script.
import time
from cubes import Cubes

if __name__ == "__main__":
    test = Cubes()
    test.start()
    time.sleep(1)
    test.log("sending ON command")
    test.set_relay(True)
    time.sleep(5)               # look at the RELAY window: Status is red, ON
    test.log("sending OFF command")
    test.set_relay(False)
    time.sleep(2)               # Status is gray, OFF
    test.stop()
