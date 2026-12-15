# YoloFarm – YoloBIT, AI & IoT Dashboard OhStem

Dự án Đa ngành: trang trại thông minh dùng mạch **YoloBIT**, server MQTT **OhStem** (`mqtt.ohstem.vn:1883`), Dashboard IoT OhStem và AI nhận dạng lá cây / cà chua.

| Phần | Nội dung | Thư mục / file |
|---|---|---|
| 1 | Chương trình kéo thả YoloBIT, chương trình Lập trình AI trên OhStem | `ohstem/` |
| 2 | Python kết nối server MQTT OhStem (nhận / gửi dữ liệu) | `mqtt.py`, `multi_displicine_mqtt_example.py` |
| 3 | Ý tưởng 1: AI chạy trên PC, gửi kết quả qua MQTT kênh V7 | `ai_mqtt.py`, `ai_mqtt_demo_anh.py`, `eval_model.py`, `model/` |

## Liên kết

| Nội dung | Link |
|---|---|
| Chương trình YoloBIT Phần 1 (OhStem, chỉ xem) | <https://app.ohstem.vn/#!/share/yolobit/3MvVWq62FbNVXqklPL9QCOE2xr1> |
| Chương trình YoloBIT Phần 3, nhận lệnh AI qua V7 (OhStem, chỉ xem) | <https://app.ohstem.vn/#!/share/yolobit/3MvVdLxDtIwm9ShZYAxZCMwJV0m> |
| Chương trình Lập trình AI (camera) | [`ohstem/phan1_lap_trinh_AI_camera.json`](ohstem/phan1_lap_trinh_AI_camera.json) (trình Lập trình AI của OhStem không có chức năng chia sẻ link) |

Trong các bản chia sẻ, tên và mật khẩu Wi‑Fi đã được thay bằng `YOUR_WIFI_NAME` / `YOUR_WIFI_PASSWORD`. Mở link → **Import project** để sao chép về tài khoản của bạn, rồi sửa Wi‑Fi trước khi nạp.

## Sơ đồ kiến trúc

![Kiến trúc kết nối YoloBIT – Server MQTT OhStem – Dashboard – Python](docs/kien_truc_phan2.png)

## Cấu trúc thư mục

```
.
├── mqtt.py                         # Lớp MQTTHelper + hàm feed("Vx") (Phần 2, 3)
├── multi_displicine_mqtt_example.py# Ví dụ Phần 2: nhận mọi kênh, gửi V6 mỗi 10 giây
├── listen_feeds.py                 # Phần 2: lắng nghe <username>/feeds/+ trong N giây
├── ai_mqtt.py                      # Phần 3: camera -> mô hình -> publish lệnh A–F lên V7
├── ai_mqtt_demo_anh.py             # Phần 3: kiểm thử bằng ảnh có sẵn (không cần camera / YoloBIT)
├── eval_model.py                   # Phần 3: đánh giá độ chính xác theo ngưỡng
├── capture_background.py           # Chụp ảnh cho lớp "Anh nen" bằng webcam
├── yolobit_sim.py                  # Giả lập mạch YoloBIT qua MQTT (không cần phần cứng)
├── model/keras_model.h5, labels.txt# Mô hình Teachable Machine (Keras), 6 lớp
├── ohstem/
│   ├── phan1_yolobit_YoloFarm.json     # Chương trình YoloBIT Phần 1
│   ├── phan1_lap_trinh_AI_camera.json  # Chương trình Lập trình AI (camera, gửi A–F qua serial)
│   └── phan3_yolobit_nhan_V7.json      # Chương trình YoloBIT Phần 3 (nhận lệnh AI qua kênh V7)
├── docs/kien_truc_phan2.png        # Sơ đồ kiến trúc (Hình 2.1)
├── docs/hinh/                      # Ảnh chụp terminal dùng trong báo cáo (Hình 3.5–3.7)
├── report_logs/                    # Log terminal khi chạy thử (minh chứng) và nguồn ảnh nền
└── requirements.txt
```

## Phần cứng và kênh dữ liệu

| Thiết bị | Chân | Kênh MQTT |
|---|---|---|
| DHT20 (nhiệt độ, độ ẩm không khí) | I2C | V1 (RT), V2 (RH) |
| Cảm biến độ ẩm đất | P1 (analog, quy đổi 0–4096 → 0–100%) | V3 (SM) |
| Cảm biến ánh sáng | P2 (analog) | V4 (LUX) |
| GDD (cộng 1 mỗi phút khi LUX ≥ 2000) | — | V5 |
| Trạng thái cây (BINH THUONG / VANG LA / SAU BENH) | — | V6 |
| Lệnh AI A–F (Phần 3) | — | V7 |
| Số quả chín | — | V8 |
| Máy bơm 1 / Máy bơm 2 (tưới thủ công từ Dashboard) | P10 / P13 | V10 / V11 |
| Đèn RGB | P0 | — |
| Servo phân loại | P4 | — |
| LCD1602 | I2C | — |

Lệnh AI gửi xuống YoloBIT:

