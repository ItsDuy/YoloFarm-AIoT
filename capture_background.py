"""Chup anh cho lop "Anh nen" (khong co la / ca chua) bang webcam.

Cach dung:
    source .venv/bin/activate
    python capture_background.py            # mac dinh 100 anh
    python capture_background.py 150        # so anh tuy chon

- Huong camera vao nen trong (mat ban, bang chuyen, tuong) nhu luc chay that.
- Nhan SPACE de bat dau chup, q de thoat som.
- Trong luc chup nen di chuyen camera nhe / doi goc de anh da dang.
"""
import os
import sys
import time

import cv2

OUT_DIR = os.path.join("dataset", "Anh nen")
N = int(sys.argv[1]) if len(sys.argv) > 1 else 100
INTERVAL = 0.1  # giay giua 2 anh


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    start_idx = len([f for f in os.listdir(OUT_DIR) if f.endswith(".jpg")])

    cam = cv2.VideoCapture(0)
    if not cam.isOpened():
        raise SystemExit("Khong mo duoc camera (kiem tra quyen Camera cho Terminal)")

    recording, saved, last = False, 0, 0.0
    try:
        while saved < N:
            ok, frame = cam.read()
            if not ok:
                continue

            now = time.time()
            if recording and now - last >= INTERVAL:
                path = os.path.join(OUT_DIR, f"{start_idx + saved:03d}.jpg")
                cv2.imwrite(path, cv2.resize(frame, (320, 240)))
                saved, last = saved + 1, now

            view = frame.copy()
            msg = f"Dang chup {saved}/{N}" if recording else "SPACE: bat dau chup | q: thoat"
            cv2.putText(view, msg, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8,
                        (0, 0, 255) if recording else (0, 200, 0), 2)
            cv2.imshow("Chup Anh nen", view)

            key = cv2.waitKey(1) & 0xFF
            if key == ord(" "):
                recording = True
            elif key == ord("q"):
                break
    finally:
        cam.release()
        cv2.destroyAllWindows()

    print(f"Da luu {saved} anh vao {OUT_DIR}/")


if __name__ == "__main__":
    main()
