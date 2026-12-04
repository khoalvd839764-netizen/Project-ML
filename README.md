# Học máy dự báo mức nguy hiểm do bão theo từng tỉnh ở Việt Nam

Sinh viên thực hiện: Lê Võ Đăng Khoa  
Giảng viên hướng dẫn: Tăng Lê Ngọc Gia Huy  
Cập nhật lần cuối: 2026-12-04

## Tóm tắt

Khi tâm bão cách đất liền Việt Nam dưới 500 km, mô hình học máy cho biết **tỉnh nào (34 tỉnh) có xác suất chịu mưa cực đoan cao nhất** (và gió giật mạnh, làm đầu ra phụ) trong 24 giờ tới (thêm mốc 48 và 72 giờ) và xếp hạng các tỉnh. Dự báo cập nhật tại mỗi mốc 6 giờ theo vị trí mới nhất của cơn bão. Mỗi mẫu là bộ ba (cơn bão, thời điểm dự báo, tỉnh). Đây là mức nguy hiểm (mưa), không phải dự báo thiệt hại.

- **Dữ liệu công khai:** IBTrACS (bão), IMERG (mưa, làm nhãn chính), ERA5 (khí quyển, gió giật làm nhãn phụ), Copernicus DEM, ranh giới tỉnh; lấy qua Google Earth Engine.
- **Mô hình:** ba baseline, logistic regression, LightGBM nhỏ, random forest; chia theo nhóm bão; chỉ số chính Brier skill score; giải thích bằng SHAP.
- **Tình trạng:** đã tải đủ dữ liệu gốc và tạo bảng mẫu 1998–2019. **Chưa huấn luyện.**

**Đề xuất đầy đủ gửi giảng viên (lý do, mục tiêu, phương pháp, kết quả dự kiến, rủi ro, kế hoạch, điểm cần xin ý kiến): xem [reports/00_tong_quan.md](reports/00_tong_quan.md).**

## Cây thư mục

