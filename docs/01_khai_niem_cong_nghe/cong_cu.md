# Công cụ dùng trong dự án

Cột "Đã cài" và phiên bản được kiểm tra trong `.venv` ngày 2026-12-04.

Tệp này liệt kê công cụ của dự án và việc mỗi công cụ làm, dành cho người thực hiện, giảng viên hướng dẫn và trợ lý AI. Khái niệm mô hình: xem [hoc_may_co_ban.md](hoc_may_co_ban.md). Chỉ số: xem [chi_so_danh_gia.md](chi_so_danh_gia.md).

**"Đã cài" không có nghĩa là đã dùng trong mã.**

## 1. Môi trường

| Công cụ | Dùng để | Phiên bản |
|---|---|---|
| Python | Ngôn ngữ của dự án | 3.14.4 |
| `.venv` | Môi trường ảo riêng của dự án | |
| `requirements.txt` | Danh sách thư viện cần cài; **chưa ghim phiên bản** | |
| `Makefile` | Lệnh tắt: `setup`, `train`, `evaluate`, `predict`, `test` | |

Cài đặt từ thư mục gốc:

```bash
make setup
```

## 2. Lấy dữ liệu

| Công cụ | Dùng để | Đã cài | Đã dùng trong mã |
|---|---|---|---|
| Google Earth Engine (`earthengine-api`) | Tính mưa, khí quyển theo tỉnh trên máy chủ, không phải tải ảnh về. Cần tài khoản đã xác thực | 1.7.53 | Có, hai script lấy thử mẫu IMERG và ERA5 |
| requests | Tải tệp qua HTTP | 2.34.2 | Chưa |

Bản thân các nguồn dữ liệu được mô tả ở thư mục `02_du_lieu`.

## 3. Xử lý dữ liệu

| Công cụ | Dùng để | Đã cài | Đã dùng trong mã |
|---|---|---|---|
| pandas, numpy | Đọc, ghép, tính toán trên bảng | 3.1.2, 2.5.5 | Có |
| PyYAML | Đọc tệp cấu hình trong `configs/` | 6.0.4 | Có |
| geopandas, shapely | Xử lý hình học, dự kiến dùng để tính khoảng cách từ tâm bão tới đất liền và tới tỉnh | **Chưa cài**, chưa có trong `requirements.txt`; cần kiểm tra tương thích với Python 3.14 | Chưa |

## 4. Mô hình và giải thích

| Công cụ | Dùng để | Đã cài | Đã dùng trong mã |
|---|---|---|---|
| scikit-learn | Logistic regression, random forest, chia theo nhóm (`GroupKFold`), chỉ số đánh giá | 1.9.1 | Có, nhưng mới dùng `Ridge` của khung cũ |
| LightGBM | Mô hình gradient boosting | 4.7.0 | Chưa |
| SHAP | Giải thích đóng góp của đặc trưng | 0.54.1 | Chưa |
| joblib | Lưu và nạp mô hình đã học | 1.6.0 | Có |

## 5. Trình bày, kiểm thử

| Công cụ | Dùng để | Đã cài | Đã dùng trong mã |
|---|---|---|---|
| matplotlib | Biểu đồ, bản đồ | 3.11.2 | Chưa |
| JupyterLab | Khảo sát dữ liệu (EDA) | 4.6.6 | Chưa có notebook |
| pytest | Kiểm thử mã | 9.2.0 | Có, `tests/test_core.py` |
| Streamlit | Demo, **tùy chọn**, làm sau cùng | Chưa cài | Chưa |

## 6. Hiện trạng mã

| Phần | Trạng thái |
|---|---|
| `scripts/cao_du_lieu/fetch_imerg_sample.py`, `scripts/cao_du_lieu/fetch_era5_wind_sample.py` | Lấy thử mẫu nhỏ để kiểm tra đường lấy dữ liệu. Script IMERG còn lấy mưa sau mốc đổ bộ `t0`, là cách cũ |
| `scripts/xu_ly/process_data.py`, `src/forecasting/bao/` | **Đã chạy**: sinh thời điểm dự báo, tạo bảng mẫu mùa 1998–2019, kiểm tra, gán nhóm vào phần |
| `src/forecasting/`, `scripts/train.py`, `evaluate.py`, `predict.py` | **Khung dự báo chuỗi thời gian (hồi quy)**, chưa phù hợp bài toán hiện tại |
| Huấn luyện theo nhóm bão, chỉ số phân loại và xếp hạng | **Chưa làm** |

## 7. Quy tắc khi thêm công cụ (đề xuất)

- Chỉ thêm khi có việc cụ thể cần đến; ghi vào `requirements.txt` và tệp này.
- Ghim phiên bản trong `requirements.txt` trước khi chạy thí nghiệm chính thức, để chạy lại được.
- Không dùng mạng nơ-ron sâu hay mô hình nền tảng thời tiết: số cơn bão quá ít.
- Không đưa khóa, mật khẩu hay tệp xác thực vào kho mã.

## Lịch sử phiên bản

**Phiên bản hiện tại: 1.4.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 1.4 | 2026-12-04 | Bỏ đảo xa phía nam khỏi phép đo (số mẫu mới) và đưa địa hình, ERA5, độ ẩm đất vào bảng mẫu |
| 1.3 | 2026-12-04 | Đổi đường dẫn script sang `scripts/cao_du_lieu/` và `scripts/xu_ly/` |
| 1.2 | 2026-12-04 | Theo vùng 500 km |
| 1.1 | 2026-12-04 | Bỏ mục đích xác định điểm đổ bộ; ghi hiện trạng mã theo vùng 200 km |
| 1.0 | 2026-12-04 | Bỏ nhãn nháp sau khi góp ý |
| 0.1 | 2026-12-04 | Bản nháp đầu tiên |
