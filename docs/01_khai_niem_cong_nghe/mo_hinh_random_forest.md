# Mô hình: random forest

**Chưa cài đặt trong mã.** Vai trò dự kiến: mô hình cây để so sánh.

Khái niệm chung: xem [hoc_may_co_ban.md](hoc_may_co_ban.md).

## 1. Là gì

Rất nhiều **cây quyết định** được học độc lập, rồi lấy trung bình xác suất của chúng.

## 2. Cách hoạt động

1. Mỗi cây học trên một mẫu lấy ngẫu nhiên có lặp từ dữ liệu train.
2. Ở mỗi lần chia nhánh, cây chỉ được chọn trong một phần ngẫu nhiên các đặc trưng.
3. Mỗi lá giữ tỷ lệ mẫu vượt ngưỡng rơi vào lá đó.
4. Xác suất cuối là trung bình của các cây.

Hai yếu tố ngẫu nhiên làm các cây khác nhau, nên trung bình ổn định hơn một cây đơn lẻ.

## 3. Ví dụ (số liệu giả)

| Cây | Đường đi của mẫu | Xác suất ở lá |
|---|---|---|
| 1 | Khoảng cách tâm bão tới tỉnh dưới 150 km, độ cao trên 200 m | 0,70 |
| 2 | Khoảng cách tâm bão tới tỉnh dưới 120 km | 0,60 |
| 3 | Độ ẩm đất cao, khoảng cách tâm bão tới tỉnh dưới 250 km | 0,50 |

Rừng ba cây này trả về (0,70 + 0,60 + 0,50) / 3 = 0,60. Thực tế dùng hàng trăm cây.

## 4. Thiết lập cần quan tâm (scikit-learn, `RandomForestClassifier`)

| Tham số | Ý nghĩa | Mặc định ở bản 1.9.1 | Dự án (đề xuất) |
|---|---|---|---|
| `n_estimators` | Số cây | 100 | Vài trăm, đến khi điểm ổn định |
| `max_depth` | Độ sâu tối đa | Không giới hạn | Giới hạn |
| `min_samples_leaf` | Số dòng tối thiểu mỗi lá | 1 | Tăng cao hơn nhiều |
| `max_features` | Số đặc trưng được xét mỗi lần chia | `sqrt` | Thử vài giá trị |
| `class_weight` | Trọng số lớp | Không | Giữ không |

Khoảng giá trị cụ thể **chưa chốt**.

## 5. Điểm mạnh, điểm yếu

| Điểm mạnh | Điểm yếu |
|---|---|
| Tự nắm quan hệ cong và tương tác | Mặc định cho cây rất sâu, dễ thuộc lòng từng cơn bão |
| Không cần chuẩn hóa | Xác suất có thể bị co về giữa, cần kiểm tra hiệu chỉnh |
| Ít nhạy với thiết lập hơn gradient boosting | Mô hình nặng, khó đọc trực tiếp |

## 6. Bẫy riêng của dự án: điểm out-of-bag

Random forest có sẵn điểm **out-of-bag** (đánh giá mỗi cây trên các dòng nó không được học). Việc lấy mẫu này diễn ra **theo dòng**, không theo cơn bão: một dòng "ngoài túi" thường có nhiều dòng gần giống của cùng cơn bão nằm trong túi. Điểm này vì vậy **đẹp giả**.

## 7. Quy tắc khi viết mã (đề xuất)

- Không dùng `oob_score` để chọn thiết lập hay báo cáo.
- Chọn thiết lập bằng `GroupKFold` với khóa là mã nhóm bão ([chia tập](../02_du_lieu/chia_tap.md#1-đề-xuất)).
- Cố định `random_state` và lưu vào `experiments/`.
- Giải thích bằng SHAP, không chỉ dựa vào độ quan trọng mặc định của cây.

## Nguồn

- Breiman, L. (2001). Random Forests. *Machine Learning*, 45, 5–32. Chưa đọc lại toàn văn khi viết tệp này.
- [scikit-learn: random forests](https://scikit-learn.org/stable/modules/ensemble.html#random-forests). Giá trị mặc định đọc trực tiếp từ bản đã cài.

## Lịch sử phiên bản

**Phiên bản hiện tại: 1.1.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 1.1 | 2026-12-04 | Đồng bộ khóa chia nhóm và tên đặc trưng khoảng cách |
| 1.0 | 2026-12-04 | Chuyển thành bản chính thức |
| 0.1 | 2026-12-04 | Bản nháp đầu tiên |
