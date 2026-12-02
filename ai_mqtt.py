"""Phan 3.1A: AI chay tren PC, gui ket qua nhan dang len kenh V7 qua MQTT.

Mo hinh: Teachable Machine -> Export -> Tensorflow -> Keras,
giai nen keras_model.h5 + labels.txt vao thu muc model/.
"""
import time

import cv2
import numpy as np
from tensorflow.keras.models import load_model

from mqtt import MQTTHelper, feed

MODEL_PATH = "model/keras_model.h5"
LABELS_PATH = "model/labels.txt"
THRESHOLD = 0.8        # Xac suat toi thieu (giong chuong 26)
MIN_INTERVAL = 2.0     # Toi da 1 lan gui / 2 giay
TOPIC_CMD = feed("V7")

# Ten lop (khong dau, giong labels.txt) -> lenh YoloBIT xu ly (chuong 26-27)
CMD_MAP = {
    "Binh thuong": "A",
    "Vang la": "B",
    "Sau benh": "C",
    "Ca chua chin": "D",
    "Ca chua song": "E",
    "Anh nen": "F",
}


def load_labels(path):
    # Dong trong labels.txt co dang "0 Binh thuong"
    with open(path, encoding="utf-8") as f:
        return [line.strip().split(" ", 1)[1] for line in f if line.strip()]


def preprocess(frame):
    img = cv2.resize(frame, (224, 224), interpolation=cv2.INTER_AREA)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = (img.astype(np.float32) / 127.5) - 1
    return img.reshape(1, 224, 224, 3)


def mqtt_callback(topic, msg):
    print("TOPIC: ", topic, msg)


def main():
    model = load_model(MODEL_PATH, compile=False)
    labels = load_labels(LABELS_PATH)
    unknown = [l for l in labels if l not in CMD_MAP]
    if unknown:
        raise SystemExit(f"Lop chua co trong CMD_MAP: {unknown}")

    mqttObject = MQTTHelper()
    mqttObject.setRecvCallBack(mqtt_callback)

    cam = cv2.VideoCapture(0)
    if not cam.isOpened():
        raise SystemExit("Khong mo duoc camera")

    last_cmd, last_sent = None, 0.0
    try:
        while True:
            ok, frame = cam.read()
            if not ok:
                continue

            probs = model.predict(preprocess(frame), verbose=0)[0]
            idx = int(np.argmax(probs))
            label, prob = labels[idx], float(probs[idx])
            cmd = CMD_MAP[label]

            now = time.time()
            if prob >= THRESHOLD and cmd != last_cmd and now - last_sent >= MIN_INTERVAL:
                # retain=False: YoloBIT ket noi lai se khong chay lai lenh servo cu
                mqttObject.publishMsg(TOPIC_CMD, cmd, retain=False)
                print(f"PUBLISH {TOPIC_CMD} = {cmd} ({label}, {prob:.0%})")
                last_cmd, last_sent = cmd, now

            color = (0, 200, 0) if prob >= THRESHOLD else (0, 0, 255)
            cv2.putText(frame, f"{label} {prob:.0%} -> {cmd}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
            cv2.imshow("YoloFarm AI", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        cam.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