```
NCKH/                                     # Gốc dự án
├── README.md                             # Tệp này: tóm tắt nhanh và cây thư mục
├── reports/                              # BÁO CÁO (nên đọc trước)
│   ├── 00_tong_quan.md                   # Đề xuất gửi giảng viên
│   ├── 03_bao_cao_vong1_day_du_2026-12-04.md # Báo cáo gộp vòng 1: dữ liệu và huấn luyện
│   ├── 04_bao_cao_vong2_2026-12-04.md    # Vòng 2: baseline B4 và LightGBM
│   ├── 05_bao_cao_vong3_2026-12-04.md    # Vòng 3: M5, M6, LGB2, mốc nguy cơ
│   ├── 06_bao_cao_huong2_2026-12-05.md   # Hướng 2: gió, độ ẩm quanh tỉnh (LGB3, bị loại)
│   ├── 07_bao_cao_huong3_2026-12-05.md   # Hướng 3: mưa dự báo GEFS (M9 được chọn, LGB4)
│   ├── hinh/                             # Hình của các báo cáo (vong1–3, huong2, huong3, test)
│   ├── bao_cao_tong_hop_3_vong.pdf       # Bản PDF tổng hợp ba vòng
│   ├── bao_cao_tong_hop_3_vong_v2.pdf    # Bản PDF trình bày lại
│   ├── bao_cao_nhanh_gvhd_2026-12-05.pdf # Báo cáo nhanh gửi giảng viên
│   └── bao_cao_nhanh_gvhd_test_2026-12-05.pdf # Báo cáo nhanh: các vòng, hướng, test, bản đồ cơn bão
├── docs/                                 # TÀI LIỆU (mục lục: docs/README.md)
│   ├── 00_khai_niem_thoi_tiet/           # Bão, gió, mưa, địa hình, đơn vị, ngưỡng
│   ├── 01_khai_niem_cong_nghe/           # Khái niệm học máy, chỉ số, công cụ
│   ├── 02_du_lieu/                       # Nguồn dữ liệu, từ điển biến
│   ├── 03_kien_truc/                     # Các lớp, luồng dữ liệu
│   ├── 04_bai_toan_va_mo_hinh/           # Input, output, ví dụ, mô hình, đánh giá
│   ├── 05_tham_khao/                     # Bài báo và bài học rút ra
│   ├── 06_quy_trinh/                     # Quy trình theo vòng, tiêu chí chạy
│   ├── plan-update/                      # Kế hoạch cập nhật sau từng vòng
│   ├── analyst-after-train/              # Phân tích sau huấn luyện, gợi ý khắc phục
│   └── test/                             # Giao thức và kết quả test mùa 2020–2025
├── skills/                               # QUY TRÌNH LÀM VIỆC LẶP LẠI
│   ├── lay-du-lieu/                      # Kéo dữ liệu và ghi nhật ký
│   ├── kiem-tra-ro-ri/                   # Kiểm tra rò rỉ, đánh giá
│   └── viet-tai-lieu/                    # Quy ước viết tài liệu
├── log_action/                           # NHẬT KÝ LÀM VIỆC
│   ├── nhat_ky.md                        # Việc đã làm, theo thời gian
│   ├── ke_hoach_keo_du_lieu.md           # Kế hoạch kéo dữ liệu theo giai đoạn và trạng thái
│   └── van_de_can_chot.md                # Quyết định đã chốt, còn mở, điều cần xin ý kiến
├── data/                                 # DỮ LIỆU (không đưa lên git)
│   ├── raw/                              # Dữ liệu gốc, không sửa tay (docs/02_du_lieu/cay_thu_muc.md)
│   ├── interim/                          # Kết quả trung gian (danh sách bão)
│   ├── processed/                        # Bảng huấn luyện cuối cùng (trống)
│   └── external/                         # Dữ liệu phụ, ví dụ ranh giới tỉnh (trống)
├── scripts/                              # TẬP LỆNH CHẠY
│   ├── cao_du_lieu/                      # Tải dữ liệu từ nguồn về data/raw/
│   │   ├── fetch_raw.py                  # Tải toàn bộ dữ liệu gốc (đã chạy xong)
│   │   ├── fetch_imerg_sample.py         # Mẫu mưa IMERG theo tỉnh cho bão Kajiki
│   │   ├── fetch_era5_wind_sample.py     # Mẫu gió ERA5 theo tỉnh cho bão Kajiki
│   │   ├── fetch_gefs_du_bao.py          # GEFS dự báo lại 2000–2019 (mùa học)
│   │   └── fetch_gefs_van_hanh.py        # GEFS vận hành 2020–2025 (mùa test)
│   ├── xu_ly/                            # Xử lý data/raw/ thành bảng mẫu
│   │   └── process_data.py               # Tạo bảng mẫu, kiểm tra chất lượng, EDA
│   ├── huan_luyen/                       # Huấn luyện các vòng và hướng, các kiểm tra ERA5, GEFS
│   ├── test/                             # Tạo bảng mùa test và chạy test một lần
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
├── notebooks/                            # Sổ tay xem dữ liệu và kết quả
│   ├── data_process/                     # Dữ liệu và xử lý
│   │   ├── 01_xem_du_lieu.ipynb          # Xem dữ liệu gốc, bảng mẫu, bản đồ, EDA (mùa 1998–2019)
│   │   └── 05_xu_ly_du_lieu_bo_sung.ipynb # Biến độ ẩm, gió xung quanh tỉnh (bảng v3)
│   ├── training_report/                  # Báo cáo kết quả huấn luyện
│   │   ├── 02_ket_qua_vong1.ipynb
│   │   ├── 03_ket_qua_vong2.ipynb
│   │   ├── 04_ket_qua_vong3.ipynb
│   │   ├── 06_ket_qua_huong2.ipynb
│   │   ├── 07_ket_qua_huong3.ipynb
│   │   └── 08_ket_qua_test.ipynb         # Test 2020–2025: dự báo so với thực tế
│   └── colab_runner.ipynb                # Chạy dự án trên Google Colab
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
2. [docs/README.md](docs/README.md): mục lục tài liệu, nên bắt đầu từ khái niệm thời tiết.
3. [docs/04_bai_toan_va_mo_hinh/input_output.md](docs/04_bai_toan_va_mo_hinh/input_output.md): input và output.
4. [skills/README.md](skills/README.md): quy trình làm việc.
