# Mô hình, huấn luyện và đánh giá

Trạng thái: **đã chốt** chỉ số chính, baseline thứ ba, kiểm chứng chéo lồng nhau và phạm vi tối thiểu (2026-12-04, giảng viên chưa xem); phần còn lại là **đề xuất**. Chưa huấn luyện mô hình nào.

Tệp này chỉ ghi **lựa chọn** của dự án và lý do. Cách mô hình và chỉ số hoạt động: [thư mục 01](../01_khai_niem_cong_nghe/README.md). Quy trình [huấn luyện](../03_kien_truc/huan_luyen.md), [kiểm thử](../03_kien_truc/kiem_thu.md), [đánh giá](../03_kien_truc/danh_gia.md). Bài toán: [input_output.md](input_output.md).

## 1. Bài toán ràng buộc lựa chọn thế nào

| Đặc điểm | Hệ quả |
|---|---|
| Số cơn bão độc lập ít (265 cơn dưới 500 km, gộp thành [213 nhóm](../02_du_lieu/chia_tap.md)) | Mô hình đơn giản, ít biến, thử ít tổ hợp tham số |
| Các dòng cùng một cơn rất giống nhau | Chia theo **mã nhóm bão**, không theo dòng và không chỉ theo `SID` |
| Mưa vượt ngưỡng nhiều khả năng là sự kiện hiếm (trung bình tỉnh trên 100 mm: khoảng 1,5% số dòng 1998–2019) | Không dùng accuracy |
| Cần xếp hạng tỉnh | Đánh giá cả xác suất lẫn thứ hạng |

## 2. Mô hình

| Thứ tự làm | Mô hình | Vai trò |
|---|---|---|
| 1 | [Tần suất theo tỉnh](../01_khai_niem_cong_nghe/mo_hinh_climatology.md) | Baseline |
| 2 | [Khoảng cách tới tâm bão](../01_khai_niem_cong_nghe/mo_hinh_khoang_cach.md) | Baseline, mốc phải vượt |
| 3 | Logistic chỉ dùng mưa 24 giờ trước `t` | Baseline thứ ba (đã chốt) |
| 4 | [Logistic regression](../01_khai_niem_cong_nghe/mo_hinh_logistic_regression.md) | Mô hình đơn giản |
| 5 | [LightGBM](../01_khai_niem_cong_nghe/mo_hinh_lightgbm.md) | **Ứng viên** làm mô hình chính |
| 6 | [Random forest](../01_khai_niem_cong_nghe/mo_hinh_random_forest.md) | So sánh; cắt được nếu trễ |

**Nếu trễ (đã chốt)**, giữ tối thiểu: mưa 24 giờ, một ngưỡng, các baseline, logistic regression, LightGBM. Cắt 48 và 72 giờ, gió giật, random forest; nhãn phụ phân vị 90 cũng cắt được.

