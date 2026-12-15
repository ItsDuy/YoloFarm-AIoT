"""Phan 2 - nhan du lieu: lang nghe <username>/feeds/+ trong N giay (mac dinh 20).

    python listen_feeds.py [so_giay]
"""
import sys
import time

from mqtt import MQTTHelper


def on_msg(topic, msg):
    print(f"{time.strftime('%H:%M:%S')} TOPIC: {topic} = {msg}")


def main(seconds):
    print(f"Python Project - Phan 2: lang nghe {MQTTHelper.MQTT_TOPIC_SUB} trong {seconds} giay")
    mqtt = MQTTHelper()
    mqtt.setRecvCallBack(on_msg)
    time.sleep(seconds)
    print("Ket thuc.")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 20)
