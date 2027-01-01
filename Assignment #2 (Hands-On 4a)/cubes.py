# Common part of all the tests: client to the broker + event handler for each cube
import re
import time
import random
from datetime import datetime
from mqtt_init import *


def get_value(text):
    """'"value":1' -> 1.0 , None if there is no value in the message"""
    m = re.search(r'"value"\s*:\s*(-?\d+(?:\.\d+)?)', text)
    return float(m.group(1)) if m else None


def get_dht(text):
    """'Temperature: 22.3 Humidity: 75.1' -> (22.3, 75.1)"""
    m = re.search(r'Temperature:\s*(-?[\d.]+)\s+Humidity:\s*([\d.]+)', text)
    return (float(m.group(1)), float(m.group(2))) if m else None


class Cubes():
    """Connects to the broker, listens to the cubes set and calls
    the event handler of the cube that sent the message.
    A test inherits this class and overrides the handlers it needs."""

    def __init__(self):
        self.connected = False
        self.relay_on = False
        self.reed_closed = False
        self.handlers = {DHT_topic: self.dht_message,
                         button_topic: self.button_message,
                         relay_topic: self.relay_message,
                         reed_topic: self.reed_message,
                         light_topic: self.light_message}
        self.client = new_client("IOT_cubes-"+str(random.randrange(1, 10000000)))
        self.client.on_connect = self.on_connect
        self.client.on_disconnect = self.on_disconnect
        self.client.on_message = self.on_message
        if username:
            self.client.username_pw_set(username, password)

    # ---------- connection ----------
    def start(self):
        print("Connecting to broker", brokers[nb], broker_ip)
        self.client.connect(broker_ip, int(broker_port))
        self.client.loop_start()
        for i in range(100):            # wait up to 10 sec
            if self.connected:
                return
            time.sleep(0.1)
        raise SystemExit("No connection to the broker")

    def stop(self):
        self.client.disconnect()
        self.client.loop_stop()

    def on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            # subscribe here, so the session continues also after a reconnect
            client.subscribe(group_topic+'#')
            self.connected = True
            self.log("connected OK, listening to "+group_topic+"#")
        else:
            print("Bad connection Returned code=", rc)

    def on_disconnect(self, client, userdata, rc):
        self.connected = False
        self.log("disconnected, result code "+str(rc))

    def on_message(self, client, userdata, msg):
        text = msg.payload.decode("utf-8", "ignore")
        handler = self.handlers.get(msg.topic)
        if handler:
            handler(text)
        else:
            self.log("unknown topic "+msg.topic+": "+text)

    def log(self, text):
        print(datetime.now().strftime("%H:%M:%S"), text, flush=True)

    # ---------- messages -> events ----------
    def dht_message(self, text):
        data = get_dht(text)
        if data:
            self.on_dht(data[0], data[1])

    def button_message(self, text):
        if get_value(text) == 1:
            self.on_button()

    def relay_message(self, text):
        value = get_value(text)
        if value is not None:
            self.on_relay(value == 1)

    def reed_message(self, text):
        value = get_value(text)
        if value is None:
            return
        closed = value == 1
        if closed and not self.reed_closed:     # only the moment the magnet arrives
            self.on_reed()
        self.reed_closed = closed

    def light_message(self, text):
        value = get_value(text)
        if value is not None:
            self.on_light(value)

    # ---------- event handlers ----------
    def on_dht(self, temperature, humidity):
        self.log("DHT    temperature=%.1f humidity=%.1f" % (temperature, humidity))

    def on_button(self):
        self.log("BUTTON pushed")

    def on_relay(self, state):
        self.log("RELAY  "+("ON" if state else "OFF"))

    def on_reed(self):
        self.log("REED   magnetic field detected")

    def on_light(self, level):
        self.log("LIGHT  level=%g" % level)

    # ---------- relay control ----------
    def set_relay(self, state):
        self.relay_on = state
        self.client.publish(relay_topic, '{"type":"set_state", "action":"set_value", '
                            '"addr":0, "cname":"ONOFF", "value":%d}' % state)

    def toggle_relay(self):
        self.set_relay(not self.relay_on)


def run_forever(cubes, control_relay=False):
    """Runs until Ctrl+C"""
    cubes.start()
    if control_relay:
        cubes.set_relay(False)      # start from a known state
    print("Press Ctrl+C to stop")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    cubes.stop()
