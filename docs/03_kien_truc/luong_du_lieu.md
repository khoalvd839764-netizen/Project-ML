# Luồng dữ liệu

Trạng thái ghi trong tệp này kiểm tra ngày 2026-12-04. Bốn mức trạng thái: [tong_quan.md](tong_quan.md), mục 3. Từng tệp dữ liệu dùng làm gì: [vai_tro_tep.md](../02_du_lieu/vai_tro_tep.md). Đường dẫn tính từ thư mục gốc.

## 1. Sơ đồ

Nét liền: bước đã có kết quả. Nét đứt: dự kiến.

```mermaid
flowchart TD
    S["Nguồn công khai<br/>IBTrACS, Earth Engine, NOAA"]
    R["data/raw/<br/>dữ liệu gốc"]
    L["data/interim/danh_sach_bao.csv"]
    P["Số liệu theo tỉnh<br/>và các mốc dự báo t"]
    T["data/processed/<br/>bảng (bão, thời điểm, tỉnh)"]
    M["models/, experiments/"]
    K["results/<br/>chỉ số, xác suất, xếp hạng"]

    S -->|"1. tải (đã chạy)"| R
    R -->|"2. lập danh sách bão"| L
    R -.->|"3. gộp theo tỉnh, sinh mốc t (vùng 500 km)"| P
    L -.-> P
    P -.->|"4. đặc trưng và nhãn"| T
    T -.->|"5. chia theo nhóm bão, huấn luyện"| M
    M -.->|"6. đánh giá, dự báo"| K
    T -.-> K
```

## 2. Từng bước

| Bước | Đầu vào | Đầu ra | Mã | Trạng thái |
|---|---|---|---|---|
| 1. Tải dữ liệu gốc | IBTrACS (tải sẵn), Earth Engine, NOAA | `data/raw/` | `scripts/cao_du_lieu/fetch_raw.py` | Đã chạy |
| 2. Lập danh sách bão | IBTrACS, ranh giới tỉnh | `data/interim/danh_sach_bao.csv` | `scripts/cao_du_lieu/fetch_raw.py` | Đã chạy |
| 3. Gộp theo tỉnh, sinh các thời điểm dự báo `t` | Lưới trong `data/raw/`, ranh giới, quỹ đạo IBTrACS | `data/interim/moc_du_bao.csv`, `tinh.csv` | `scripts/xu_ly/process_data.py` | Đã có mã |
| 4. Tạo đặc trưng và nhãn | Kết quả bước 3, IMERG | `data/processed/bang_mau_1998_2019.csv.gz` | `scripts/xu_ly/process_data.py` | Đã chạy |
| 5. Chia và huấn luyện | Bảng mẫu, cấu hình | `models/`, `experiments/` | Chưa có | Dự kiến |
| 6. Đánh giá, dự báo | Mô hình, bảng mẫu | `results/` | Chưa có | Dự kiến |

Tiến độ bước 1:

| Phần | Tiến độ |
|---|---|
| IBTrACS, ranh giới tỉnh (hai bản) | Xong |
| Địa hình | 128/128 ô |
| Mưa, khí quyển, độ ẩm đất | Mỗi nguồn 2.238/2.238 ngày |
| Trạm NOAA | 1.066/1.066 việc, trong đó 69 tệp ISD máy chủ không có |

