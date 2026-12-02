print("Python Project")
import time
from mqtt import MQTTHelper, feed


def mqtt_callback(topic, msg):
    print("TOPIC: ", topic, msg)
    print("Len: ", len(msg))


mqttObject = MQTTHelper()
mqttObject.setRecvCallBack(mqtt_callback)

# Gui trang thai cay trong len V6 moi 10 giay (time.sleep de khong chiem 100% CPU)
while True:
    mqttObject.publishMsg(feed("V6"), "Binh thuong")
    time.sleep(10)
