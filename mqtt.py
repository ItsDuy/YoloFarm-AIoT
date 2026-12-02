import paho.mqtt.client as mqtt  # Bat buoc paho-mqtt==1.6.1
import base64
import cv2

# Doi DUY NHAT dong nay cho giong khoi MQTT tren YoloBIT va ten Dashboard
MQTT_USERNAME = "YoloFarm_2352181"


def feed(name):
    """Tra ve topic day du, vd feed("V6") -> "YoloFarm_2352181/feeds/V6"."""
    return f"{MQTT_USERNAME}/feeds/{name}"


class MQTTHelper:
    MQTT_SERVER = "mqtt.ohstem.vn"
    MQTT_PORT = 1883
    MQTT_USERNAME = MQTT_USERNAME
    MQTT_PASSWORD = MQTT_USERNAME
    MQTT_TOPIC_SUB = feed("+")
    recvCallBack = None

    def mqtt_connected(self, client, userdata, flags, rc):
        if rc != 0:
            print("Connect failed, rc =", rc)
            return
        print("Connected Succesfully!!")
        client.subscribe(self.MQTT_TOPIC_SUB)

    def mqtt_subscribed(self, client, userdata, mid, granted_qos):
        print("Subscribed to Topic!!!\n")

    def mqtt_recv_message(self, client, userdata, message):
        if self.recvCallBack is None:
            return
        self.recvCallBack(message.topic, message.payload.decode("utf-8"))

    def __init__(self):
        self.mqttClient = mqtt.Client()
        #self.mqttClient.username_pw_set(self.MQTT_USERNAME, self.MQTT_PASSWORD)

        # Dang ky callback TRUOC khi connect de khong lo su kien
        self.mqttClient.on_connect = self.mqtt_connected
        self.mqttClient.on_subscribe = self.mqtt_subscribed
        self.mqttClient.on_message = self.mqtt_recv_message

        self.mqttClient.connect(self.MQTT_SERVER, int(self.MQTT_PORT), 60)
        self.mqttClient.loop_start()

    def setRecvCallBack(self, func):
        self.recvCallBack = func

    def publishMsg(self, topic, data, retain=True):
        self.mqttClient.publish(topic, data, retain=retain)