Xem lại tiến độ bằng lệnh ở mục 4; nhật ký tải: [nguon_du_lieu.md](../02_du_lieu/nguon_du_lieu.md#nhật-ký-tải).

**Thời điểm dự báo (đã chốt):** `t` là các mốc 6 giờ (00, 06, 12, 18 giờ UTC) mà tại đó tâm bão cách đất liền Việt Nam dưới 500 km. Định nghĩa chuẩn: [input_output.md, mục 3](../04_bai_toan_va_mo_hinh/input_output.md#3-thời-điểm-dự-báo-và-cơn-bão-được-xét). Cơn không có mốc nào như vậy thì không sinh mẫu.

Bước 2 đã chạy; danh sách gồm mọi cơn từng cách đất liền dưới 500 km, rộng hơn tập sinh mẫu 2 cơn. Bước 3 và 4 làm trong `scripts/xu_ly/process_data.py` (mã ở `src/forecasting/bao/`, cấu hình `configs/bao.yaml`), kèm kiểm tra chất lượng và EDA ghi vào `results/tables/`. Địa hình, ERA5 và ERA5-Land đã vào bảng; tệp gán phần ở `configs/gan_phan.csv`. Gộp nhóm: [chia_tap.md](../02_du_lieu/chia_tap.md), mục 1.

## 3. Ranh giới thời gian

Tại mỗi thời điểm dự báo `t`:

| Phía | Gồm | Quy tắc |
|---|---|---|
| Đặc trưng | Bão, quan hệ bão với đất liền và tỉnh, địa hình, khí quyển, độ ẩm đất, mưa 24 giờ trước `t` (**đề xuất**), tháng | Chỉ thông tin có tại hoặc trước `t` |
| Nhãn | Mưa và gió giật trong 24, 48, 72 giờ sau đó | Chỉ lấy từ cửa sổ sau `t`; không được lọt vào đặc trưng |

Không dùng khoảng cách tới điểm đổ bộ hay số giờ từ lúc đổ bộ, vì trước khi bão vào bờ chưa biết hai giá trị này. Danh sách biến: [input_output.md, mục 4](../04_bai_toan_va_mo_hinh/input_output.md#4-input).

IMERG và ERA5 xuất hiện ở cả hai phía, chỉ khác thời gian. Quy ước giờ của hai nguồn không giống nhau, nên khi viết mã phải theo đúng [tu_dien_bien.md, mục 13](../02_du_lieu/tu_dien_bien.md#13-biến-sẽ-tính-ra-đề-xuất-đợt-1-đã-tạo). Chỗ khác nhau thì theo `input_output.md`.

## 4. Lệnh chạy được hiện nay

Xử lý dữ liệu gốc thành bảng mẫu, có thanh tiến trình (khoảng 5 phút trên máy hiện dùng, không cần mạng):

```bash
.venv/bin/python scripts/xu_ly/process_data.py
```

Chạy thử trên 20 cơn:

```bash
.venv/bin/python scripts/xu_ly/process_data.py --thu
```

Xem tiến độ từ terminal khác:

```bash
.venv/bin/python scripts/xu_ly/process_data.py --theo-doi
```

Kiểm thử:

```bash
.venv/bin/python -m pytest -q
```

### Lệnh tải dữ liệu

Chạy từ thư mục gốc. Các lệnh tải cần tài khoản Earth Engine đã xác thực; project mặc định viết trong `fetch_raw.py`, đổi bằng biến môi trường `EE_PROJECT`. Hai script mẫu thì phải sửa biến `PROJECT` trong tệp.

Xem tiến độ tải, không cần tài khoản:

```bash
.venv/bin/python scripts/cao_du_lieu/fetch_raw.py --status
```

Chỉ chạy thử bão Kajiki và đối chiếu với mẫu:

```bash
.venv/bin/python scripts/cao_du_lieu/fetch_raw.py --pilot
```

Tải toàn bộ (chạy lâu; chạy lại thì bỏ qua tệp đã có):

```bash
.venv/bin/python scripts/cao_du_lieu/fetch_raw.py
```

Lấy lại hai mẫu theo tỉnh (ghi đè tệp mẫu cũ):

```bash
.venv/bin/python scripts/cao_du_lieu/fetch_imerg_sample.py
```

```bash
.venv/bin/python scripts/cao_du_lieu/fetch_era5_wind_sample.py
```

Quy trình sau khi tải: [lay-du-lieu](../../skills/lay-du-lieu/SKILL.md).

## Lịch sử phiên bản

**Phiên bản hiện tại: 2.4.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 2.4 | 2026-12-04 | Bỏ đảo xa phía nam khỏi phép đo (số mẫu mới) và đưa địa hình, ERA5, độ ẩm đất vào bảng mẫu |
| 2.3 | 2026-12-04 | Sửa liên kết tới `tu_dien_bien.md` mục 13 |
| 2.2 | 2026-12-04 | Đổi đường dẫn script sang `scripts/cao_du_lieu/` và `scripts/xu_ly/` |
| 2.1 | 2026-12-04 | Thêm mã và lệnh xử lý dữ liệu đợt 1 |
| 2.0 | 2026-12-04 | Vùng dự báo 500 km |
| 1.2 | 2026-12-04 | Bước tải dữ liệu gốc đã chạy xong |
| 1.1 | 2026-12-04 | Thời điểm dự báo theo vùng 200 km, thay cho `t0` |
| 1.0 | 2026-12-04 | Bản đầu tiên |
