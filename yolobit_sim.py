"""Gia lap mach YoloBIT tren may tinh (khong can phan cung).

Lam dung logic cua chuong trinh YoloFarm_2352181_phan3_V7.json, chi thay cam bien
bang so ngau nhien va thay LCD / den RGB / servo / may bom bang dong in ra terminal:

  - moi 30 s : doc "cam bien" RT, RH, SM, LUX -> in LCD, publish V1..V4
  - moi 60 s : neu LUX >= 2000 thi GDD + 1 -> publish V5
  - moi 60 s : publish Trang Thai len V6
  - nhan V7  : lenh AI A..F -> doi trang thai, den RGB, servo, dem qua chin (V8)
  - nhan V10 / V11 : bat / tat may bom 1 / 2

    python yolobit_sim.py                 # chu ky that (30 s / 60 s)
    python yolobit_sim.py --fast          # chu ky nhanh (5 s / 10 s) de demo
    python yolobit_sim.py --username YoloFarm_2352181_sim   # tach khoi Dashboard that

Dung Ctrl+C de dung.
"""
import argparse
import random
import time

import paho.mqtt.client as mqtt  # paho-mqtt==1.6.1

from mqtt import MQTT_USERNAME, MQTTHelper

RGB_NAME = {"#00ff00": "XANH LA", "#ffff00": "VANG", "#ff0000": "DO"}


class YoloBitSim:
    def __init__(self, username, sensor_period, slow_period):
        self.prefix = f"{username}/feeds/"
        self.sensor_period = sensor_period
        self.slow_period = slow_period
        # Bien giong khoi bat dau tren YoloBIT
        self.GDD = 0
        self.so_qua_chin = 0
        self.da_dem = 0
        self.trang_thai = "CHUA CO DU LIEU"
        self.RT, self.RH, self.SM, self.LUX = 30.0, 70.0, 50, 1500

        self.client = mqtt.Client()
        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message
        self.client.connect(MQTTHelper.MQTT_SERVER, MQTTHelper.MQTT_PORT, 60)
        self.client.loop_start()

    # ---------- MQTT ----------
    def _on_connect(self, client, userdata, flags, rc):
        if rc != 0:
            self.log(f"Ket noi that bai, rc = {rc}")
            return
        self.log(f"[YoloBIT gia lap] Da ket noi mqtt.ohstem.vn, username {self.prefix.split('/')[0]}")
        for ch in ("V7", "V10", "V11"):
            client.subscribe(self.prefix + ch)
        self.log("Dang ky kenh: V7 (lenh AI), V10, V11 (may bom)")

    def _on_message(self, client, userdata, message):
        ch = message.topic[len(self.prefix):]
        msg = message.payload.decode("utf-8")
        if message.retain:
            self.log(f"<- {ch} = {msg} (gia tri luu tren server)")
        else:
            self.log(f"<- {ch} = {msg}")
        if ch == "V10":
            self.may_bom(1, msg)
        elif ch == "V11":
            self.may_bom(2, msg)
        elif ch == "V7":
            self.lenh_ai(msg)

    def publish(self, ch, value):
        self.client.publish(self.prefix + ch, str(value), retain=False)
        self.log(f"-> {ch} = {value}")

    # ---------- Logic giong chuong trinh YoloBIT ----------
    def may_bom(self, so, msg):
        pin = "P10" if so == 1 else "P13"
        self.log(f"   May bom {so} ({pin}): {'BAT' if msg == '1' else 'TAT'}")

    def lenh_ai(self, chuoi):
        if not chuoi:
            return
        lenh = chuoi[0]
        if lenh == "A":
            self.trang_thai = "BINH THUONG"
            self.rgb("#00ff00")
        if lenh == "B":
            self.trang_thai = "VANG LA"
            self.rgb("#ffff00")
        if lenh == "C":
            self.trang_thai = "SAU BENH"
            self.rgb("#ff0000")
        if lenh == "D" and self.da_dem == 0:
            self.log("   Servo P4 quay 80 do (phan loai ca chua chin)")
            self.so_qua_chin += 1
            self.da_dem = 1
            self.publish("V8", self.so_qua_chin)
        if lenh == "E":
            self.log("   Servo P4 quay ve 0 do")
        if lenh == "F":
            self.da_dem = 0
            self.log("   Dat lai co dem qua")
        if lenh in "ABC":
            self.log(f"   Trang Thai = {self.trang_thai}")

    def rgb(self, color):
        self.log(f"   Den RGB P0: {RGB_NAME[color]} ({color})")

    def doc_cam_bien(self):
        # Thay DHT20, cam bien do am dat (P1) va anh sang (P2) bang so ngau nhien
        self.RT = round(min(36, max(24, self.RT + random.uniform(-0.6, 0.6))), 1)
        self.RH = round(min(90, max(50, self.RH + random.uniform(-2, 2))), 1)
        self.SM = int(min(90, max(10, self.SM + random.randint(-3, 3))))
        self.LUX = int(min(4095, max(0, self.LUX + random.randint(-400, 400))))
        self.lcd()
        for ch, v in (("V1", self.RT), ("V2", self.RH), ("V3", self.SM), ("V4", self.LUX)):
            self.publish(ch, v)

    def cap_nhat_gdd(self):
        if self.LUX >= 2000:
            self.GDD += 1
            self.publish("V5", self.GDD)

    def lcd(self):
        l1 = f"RT:{self.RT:<4}*C RH:{int(self.RH)}%"[:16]
        l2 = f"LUX:{self.LUX:<6}SM:{self.SM}%"[:16]
        self.log("   +----------------+")
        self.log(f"   |{l1:<16}|  LCD1602")
        self.log(f"   |{l2:<16}|")
        self.log("   +----------------+")

    @staticmethod
    def log(text):
        print(f"{time.strftime('%H:%M:%S')} {text}", flush=True)

    def run(self):
        self.log("YoLoFarm (gia lap) - Ctrl+C de dung")
        time.sleep(2)
        next_sensor = time.time()
        next_slow = time.time() + self.slow_period
        try:
            while True:
                now = time.time()
                if now >= next_sensor:
                    self.doc_cam_bien()
                    next_sensor += self.sensor_period
                if now >= next_slow:
                    self.cap_nhat_gdd()
                    self.publish("V6", self.trang_thai)
                    next_slow += self.slow_period
                time.sleep(0.2)
        except KeyboardInterrupt:
            self.log("Dung gia lap.")
        finally:
            self.client.loop_stop()
            self.client.disconnect()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Gia lap mach YoloBIT qua MQTT OhStem")
    ap.add_argument("--username", default=MQTT_USERNAME, help="username MQTT (mac dinh giong mqtt.py)")
    ap.add_argument("--fast", action="store_true", help="chu ky 5 s / 10 s thay vi 30 s / 60 s")
    a = ap.parse_args()
    YoloBitSim(a.username, *((5, 10) if a.fast else (30, 60))).run()
