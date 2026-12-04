# Kiến trúc: tổng quan

Trạng thái ghi trong tệp này kiểm tra ngày 2026-12-04.

## 1. Hệ thống làm gì

Khi có bão, tại mỗi thời điểm dự báo, hệ thống cho biết xác suất mưa cực đoan (đầu ra phụ: gió giật mạnh) của từng tỉnh và xếp hạng các tỉnh. Mỗi mẫu là (cơn bão, thời điểm dự báo `t`, tỉnh). Thời điểm dự báo (**đã chốt**) là các mốc 6 giờ mà tại đó tâm bão cách đất liền Việt Nam dưới 500 km. Chi tiết bài toán: [input_output.md](../04_bai_toan_va_mo_hinh/input_output.md).

**Hiện mới xong phần lấy dữ liệu gốc. Chưa có bảng huấn luyện, chưa huấn luyện mô hình nào cho bài toán này.**

## 2. Các thành phần

```mermaid
flowchart LR
    A["Lấy dữ liệu"] -.-> B["Tạo bảng mẫu"]
    B -.-> C["Huấn luyện"]
    C -.-> D["Đánh giá"]
    C -.-> E["Dự báo"]

    classDef dachay fill:#d4edda,stroke:#2e7d32,color:#000
    classDef dukien fill:#ffffff,stroke:#888888,stroke-dasharray:5 5,color:#000
    class A dachay
    class C,D,E dukien
    classDef dodang fill:#fff3cd,stroke:#b8860b,color:#000
    class B dachay
```

| Thành phần | Việc | Mã nằm ở | Trạng thái |
|---|---|---|---|
| Lấy dữ liệu | Tải dữ liệu gốc, lập danh sách bão | `scripts/cao_du_lieu/` | Đã chạy |
| Tạo bảng mẫu | Gộp theo tỉnh, tính đặc trưng và nhãn | `src/forecasting/bao/`, `scripts/xu_ly/` | Đã chạy |
| Huấn luyện | Chia theo nhóm bão, học mô hình | Chỉ có khung cũ | Dự kiến |
| Đánh giá | Chỉ số phân loại và xếp hạng | Chỉ có khung cũ | Dự kiến |
| Dự báo | Xác suất, xếp hạng tỉnh | Chỉ có khung cũ | Dự kiến |

Từng bước và nơi lưu: [luong_du_lieu.md](luong_du_lieu.md).

## 3. Bản đồ mã

| Trạng thái | Nghĩa |
|---|---|
| **Đã chạy** | Đã chạy và có kết quả cho bài toán này, dù có thể mới ở quy mô mẫu |
| **Đang dở** | Chạy được một phần, chưa xong |
| **Khung cũ** | Viết cho dự báo chuỗi thời gian (hồi quy), chưa dùng được cho bài toán này |
| **Dự kiến** | Chưa có mã |

| Tệp | Việc | Trạng thái |
|---|---|---|
| `scripts/cao_du_lieu/fetch_raw.py` | Tải ranh giới tỉnh, lập danh sách bão, tải địa hình, mưa, khí quyển, độ ẩm đất, trạm đo; chạy thử và đối chiếu bão Kajiki | Đã chạy |
| `scripts/xu_ly/process_data.py` | Tạo bảng mẫu mùa học (bão và mưa), kiểm tra chất lượng, EDA | Đã chạy |
| `src/forecasting/bao/` | Hình học tỉnh, mốc `t`, mưa, địa hình, ERA5, đất, bảng mẫu, chia phần, kiểm tra | Đã chạy |
| `configs/bao.yaml` | Cấu hình xử lý dữ liệu | Đã chạy |
| `tests/test_bao.py` | Kiểm thử rò rỉ, cửa sổ giờ, nhóm, số đếm | Đã chạy |
| `scripts/cao_du_lieu/fetch_imerg_sample.py` | Lấy mẫu mưa theo tỉnh cho bão Kajiki 2025 | Đã chạy (mẫu) |
| `scripts/cao_du_lieu/fetch_era5_wind_sample.py` | Lấy mẫu gió theo tỉnh cho bão Kajiki 2025 | Đã chạy (mẫu) |
| `src/forecasting/utils.py` | Đọc cấu hình, đặt seed, tạo thư mục cho mỗi lần chạy | Khung cũ; phần tiện ích này dùng lại được |
| `src/forecasting/data/loader.py` | Đọc một CSV, chia theo mốc thời gian | Khung cũ |
| `src/forecasting/features/build.py` | Đặc trưng trễ và trung bình trượt | Khung cũ |
| `src/forecasting/pipeline.py` | Nối đọc, tạo đặc trưng, chia tập | Khung cũ |
| `src/forecasting/models/` | Persistence, ridge | Khung cũ |
| `src/forecasting/metrics.py` | MAE, RMSE, MAPE | Khung cũ |
| `scripts/train.py`, `evaluate.py`, `predict.py` | Huấn luyện, đánh giá, dự báo theo khung | Khung cũ |
| `configs/base.yaml` | Cấu hình của khung | Khung cũ |
| `tests/test_core.py` | Ba kiểm thử cho khung, đều đạt | Khung cũ |

Lưu ý:

