"""Phan 3.1A - kiem thu khong can camera/YoloBIT.

Chay mo hinh tren anh co san (moi lop 1 anh), gui lenh A-E len kenh V7
giong ai_mqtt.py, dong thoi subscribe feeds/+ de xac nhan server da nhan
va do do tre tu luc publish den luc nhan lai tu server.

    python ai_mqtt_demo_anh.py
"""
import os
import time

import cv2
import numpy as np
from tensorflow.keras.models import load_model

from ai_mqtt import CMD_MAP, LABELS_PATH, MODEL_PATH, THRESHOLD, TOPIC_CMD, load_labels, preprocess
from mqtt import MQTTHelper

def pick_images():
    """Moi lop lay 1 anh dau tien trong dataset_test/<lop>/ hoac dataset/<lop>/."""
    out = []
    for label in load_labels(LABELS_PATH):
        for root in ("dataset_test", "dataset"):
            d = os.path.join(root, label)
            files = sorted(f for f in os.listdir(d) if f.lower().endswith((".jpg", ".jpeg", ".png"))) if os.path.isdir(d) else []
            if files:
                out.append(os.path.join(d, files[0]))
                break
    if not out:
        raise SystemExit("Khong tim thay anh: tao dataset_test/<ten lop>/*.jpg (ten lop giong model/labels.txt)")
    return out


sent_at = {}
delays = []


def on_msg(topic, msg):
    if topic == TOPIC_CMD and msg in sent_at:
        d = (time.time() - sent_at.pop(msg)) * 1000
        delays.append(d)
        print(f"   <- server tra ve {topic} = {msg}  (tre {d:.0f} ms)")


def main():
    model = load_model(MODEL_PATH, compile=False)
    labels = load_labels(LABELS_PATH)
    mqtt = MQTTHelper()
    mqtt.setRecvCallBack(on_msg)
    time.sleep(2)

    for path in pick_images():
        probs = model.predict(preprocess(cv2.imread(path)), verbose=0)[0]
        i = int(np.argmax(probs))
        label, prob = labels[i], float(probs[i])
        cmd = CMD_MAP[label]
        print(f"{path}: {label} {prob:.0%} -> lenh {cmd}")
        if prob >= THRESHOLD:
            sent_at[cmd] = time.time()
            mqtt.publishMsg(TOPIC_CMD, cmd, retain=False)
            print(f"   -> PUBLISH {TOPIC_CMD} = {cmd}")
        else:
            print(f"   bo qua (duoi nguong {THRESHOLD})")
        time.sleep(2)

    if delays:
        print(f"\nDo tre publish -> server -> nhan lai: TB {np.mean(delays):.0f} ms, "
              f"max {max(delays):.0f} ms ({len(delays)} lenh)")


if __name__ == "__main__":
    main()
