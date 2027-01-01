# Test 3: every push of the BUTTON changes the state of the RELAY.
# Run BUTTON.py and RELAY.py and press Enable/Connect in both of them.
from cubes import Cubes, run_forever


class ButtonTest(Cubes):
    def on_button(self):
        self.log("BUTTON pushed -> change RELAY state")
        self.toggle_relay()


if __name__ == "__main__":
    run_forever(ButtonTest(), control_relay=True)
