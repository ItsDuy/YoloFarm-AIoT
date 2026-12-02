"""Danh gia mo hinh Teachable Machine: do chinh xac va do tin cay (confidence).

    python eval_model.py dataset_test     # tap kiem tra doc lap (khong dung de train)
    python eval_model.py dataset          # tap train (chi tham khao, se cao hon thuc te)

Moi lop la 1 thu muc con, ten trung voi labels.txt.
"""
import os
import sys

import cv2
import numpy as np
from tensorflow.keras.models import load_model

from ai_mqtt import LABELS_PATH, MODEL_PATH, load_labels, preprocess

THRESHOLDS = [0.5, 0.6, 0.7, 0.8, 0.9, 0.95]


def main(root):
    model = load_model(MODEL_PATH, compile=False)
    labels = load_labels(LABELS_PATH)

    rows = []  # (true, pred, conf)
    for true in labels:
        d = os.path.join(root, true)
        if not os.path.isdir(d):
            continue
        files = sorted(f for f in os.listdir(d) if f.lower().endswith((".jpg", ".jpeg", ".png")))
        batch = [preprocess(img)[0] for f in files if (img := cv2.imread(os.path.join(d, f))) is not None]
        if not batch:
            continue
        probs = model.predict(np.stack(batch), verbose=0)
        for p in probs:
            i = int(np.argmax(p))
            rows.append((true, labels[i], float(p[i])))

    print(f"\n== {root}: {len(rows)} anh ==")
    print(f"{'Lop':<14}{'N':>4}{'Dung':>7}{'Conf TB (dung)':>16}{'Conf min (dung)':>17}{'Conf TB (sai)':>15}")
    for c in labels:
        r = [x for x in rows if x[0] == c]
        if not r:
            continue
        ok = [x[2] for x in r if x[1] == c]
        bad = [x[2] for x in r if x[1] != c]
        print(f"{c:<14}{len(r):>4}{len(ok)/len(r):>7.0%}"
              f"{(np.mean(ok) if ok else 0):>16.2f}{(min(ok) if ok else 0):>17.2f}"
              f"{(np.mean(bad) if bad else float('nan')):>15.2f}")

    print("\nNguong | Duoc gui (conf>=nguong) | Dung trong so duoc gui | Bo qua")
    for t in THRESHOLDS:
        sent = [x for x in rows if x[2] >= t]
        acc = sum(x[0] == x[1] for x in sent) / len(sent) if sent else 0
        print(f" {t:.2f}  | {len(sent)/len(rows):>22.0%} | {acc:>22.0%} | {1-len(sent)/len(rows):>5.0%}")

    wrong = [x for x in rows if x[0] != x[1]]
    if wrong:
        print("\nAnh doan sai (that -> doan, conf):")
        for t, p, c in sorted(wrong, key=lambda x: -x[2]):
            print(f"  {t} -> {p} ({c:.2f})")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "dataset_test")