| Lớp | Lệnh | YoloBIT thực hiện |
|---|---|---|
| Bình thường | A | Trạng thái BINH THUONG, đèn xanh lá |
| Vàng lá | B | Trạng thái VANG LA, đèn vàng |
| Sâu bệnh | C | Trạng thái SAU BENH, đèn đỏ |
| Cà chua chín | D | Servo quay 80°, Số quả chín + 1, gửi V8 (chỉ đếm 1 lần đến khi có lệnh F) |
| Cà chua sống | E | Servo quay về 0° |
| Ảnh nền | F | Đặt lại cờ đếm quả |

## Phần 1 – Nạp chương trình trên OhStem

1. Mở <https://app.ohstem.vn> → **Lập trình thiết bị** → **Yolo:Bit** → **Lập trình**.
2. Mở link chia sẻ Phần 1 ở mục [Liên kết](#liên-kết) rồi bấm **Import project**, hoặc: biểu tượng thư mục → **Nhập project** → chọn `ohstem/phan1_yolobit_YoloFarm.json` → **Lưu**.
3. Trong khối **bắt đầu**, sửa `YOUR_WIFI_NAME` / `YOUR_WIFI_PASSWORD` thành Wi‑Fi thật, kiểm tra username MQTT (`YoloFarm_2352181`) trùng với tên Dashboard, rồi nạp xuống YoloBIT.
4. Chương trình AI camera: **Lập trình AI** → nhập `ohstem/phan1_lap_trinh_AI_camera.json`, chọn lại bộ não **AI_Farm** trong khối "bật nhận dạng hình ảnh từ camera", kết nối YoloBIT qua USB/Bluetooth.

## Cài đặt môi trường Python (Phần 2, 3)

Yêu cầu Python 3.9–3.11 (TensorFlow 2.15 chưa hỗ trợ 3.12+).

```bash
python3.11 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

> `paho-mqtt` phải là **1.6.1**. Bản 2.x đổi API callback nên `mqtt.py` sẽ báo lỗi.

Đổi username trong `mqtt.py` cho trùng với khối MQTT trên YoloBIT và tên Dashboard:

```python
MQTT_USERNAME = "YoloFarm_2352181"
```

## Phần 2 – Python kết nối server MQTT OhStem

```bash
python multi_displicine_mqtt_example.py
```

Chương trình subscribe `<username>/feeds/+` (mọi kênh) và mỗi 10 giây publish `"Binh thuong"` lên V6. Kết quả mong đợi:

```
Python Project
Connected Succesfully!!
Subscribed to Topic!!!

TOPIC:  YoloFarm_2352181/feeds/V10 0
Len:  1
TOPIC:  YoloFarm_2352181/feeds/V6 Binh thuong
Len:  11
```

Kiểm thử:

| Bước | Cần mạch YoloBIT? | Kết quả |
|---|---|---|
| Python in ra V1–V5 | Có (YoloBIT gửi mỗi 30 / 60 giây) | `TOPIC: .../V1 25.3` … |
| Bật / tắt Máy bơm trên Dashboard | Không | Terminal in `.../V10 1`, `.../V10 0` |
| Python publish V6 | Không | Ô **Tình trạng** trên Dashboard đổi thành "Binh thuong" |

Log chạy thử: [`report_logs/phan2_nhan_du_lieu.txt`](report_logs/phan2_nhan_du_lieu.txt).

## Phần 3 – AI trên PC gửi kết quả qua MQTT (Ý tưởng 1)

Luồng xử lý: **Camera PC (OpenCV) → mô hình Keras → nếu xác suất ≥ 0.8 và lệnh thay đổi (tối đa 1 lần / 2 giây) → publish A–F lên `<username>/feeds/V7` → YoloBIT nhận V7 → đèn RGB, servo, V6, V8.**

| Hạng mục | Lựa chọn |
|---|---|
| Mô hình | Teachable Machine (Image Project), xuất TensorFlow → Keras (`keras_model.h5`), ảnh vào 224×224 |
| Thư viện | OpenCV, TensorFlow 2.15, NumPy, paho-mqtt 1.6.1 |
| Ngưỡng xác suất | 0.8 |
| Kênh MQTT | `<username>/feeds/V7`, `retain=False` (YoloBIT kết nối lại không chạy lại lệnh servo cũ) |
| Tần suất gửi | Chỉ gửi khi lệnh thay đổi, tối đa 1 lần / 2 giây |

### 1. Đánh giá mô hình

Ảnh đặt theo thư mục lớp, tên trùng `model/labels.txt`:

```
dataset_test/
├── Binh thuong/*.jpg
├── Vang la/*.jpg
├── Sau benh/*.jpg
└── Anh nen/*.jpg
```

Tập huấn luyện (`dataset/`) có 6 lớp, 505 ảnh: Binh thuong 100, Vang la 100, Sau benh 100, Ca chua chin 51, Ca chua song 54, Anh nen 100.

```bash
python eval_model.py dataset_test
```

Kết quả của nhóm (150 ảnh kiểm tra không dùng khi huấn luyện): Bình thường 100%, Vàng lá 100%, Sâu bệnh 98%, Ảnh nền 100% (149/150 ảnh đúng); ở ngưỡng 0.8 có 97% ảnh được gửi lệnh và 99% trong số đó đúng. Log: [`report_logs/phan3_danh_gia_mo_hinh.txt`](report_logs/phan3_danh_gia_mo_hinh.txt).

> Thư mục ảnh (`dataset/`, `dataset_test/`) không đưa lên repo; tự tạo theo cấu trúc trên.

### 2. Kiểm thử không cần camera / YoloBIT

```bash
python ai_mqtt_demo_anh.py
```

Lấy 1 ảnh mỗi lớp, nhận dạng, publish lệnh lên V7 và chờ server trả lại để đo độ trễ:

```
dataset_test/Binh thuong/000.jpg: Binh thuong 99% -> lenh A
   -> PUBLISH YoloFarm_2352181/feeds/V7 = A
   <- server tra ve YoloFarm_2352181/feeds/V7 = A  (tre 9 ms)
...
dataset_test/Anh nen/000.jpg: Anh nen 100% -> lenh F
   -> PUBLISH YoloFarm_2352181/feeds/V7 = F
   <- server tra ve YoloFarm_2352181/feeds/V7 = F  (tre 41 ms)

Do tre publish -> server -> nhan lai: TB 12 ms, max 41 ms (6 lenh)
```

Log: [`report_logs/phan3_ai_gui_V7.txt`](report_logs/phan3_ai_gui_V7.txt).

### 3. Chạy thật với camera và YoloBIT

1. Nạp `ohstem/phan3_yolobit_nhan_V7.json` (hoặc link chia sẻ Phần 3) xuống YoloBIT, cách nhập như Phần 1. So với Phần 1, hàm **Đăng Kí Kênh Dữ Liệu** có thêm khối *khi nhận được thông tin gửi vào chủ đề V7*, xử lý A–F giống khối đọc cửa sổ lệnh.
2. Chạy:

   ```bash
   python ai_mqtt.py
   ```

   Cửa sổ camera hiện `<lớp> <xác suất> -> <lệnh>`; terminal in `PUBLISH .../V7 = X` mỗi khi gửi. Nhấn `q` để thoát.
3. macOS: cấp quyền Camera cho Terminal (System Settings → Privacy & Security → Camera).

### 4. Lớp "Anh nen" (lệnh F)

Mô hình hiện tại có 6 lớp; lớp `Anh nen` (băng chuyền trống) giúp gửi lệnh F để YoloBIT đặt lại cờ đếm quả chín. Ảnh nền là ảnh băng chuyền lấy từ Wikimedia Commons, Openverse (giấy phép Creative Commons) và 1 ảnh nền trong bộ não AI_Farm của OhStem: 44 ảnh gốc cho tập huấn luyện (thêm ảnh lật ngang và cắt giữa, đủ 100 ảnh), 15 ảnh gốc khác cho tập kiểm tra (thêm ảnh lật ngang, 30 ảnh). Danh sách nguồn: [`report_logs/anh_nen_nguon.txt`](report_logs/anh_nen_nguon.txt).

Khi chạy camera thật, nên chụp thêm ảnh nền bằng chính camera của hệ thống rồi huấn luyện lại:

```bash
python capture_background.py 150   # chụp 150 ảnh nền vào dataset/Anh nen/
```

Huấn luyện lại trên Teachable Machine với 6 lớp (tên lớp giống `model/labels.txt`), xuất Keras và chép đè vào `model/`.

### 5. Giả lập mạch YoloBIT (không cần phần cứng)

```bash
python yolobit_sim.py --fast
```

Giả lập đúng logic chương trình `ohstem/phan3_yolobit_nhan_V7.json`: cảm biến là số ngẫu nhiên, LCD / đèn RGB / servo / máy bơm được in ra terminal; nhận lệnh AI qua V7 và gửi V1–V6, V8. Chạy song song với `ai_mqtt_demo_anh.py` để thấy mạch giả lập phản hồi. Đây là giả lập, không thay cho kiểm thử trên mạch thật.

## Lỗi thường gặp

| Lỗi | Cách xử lý |
|---|---|
| `TypeError ... callback` khi kết nối MQTT | Cài đúng `paho-mqtt==1.6.1` |
| `Lop chua co trong CMD_MAP` | Tên lớp trong `labels.txt` phải khớp khóa trong `CMD_MAP` của `ai_mqtt.py` |
| `Khong mo duoc camera` | Cấp quyền Camera, hoặc đổi `cv2.VideoCapture(0)` sang `1` |
| Python publish V7 nhưng YoloBIT không phản hồi | YoloBIT chưa nạp `phan3_yolobit_nhan_V7.json`, hoặc username MQTT khác nhau |
| Không nhận được V1–V5 | YoloBIT chưa chạy / chưa kết nối Wi‑Fi (các kênh này không retain trên server) |