**Không dùng:** mạng nơ-ron sâu, Transformer, mô hình nền tảng thời tiết (quá ít cơn bão), SMOTE. Trọng số lớp mặc định không dùng ([lý do](../01_khai_niem_cong_nghe/hoc_may_co_ban.md#5-sự-kiện-hiếm)).

## 3. Chọn mô hình chính

- LightGBM chỉ làm mô hình chính nếu **hơn logistic regression rõ** trên dự báo kiểm chứng (1998–2019).
- "Hơn rõ": khoảng tin cậy của hiệu số trên chỉ số chính nằm hoàn toàn về phía LightGBM.
- Nếu không, chọn logistic regression vì đơn giản và đọc được hệ số.
- Quyết định này đưa ra **trước** khi chạy test.

## 4. Thiếu giá trị gió bão

`CMA_WIND` thiếu ở một phần đáng kể các thời điểm ([số đếm](input_output.md#số-đếm-sơ-bộ)).

| Mô hình | Cách xử lý |
|---|---|
| LightGBM | Để nguyên giá trị thiếu |
| Logistic regression, random forest | Điền bằng giá trị tính trên phần train của từng lần chia, thêm cột đánh dấu thiếu |

## 5. Đánh giá

- **Chỉ số chính (đã chốt):** Brier skill score so với baseline khoảng cách, kèm hiệu số Brier và PR-AUC.
- Học và chọn trên 1998–2019, **kiểm chứng chéo lồng nhau** theo nhóm bão (đã chốt): vòng trong dò ít tham số, vòng ngoài chấm điểm; test 2020–2025 chạy một lần: [chia_tap.md](../02_du_lieu/chia_tap.md).
- Chỉ số: PR-AUC, ROC-AUC, Brier, Brier skill score so với các baseline, độ trúng top-k, Spearman: [chi_so_danh_gia.md](../01_khai_niem_cong_nghe/chi_so_danh_gia.md).
- Khoảng tin cậy lấy mẫu lại theo **nhóm bão**.
- Cơn bão ở lâu trong vùng có nhiều thời điểm hơn. Với top-k và Spearman, tính trung bình trong từng cơn trước rồi mới trung bình giữa các cơn.
- Xét mọi tỉnh, và báo thêm riêng nhóm tỉnh cách tâm bão dưới 500 km, vì nhiều tỉnh ở rất xa làm điểm dễ đẹp.
- Tách kết quả theo mốc 24 giờ (chính), 48, 72 giờ; theo ngưỡng; mưa và gió giật riêng; trước và sau khi tâm bão đã vào đất liền.
- Giải thích bằng SHAP.

**Thành công** nghĩa là mô hình chính hơn **baseline khoảng cách** ở nhãn mưa 24 giờ, với khoảng tin cậy của hiệu số không chứa 0. Không đạt thì vẫn báo cáo đúng như vậy. Cách kết luận từng tình huống: [danh_gia.md](../03_kien_truc/danh_gia.md#4-cách-kết-luận-đề-xuất).

## 6. Chọn mốc cho nhãn mức nguy cơ

Định nghĩa nhãn: [input_output.md](input_output.md#nhãn-mức-nguy-cơ). Mốc 0,20; 0,40; 0,60 hiện là **tạm**.

- Chốt trên dự báo kiểm chứng (1998–2019), riêng cho mưa và cho gió giật, trước khi chạy test.
- Với mỗi mốc, xem từ mức đó trở lên bắt được bao nhiêu phần sự kiện thật và báo nhầm bao nhiêu.
- Với mỗi mức, báo thêm số dòng và tỷ lệ sự kiện thật xảy ra. Sự kiện hiếm có thể làm các mức cao gần như trống.
- Tiêu chí cụ thể để chọn mốc **chưa chốt**.
- Mức chỉ là lớp trình bày: các chỉ số ở mục 5 vẫn tính trên xác suất.
- Mô hình gió không hơn baseline thì hiện xác suất kèm cảnh báo, hoặc bỏ nhãn gió.

## 7. Chưa chốt

| Điểm | Gợi ý, chưa bàn |
|---|---|
| Giá trị k của top-k | Chọn sau khi đếm số tỉnh vượt ngưỡng mỗi lần dự báo |
| Hiệu chỉnh xác suất | Chỉ làm nếu đủ mẫu |
| Phạm vi dò tham số | Giữ nhỏ |
| Phạm vi tỉnh khi báo cáo | Xét mọi tỉnh, báo thêm riêng nhóm cách tâm bão dưới 500 km |

## 8. Việc cần làm trước khi huấn luyện

- [x] Viết mã tạo bảng (cơn bão, thời điểm, tỉnh) theo vùng 500 km, 34 tỉnh.
- [ ] Đổi khung `src/forecasting/` (đang là hồi quy chuỗi thời gian) sang chia theo nhóm bão và chỉ số phân loại, xếp hạng.
- [ ] Đếm lại số mẫu vượt ngưỡng trên 1998–2019 bằng mã trong dự án, rồi chốt `R*`.
- [x] Chốt chỉ số chính trước khi so mô hình (2026-12-04).
- [ ] Chốt mốc mức nguy cơ trên dữ liệu kiểm chứng trước khi chạy test.

Công cụ: [cong_cu.md](../01_khai_niem_cong_nghe/cong_cu.md). Tài liệu tham khảo: [tai_lieu_tham_khao.md](../05_tham_khao/tai_lieu_tham_khao.md).

## Lịch sử phiên bản

**Phiên bản hiện tại: 2.1.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 2.1 | 2026-12-04 | Bỏ đảo xa phía nam khỏi phép đo (số mẫu mới) và đưa địa hình, ERA5, độ ẩm đất vào bảng mẫu |
| 2.0 | 2026-12-04 | Chốt chỉ số chính, baseline thứ ba, kiểm chứng lồng nhau, phạm vi tối thiểu; số cơn theo vùng 500 km |
| 1.1 | 2026-12-04 | Thêm mục chọn mốc cho nhãn mức nguy cơ |
| 1.0 | 2026-12-04 | Bản đầu tiên: vai trò mô hình, điều kiện chọn mô hình chính, cách đánh giá |
