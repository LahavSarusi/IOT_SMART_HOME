import paho.mqtt.client as mqtt
import time

BROKER = "broker.hivemq.com"
PORT = 1883
KEEP_ALIVE = 90

CLIENT_ID = "IoT_LS_0902_pub"
TOPIC_SENSOR_1 = "iot/home_LS/sensor1_0902"
TOPIC_SENSOR_2 = "iot/home_LS/sensor2_0902"
WILL_TOPIC = "iot/home_LS/will_0902"

CLEAN_SESSION = True
PUBLISH_QOS = 0
RETAIN_FLAG = True


def on_log(client, userdata, level, buf):
    print("log: " + buf)


def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("Connected OK")
    else:
        print("Bad connection, Returned code =", rc)


def on_disconnect(client, userdata, rc):
    print("Disconnected, result code:", rc)


# תמיכה גם ב-paho-mqtt 1.x וגם ב-2.x
if hasattr(mqtt, "CallbackAPIVersion"):
    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION1,
        client_id=CLIENT_ID,
        clean_session=CLEAN_SESSION,
    )
else:
    client = mqtt.Client(client_id=CLIENT_ID, clean_session=CLEAN_SESSION)

client.on_connect = on_connect
client.on_disconnect = on_disconnect
client.on_log = on_log

# הגדרת Last Will Message (תישלח רק בהתנתקות לא מסודרת)
client.will_set(WILL_TOPIC, payload="Publisher unexpected exit", qos=1, retain=False)

print("Connecting to broker:", BROKER)
client.connect(BROKER, PORT, keepalive=KEEP_ALIVE)
client.loop_start()

# המתנה עד שה-broker מאשר את החיבור (CONNACK)
while not client.is_connected():
    time.sleep(0.1)

# שליחת הודעות לשני תתי-הנושאים
msg1 = f"Hello from sensor 1 (QoS={PUBLISH_QOS}, retain={RETAIN_FLAG})"
msg2 = f"Hello from sensor 2 (QoS={PUBLISH_QOS}, retain={RETAIN_FLAG})"

info1 = client.publish(TOPIC_SENSOR_1, msg1, qos=PUBLISH_QOS, retain=RETAIN_FLAG)
info1.wait_for_publish()
print(f"Sent to {TOPIC_SENSOR_1}: {msg1}")

info2 = client.publish(TOPIC_SENSOR_2, msg2, qos=PUBLISH_QOS, retain=RETAIN_FLAG)
info2.wait_for_publish()
print(f"Sent to {TOPIC_SENSOR_2}: {msg2}")

time.sleep(1)
client.loop_stop()
client.disconnect()
print("End publish_client run script")