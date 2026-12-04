# Quy trình huấn luyện

Trạng thái: **dự kiến, chưa có mã**. Mọi thiết lập dưới đây là **đề xuất**. Bước trước đó (tạo bảng mẫu): [luong_du_lieu.md](luong_du_lieu.md). Bước sau: [kiem_thu.md](kiem_thu.md), [danh_gia.md](danh_gia.md).

## 1. Vào và ra

| | Nội dung | Nơi lưu |
|---|---|---|
| Vào | Bảng mẫu (cơn bão, [thời điểm `t`](../04_bai_toan_va_mo_hinh/input_output.md#3-thời-điểm-dự-báo-và-cơn-bão-được-xét), tỉnh), chỉ phần mùa bão 1998–2019 | `data/processed/` |
| Vào | Cấu hình: ngưỡng, mốc giờ, danh sách biến, tham số, seed | `configs/` |
| Ra | Mô hình đã học, kèm các thống kê dùng để tiền xử lý | `models/` |
| Ra | Cấu hình, seed, danh sách nhóm bão, kết quả từng phần | `experiments/` |
| Ra | Dự báo trên các phần kiểm chứng | `experiments/` |

## 2. Sơ đồ

```mermaid
flowchart TD
    A["Bảng mẫu 1998–2019"] --> B["Chia 5 phần theo nhóm bão"]
    B --> C["Mỗi lượt: học trên 4 phần,<br/>dự báo phần còn lại"]
    C --> D["Gom dự báo kiểm chứng"]
    D --> E["Chọn mô hình, tham số,<br/>ngưỡng xác suất"]
    E --> F["Học lại trên toàn bộ 1998–2019"]
    F --> G["Lưu và đóng băng"]
```

## 3. Các bước

| Bước | Việc | Điều phải giữ |
|---|---|---|
| 1 | Đọc bảng mẫu, kiểm tra thiếu và trùng dòng | Không đọc phần 2020–2025 |
| 2 | Gộp bão chồng thời gian thành nhóm, chia 5 phần | Mọi dòng của một nhóm nằm cùng một phần |
| 3 | Trong mỗi lượt, tính chuẩn hóa, điền thiếu, tần suất theo tỉnh | Chỉ tính trên 4 phần đang học |
| 4 | Học ba baseline trước, rồi đến các mô hình; tham số dò ở vòng trong của kiểm chứng lồng nhau | Mọi mô hình dùng cùng một cách chia |
| 5 | So các mô hình trên dự báo kiểm chứng, chọn tham số và ngưỡng xác suất | Không nhìn tập test |
| 6 | Học lại mô hình đã chọn và các baseline trên toàn bộ 1998–2019 | Dùng đúng tham số đã chọn, kể cả số cây |
| 7 | Lưu mô hình, cấu hình, seed | Đủ để chạy lại ra cùng kết quả |

Cách chia và lý do: [chia_tap.md](../02_du_lieu/chia_tap.md).

## 4. Mô hình

| Thứ tự | Mô hình | Vai trò |
|---|---|---|
| 1 | [Tần suất theo tỉnh](../01_khai_niem_cong_nghe/mo_hinh_climatology.md) | Baseline |
| 2 | [Khoảng cách tới tâm bão](../01_khai_niem_cong_nghe/mo_hinh_khoang_cach.md) | Baseline |
| 3 | Logistic chỉ dùng mưa 24 giờ trước `t` | Baseline |
| 4 | [Logistic regression](../01_khai_niem_cong_nghe/mo_hinh_logistic_regression.md) | Mô hình đơn giản |
| 5 | [LightGBM](../01_khai_niem_cong_nghe/mo_hinh_lightgbm.md) | Ứng viên làm mô hình chính ([điều kiện chọn](../04_bai_toan_va_mo_hinh/mo_hinh_va_danh_gia.md#3-chọn-mô-hình-chính)) |
| 6 | [Random forest](../01_khai_niem_cong_nghe/mo_hinh_random_forest.md) | So sánh |

**Đề xuất:** học riêng một mô hình cho mỗi tổ hợp loại nhãn (mưa, gió giật), ngưỡng và mốc 24, 48, 72 giờ. Nên làm mưa 24 giờ với một ngưỡng trước, chạy thông rồi mới mở rộng.

## 5. Chưa chốt

- Ngưỡng `R*`, `G*`.
- Danh sách biến đầu vào.
- Phạm vi dò tham số. Nên giữ nhỏ vì số cơn bão ít.
- Có hiệu chỉnh xác suất không.

## Lịch sử phiên bản

**Phiên bản hiện tại: 1.2.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 1.2 | 2026-12-04 | Thêm baseline thứ ba và kiểm chứng lồng nhau |
| 1.1 | 2026-12-04 | Dẫn định nghĩa thời điểm dự báo; LightGBM là ứng viên mô hình chính |
| 1.0 | 2026-12-04 | Bản đầu tiên |
