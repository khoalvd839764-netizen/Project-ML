# Mô hình: LightGBM

**Chưa cài đặt trong mã.** Vai trò dự kiến: mô hình cây tăng cường, **đề xuất** làm mô hình chính; quyết định ghi ở thư mục `04_bai_toan_va_mo_hinh`.

Khái niệm chung: xem [hoc_may_co_ban.md](hoc_may_co_ban.md).

## 1. Là gì

LightGBM là một thư viện **gradient boosting trên cây quyết định**: các cây nhỏ được thêm lần lượt, cây sau sửa phần sai mà các cây trước còn để lại.

## 2. Cách hoạt động

1. Bắt đầu từ một dự đoán chung cho mọi mẫu.
2. Tính mức sai của dự đoán hiện tại trên từng mẫu train.
3. Học một cây nhỏ để giảm mức sai đó.
4. Cộng một phần đóng góp của cây vào dự đoán (phần này là **learning rate**).
5. Lặp lại; cuối cùng đổi tổng thành xác suất.

LightGBM phát triển cây **theo lá** (tách lá làm giảm sai nhiều nhất), nên `num_leaves` là tham số chính để giới hạn độ phức tạp.

## 3. Khác random forest

| | Random forest | LightGBM |
|---|---|---|
| Quan hệ giữa các cây | Độc lập | Nối tiếp |
| Kết quả | Trung bình | Cộng dồn |
| Thêm nhiều cây | Điểm thường ổn định dần | Có thể quá khớp |

## 4. Thiết lập cần quan tâm (`LGBMClassifier`)

| Tham số | Ý nghĩa | Mặc định ở bản 4.7.0 | Dự án (đề xuất) |
|---|---|---|---|
| `n_estimators` | Số cây | 100 | Chọn cùng `learning_rate` |
| `learning_rate` | Phần đóng góp của mỗi cây | 0,1 | Nhỏ hơn |
| `num_leaves` | Số lá tối đa mỗi cây | 31 | Nhỏ hơn nhiều |
| `max_depth` | Độ sâu tối đa | −1 (không giới hạn) | Giới hạn |
| `min_child_samples` | Số dòng tối thiểu mỗi lá | 20 | Tăng cao hơn nhiều |
| `reg_lambda` | Regularization L2 | 0 | Thử giá trị lớn hơn 0 |
| `subsample`, `subsample_freq` | Lấy một phần dòng cho mỗi cây; `subsample` chỉ có tác dụng khi `subsample_freq` lớn hơn 0 | 1,0 và 0 | Thử |
| `colsample_bytree` | Phần đặc trưng cho mỗi cây | 1,0 | Thử |

Khoảng giá trị cụ thể **chưa chốt**.

## 5. Điểm mạnh, điểm yếu

| Điểm mạnh | Điểm yếu |
|---|---|
| Thường mạnh trên dữ liệu bảng | Nhiều tham số, dễ quá khớp khi ít cơn bão |
| Tự xử lý giá trị thiếu, không cần chuẩn hóa | Chỉnh nhiều trên ít dữ liệu dễ cho kết quả may rủi |
| Dùng được SHAP cho cây | Xác suất cần kiểm tra hiệu chỉnh |

## 6. Bẫy riêng của dự án

- `min_child_samples` đếm **dòng**, không đếm cơn bão. Một lá đủ 200 dòng vẫn có thể chỉ đến từ một hai cơn bão.
- **Dừng sớm** (early stopping) phải dùng phần validation tách theo cơn bão. Không dùng test để chọn số cây.
- Điểm validation đã dùng để dừng sớm hoặc chọn tham số thì lạc quan hơn thực tế.

## 7. Quy tắc khi viết mã (đề xuất)

- Chọn thiết lập bằng `GroupKFold` với khóa là mã nhóm bão ([chia tập](../02_du_lieu/chia_tap.md#1-đề-xuất)).
- Thử ít tổ hợp tham số, ghi lại tất cả vào `experiments/`.
- Cố định seed.
- Luôn báo cáo cạnh logistic regression và các baseline; nếu LightGBM không hơn rõ thì nói rõ như vậy.

## Nguồn

- Ke, G. và cộng sự (2017). LightGBM: A Highly Efficient Gradient Boosting Decision Tree. *NeurIPS*. Chưa đọc lại toàn văn khi viết tệp này.
- [Tài liệu tham số LightGBM](https://lightgbm.readthedocs.io/en/latest/Parameters.html). Giá trị mặc định đọc trực tiếp từ bản đã cài.

## Lịch sử phiên bản

**Phiên bản hiện tại: 1.2.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 1.2 | 2026-12-04 | Có thêm baseline thứ ba |
| 1.1 | 2026-12-04 | Đồng bộ khóa chia nhóm |
| 1.0 | 2026-12-04 | Chuyển thành bản chính thức |
| 0.1 | 2026-12-04 | Bản nháp đầu tiên |
