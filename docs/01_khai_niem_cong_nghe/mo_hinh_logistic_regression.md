# Mô hình: logistic regression

**Chưa cài đặt trong mã.** Vai trò dự kiến: mô hình đơn giản, giải thích được.

Khái niệm chung: xem [hoc_may_co_ban.md](hoc_may_co_ban.md).

## 1. Là gì

Mô hình cộng các đặc trưng theo trọng số thành một điểm số `z`, rồi đổi `z` thành xác suất từ 0 đến 1.

## 2. Công thức

`z = b0 + b1 × x1 + b2 × x2 + ...`

`p = 1 / (1 + e^(−z))`

Học là tìm các hệ số `b` sao cho xác suất khớp với nhãn nhất. Hệ số dương nghĩa là đặc trưng tăng thì xác suất tăng, khi các đặc trưng khác giữ nguyên.

## 3. Ví dụ (hệ số và số liệu giả)

`z = −1,0 − 0,01 × khoảng cách tâm bão tới tỉnh (km) + 0,004 × độ cao (m)`

Tỉnh cách tâm 80 km, cao trung bình 350 m: `z` = −1,0 − 0,8 + 1,4 = −0,4, suy ra `p` ≈ 0,40.

## 4. Thiết lập cần quan tâm (scikit-learn, `LogisticRegression`)

| Tham số | Ý nghĩa | Mặc định ở bản 1.9.1 | Dự án (đề xuất) |
|---|---|---|---|
| `C` | Nghịch đảo độ mạnh regularization; càng nhỏ càng phạt mạnh | 1,0 | Chọn bằng kiểm chứng chéo theo cơn bão |
| `l1_ratio` | 0 là L2 (thu nhỏ hệ số), 1 là L1 (có thể đưa hệ số về 0) | 0 | Giữ L2 |
| `max_iter` | Số vòng lặp tối đa | 100 | Tăng nếu báo chưa hội tụ |
| `class_weight` | Trọng số lớp | Không | Giữ không |

## 5. Chuẩn bị dữ liệu

- **Chuẩn hóa** đặc trưng về cùng thang đo, học trên train.
- Không nhận giá trị thiếu: phải điền trước, cách điền học trên train. Gió bão `CMA_WIND` thiếu ở một phần thời điểm; **đề xuất** thêm cột đánh dấu thiếu ([input](../04_bai_toan_va_mo_hinh/input_output.md#4-input)).
- Hướng (độ) đổi thành `sin` và `cos`, vì 359° và 1° gần nhau.
- Quan hệ không thẳng phải tự tạo biến, ví dụ logarit của khoảng cách.

## 6. Điểm mạnh, điểm yếu

| Điểm mạnh | Điểm yếu |
|---|---|
| Ít tham số, ổn định khi ít cơn bão | Chỉ nắm quan hệ tuyến tính theo `z` nếu không tạo thêm biến |
| Đọc được hệ số | Biến tương quan mạnh làm hệ số khó đọc |
| Xác suất thường khá sát nếu mô hình phù hợp, vẫn phải kiểm tra | Không tự tìm tương tác giữa các biến |

## 7. Quy tắc khi viết mã (đề xuất)

- Đặt điền thiếu, chuẩn hóa và mô hình trong một `Pipeline`, để mỗi lần chia chỉ học trên train.
- Chọn `C` bằng `GroupKFold` với khóa là mã nhóm bão ([chia tập](../02_du_lieu/chia_tap.md#1-đề-xuất)).
- Lưu hệ số, `C` và seed vào `experiments/`.
- Không đọc hệ số như quan hệ nguyên nhân.

## Nguồn

- [scikit-learn: logistic regression](https://scikit-learn.org/stable/modules/linear_model.html#logistic-regression). Giá trị mặc định đọc trực tiếp từ bản đã cài; nội dung trang chưa đối chiếu lại.

## Lịch sử phiên bản

**Phiên bản hiện tại: 1.1.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 1.1 | 2026-12-04 | Đồng bộ khóa chia nhóm, tên đặc trưng, giá trị thiếu |
| 1.0 | 2026-12-04 | Chuyển thành bản chính thức |
| 0.1 | 2026-12-04 | Bản nháp đầu tiên |
