# Học máy dự báo mức nguy hiểm do bão đổ bộ theo từng tỉnh ở Việt Nam

Sinh viên thực hiện: Lê Võ Đăng Khoa  
Giảng viên hướng dẫn: Tăng Lê Ngọc Gia Huy  
Cập nhật lần cuối: 2026-12-02

## Tóm tắt

Khi một cơn bão đổ bộ Việt Nam, mô hình học máy cho biết **tỉnh nào có xác suất chịu mưa cực đoan cao nhất** (và gió giật mạnh, làm đầu ra phụ) trong 24 giờ tới (thêm mốc 48 và 72 giờ) và xếp hạng các tỉnh. Dự báo được **cập nhật liên tục** (đề xuất 6 giờ một lần) theo vị trí mới nhất của cơn bão. Mỗi mẫu là một cặp (cơn bão, tỉnh). Đây là mức nguy hiểm (mưa), không phải dự báo thiệt hại.

- **Dữ liệu công khai:** IBTrACS (bão), IMERG (mưa, làm nhãn chính), ERA5 (khí quyển, gió giật làm nhãn phụ), Copernicus DEM, ranh giới tỉnh; lấy qua Google Earth Engine.
- **Mô hình:** baseline, logistic regression, LightGBM nhỏ, random forest; chia theo cơn bão; giải thích bằng SHAP.
- **Tình trạng:** đã chốt hướng, rà soát tài liệu, dựng khung, kéo thử dữ liệu mẫu. **Chưa huấn luyện.**

**Đề xuất đầy đủ gửi giảng viên (lý do, mục tiêu, phương pháp, kết quả dự kiến, rủi ro, kế hoạch, điểm cần xin ý kiến): xem [reports/00_tong_quan.md](reports/00_tong_quan.md).**

## Cây thư mục

```
NCKH/                                     # Gốc dự án
├── README.md                             # Tệp này: tóm tắt nhanh và cây thư mục
├── reports/                              # BÁO CÁO (nên đọc trước)
│   ├── 00_tong_quan.md                   # Tổng quan: đề tài, input/output, công nghệ, bài báo, kỳ vọng, rủi ro, lộ trình
│   ├── 01_nguon_du_lieu.md               # Từng nguồn dữ liệu: cách lấy, liên kết, mục đích; nhật ký tải
│   └── 02_tai_lieu_tham_khao.md          # Bài báo tham khảo và 17 bài học rút ra
├── docs/                                 # TÀI LIỆU THIẾT KẾ
│   ├── input_output.md                   # Input, output chi tiết và bảng ví dụ (dữ liệu giả)
│   └── mo_hinh_va_cong_nghe.md           # Mô hình, kỹ thuật huấn luyện, chỉ số đánh giá, công nghệ
├── log_action/                           # NHẬT KÝ LÀM VIỆC
│   ├── nhat_ky.md                        # Việc đã làm, theo thời gian
│   ├── ke_hoach_keo_du_lieu.md           # Kế hoạch kéo dữ liệu theo giai đoạn và trạng thái
│   └── van_de_can_chot.md                # Quyết định đã chốt, còn mở, điều cần xin ý kiến
├── data/                                 # DỮ LIỆU (không đưa lên git)
│   ├── raw/                              # Dữ liệu gốc, không sửa tay
│   │   ├── ibtracs/                      # Quỹ đạo bão IBTrACS (mẫu 3 năm 2023–2025)
│   │   └── imerg/                        # Mưa IMERG theo tỉnh cho bão Kajiki 2025 (mẫu thử)
│   ├── interim/                          # Đã làm sạch, chưa tạo đặc trưng (trống)
│   ├── processed/                        # Bảng huấn luyện cuối cùng (trống)
│   └── external/                         # Dữ liệu phụ, ví dụ ranh giới tỉnh (trống)
├── scripts/                              # TẬP LỆNH CHẠY
│   ├── fetch_imerg_sample.py             # Lấy mưa IMERG sau đổ bộ cho vài tỉnh qua Earth Engine (đã chạy được)
│   ├── train.py                          # Huấn luyện (khung chung, chưa chỉnh)
│   ├── evaluate.py                       # Đánh giá (khung chung, chưa chỉnh)
│   └── predict.py                        # Dự báo (khung chung, chưa chỉnh)
├── src/                                  # MÃ NGUỒN
│   └── forecasting/                      # Gói mã (khung chung, chưa chỉnh cho bài toán này)
│       ├── data/                         # Đọc dữ liệu, chia theo thời gian
│       │   └── loader.py                 # Hàm đọc và chia dữ liệu
│       ├── features/                     # Tạo đặc trưng
│       │   └── build.py                  # Đặc trưng trễ và trung bình trượt
│       ├── models/                       # Mô hình
│       │   ├── baselines.py              # Baseline
│       │   └── registry.py               # Đăng ký và tạo mô hình từ cấu hình
│       ├── metrics.py                    # Chỉ số đánh giá
│       ├── pipeline.py                   # Luồng dữ liệu thành (X, y)
│       └── utils.py                      # Đọc cấu hình, đặt seed, thư mục chạy
├── configs/                              # CẤU HÌNH
│   └── base.yaml                         # Tham số dùng chung (khung chung)
├── notebooks/                            # Khám phá dữ liệu, EDA (trống)
├── experiments/                          # Nhật ký mỗi lần huấn luyện (trống)
├── models/                               # Mô hình đã lưu (trống)
├── results/                              # KẾT QUẢ (trống)
│   ├── figures/                          # Biểu đồ, bản đồ
│   ├── tables/                           # Bảng so sánh mô hình
│   └── predictions/                      # Kết quả dự báo
├── tests/                                # KIỂM THỬ
│   └── test_core.py                      # Kiểm thử cho khung chung
├── Makefile                              # Lệnh nhanh: setup, train, evaluate, test
├── requirements.txt                      # Thư viện Python
├── .gitignore                            # Không đưa dữ liệu, mô hình, kết quả lên git
├── .venv/                                # Môi trường ảo Python (không đưa lên git)
└── .temp/                                # Tệp không liên quan đến dự án
```

## Đọc tiếp

1. [reports/00_tong_quan.md](reports/00_tong_quan.md): tổng quan đầy đủ.
2. [docs/input_output.md](docs/input_output.md): input, output và bảng ví dụ.
3. [reports/02_tai_lieu_tham_khao.md](reports/02_tai_lieu_tham_khao.md): bài báo và bài học áp dụng.
4. [log_action/van_de_can_chot.md](log_action/van_de_can_chot.md): quyết định đã chốt và còn mở.
