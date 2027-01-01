import socket
import paho.mqtt.client as mqtt

nb=1 # 0 - HIT broker, 1 - open HiveMQ - broker.hivemq.com
brokers=['vmm1.saaintertrade.com','broker.hivemq.com']
ports=['80','1883']
usernames = ['MATZI',''] # should be modified for HIT
passwords = ['MATZI',''] # should be modified for HIT
conn_time = 0 # 0 stands for endless
mzs=['matzi/','']
sub_topics =[mzs[nb]+'#','#']
pub_topics = [mzs[nb]+'test','test']

# CHANGED: only the selected broker is resolved, so the program
# still starts when the other server is down
broker_ip=str(socket.gethostbyname(brokers[nb]))
broker_port=ports[nb]
port=ports[nb]
username = usernames[nb]
password = passwords[nb]
sub_topic = sub_topics[nb]
pub_topic = pub_topics[nb]

# ADDED: topics of my cubes set.
# HiveMQ is a public server, so cube_set must be different for every student,
# otherwise we receive messages of other people.
cube_set = 'set_0902'
group_topic  = 'pr/home/'+cube_set+'/'
button_topic = group_topic+'button/sts'
relay_topic  = group_topic+'relay/sts'
DHT_topic    = group_topic+'dht/sts'
reed_topic   = group_topic+'reed/sts'
light_topic  = group_topic+'light/sts'

# ADDED: creates a client with both paho-mqtt 1.x and 2.x
def new_client(client_id):
    if hasattr(mqtt,'CallbackAPIVersion'):
        return mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, client_id, clean_session=True)
    return mqtt.Client(client_id, clean_session=True)