- `make train`, `make evaluate`, `make predict` chưa dùng được: cấu hình trỏ tới `data/raw/data.csv`, tệp này không có.
- Ba kiểm thử trong `test_core.py` chỉ kiểm khung cũ, không kiểm tra gì cho bài toán bão.
- Hàm gộp ô lưới theo đa giác tỉnh cho bảng mẫu nằm ở `src/forecasting/bao/geo.py`; `fetch_raw.py` còn bản riêng cho phần đối chiếu.

Thư viện đã cài: [cong_cu.md](../01_khai_niem_cong_nghe/cong_cu.md).

## 4. Ràng buộc thiết kế

Mã viết sau này phải giữ các điều sau:

| Ràng buộc | Lý do | Mã hiện tại |
|---|---|---|
| Không sửa tay `data/raw/`; mọi bảng sau đó tạo lại được bằng mã | Chạy lại và kiểm tra được | `fetch_raw.py` ghi nguồn và mã kiểm tra vào `manifest.csv` |
| Đặc trưng chỉ dùng thông tin có tại hoặc trước thời điểm dự báo | Tránh rò rỉ | Chưa có |
| Mọi dòng của một nhóm bão nằm cùng một phần khi chia | Các dòng cùng bão rất giống nhau | Chưa có |
| Thống kê (chuẩn hóa, điền thiếu, tần suất theo tỉnh) chỉ tính trên phần học | Tránh rò rỉ | Chưa có |
| Mỗi lần huấn luyện lưu cấu hình và seed vào `experiments/` | Lặp lại được kết quả | `train.py` của khung đã lưu cấu hình |
| Vùng, ngưỡng, ranh giới, cách lấy mưa của tỉnh là tham số cấu hình, không viết cứng | `R*` còn đổi; đã từng đổi vùng dự báo | Chưa có |

Cách chia tập: [chia_tap.md](../02_du_lieu/chia_tap.md). Danh sách kiểm tra rò rỉ: [kiem-tra-ro-ri](../../skills/kiem-tra-ro-ri/SKILL.md).

## 5. Bước kế tiếp: luồng chạy thử tối thiểu (đề xuất)

Mục đích: đi hết từ dữ liệu gốc đến một con số đánh giá, trên phạm vi nhỏ, để lộ chỗ vướng trước khi viết đầy đủ.

| Mục | Nội dung |
|---|---|
| Dữ liệu | IBTrACS, ranh giới tỉnh, mưa IMERG. Chưa cần ERA5, ERA5-Land, địa hình |
| Phạm vi | Vài cơn bão thuộc giai đoạn học 1998–2019 |
| Mô hình | Ba baseline ([tần suất theo tỉnh](../01_khai_niem_cong_nghe/mo_hinh_climatology.md), [khoảng cách tới tâm bão](../01_khai_niem_cong_nghe/mo_hinh_khoang_cach.md), mưa 24 giờ trước `t`) và logistic regression |
| Xong khi | Một lệnh tạo được bảng (cơn bão, thời điểm, tỉnh), chia theo nhóm bão và in ra chỉ số |

- Con số thu được **chỉ để kiểm tra luồng**, không dùng để kết luận hay chọn ngưỡng.
- Không dùng bão thuộc giai đoạn test cho việc này. Mẫu Kajiki 2025 nằm trong giai đoạn đó, chỉ nên dùng để đối chiếu số liệu tải về.
- Dữ liệu gốc đã tải đủ (2026-12-04), nên chọn vài cơn trực tiếp từ `data/raw/`.
- Cấu hình chạy theo [các mục đã chốt](../06_quy_trinh/quytrinhduan.md#13-đã-chốt-cho-vòng-0): 500 km, 34 tỉnh, trung bình tỉnh, 100 mm.

Sau khi luồng này chạy, cập nhật lại tệp này theo mã thật.

## 6. Chưa chốt có ảnh hưởng đến kiến trúc

| Điều chưa chốt | Ảnh hưởng |
|---|---|
| `R*` chính thức (tạm 100 mm), `G*` | Nhãn; nên giữ giá trị liên tục trong bảng để đổi ngưỡng không phải tính lại |
| Có chạy dự báo thời gian thực không | IMERG và ERA5 bản cuối có độ trễ; hiện thiết kế cho số liệu hồi cứu |

Liên quan: [input_output.md](../04_bai_toan_va_mo_hinh/input_output.md#7-chưa-chốt), mục 7; [chia_tap.md](../02_du_lieu/chia_tap.md), mục 6.

## Lịch sử phiên bản

**Phiên bản hiện tại: 2.3.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 2.3 | 2026-12-04 | Bỏ đảo xa phía nam khỏi phép đo (số mẫu mới) và đưa địa hình, ERA5, độ ẩm đất vào bảng mẫu |
| 2.2 | 2026-12-04 | Đổi đường dẫn script sang `scripts/cao_du_lieu/` và `scripts/xu_ly/` |
| 2.1 | 2026-12-04 | Thêm phần tạo bảng mẫu đã có mã |
| 2.0 | 2026-12-04 | Theo các quyết định vòng 0: vùng 500 km, baseline, bảng điều chưa chốt |
| 1.2 | 2026-12-04 | Lấy dữ liệu chuyển sang đã chạy; bỏ việc chờ tải mưa |
| 1.1 | 2026-12-04 | Thời điểm dự báo theo vùng 200 km đã chốt; cập nhật bảng điều chưa chốt |
| 1.0 | 2026-12-04 | Bản đầu tiên |
