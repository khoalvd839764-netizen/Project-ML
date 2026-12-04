# Chỉ số đánh giá

**Chưa có kết quả đánh giá nào.**

Tệp này giải thích các chỉ số dùng để đánh giá mô hình, dành cho người thực hiện, giảng viên hướng dẫn và trợ lý AI. Mô hình, baseline, chia dữ liệu: xem [hoc_may_co_ban.md](hoc_may_co_ban.md).

Mục ghi **đề xuất** hoặc **chưa chốt** chưa được dùng như kết luận.

## 1. Vì sao không dùng accuracy

**Accuracy** là tỷ lệ dự đoán đúng. Khi sự kiện hiếm, nó gây hiểu lầm: nếu chỉ 5% mẫu có mưa vượt ngưỡng thì mô hình luôn đoán "không" đạt accuracy 95% mà không phát hiện được gì (con số 5% là **giả**, để minh họa).

## 2. Ví dụ dùng chung

**Toàn bộ số liệu trong tệp này là giả.** Một lần dự báo cho 10 tỉnh, trong đó 3 tỉnh thật sự mưa vượt ngưỡng.

| Tỉnh | Thực tế (1 = vượt ngưỡng) | Xác suất của mô hình | Xác suất của baseline khoảng cách |
|---|---|---|---|
| A | 1 | 0,90 | 0,60 |
| B | 1 | 0,70 | 0,50 |
| C | 0 | 0,60 | 0,60 |
| D | 0 | 0,40 | 0,50 |
| E | 1 | 0,30 | 0,30 |
| F | 0 | 0,20 | 0,30 |
| G | 0 | 0,10 | 0,20 |
| H | 0 | 0,10 | 0,10 |
| I | 0 | 0,05 | 0,10 |
| J | 0 | 0,05 | 0,10 |

Baseline climatology trong ví dụ gán 0,20 cho mọi tỉnh.

## 3. Cảnh báo đúng và sai: precision, recall

Muốn đổi xác suất thành "cảnh báo" hay "không" phải chọn một **ngưỡng xác suất**. Ngưỡng này chọn trên validation, **chưa chốt**.

| | Thực tế có | Thực tế không |
|---|---|---|
| **Cảnh báo** | TP: bắt đúng | FP: báo động giả |
| **Không cảnh báo** | FN: bỏ sót | TN: im lặng đúng |

| Chỉ số | Công thức | Câu hỏi | Ví dụ, ngưỡng 0,5 (cảnh báo A, B, C) |
|---|---|---|---|
| Precision | TP / (TP + FP) | Trong các cảnh báo, bao nhiêu phần đúng? | 2/3 ≈ 0,67 |
| Recall | TP / (TP + FN) | Trong các sự kiện thật, bắt được bao nhiêu phần? | 2/3 ≈ 0,67 (bỏ sót E) |

Hạ ngưỡng thì recall thường tăng còn precision thường giảm.

## 4. Không phụ thuộc một ngưỡng: PR-AUC, ROC-AUC

| Chỉ số | Là gì | Mức đoán ngẫu nhiên | Ví dụ |
|---|---|---|---|
| **PR-AUC** | Tóm tắt precision và recall qua mọi ngưỡng; dự án tính bằng average precision | Xấp xỉ tỷ lệ sự kiện (ở ví dụ: 0,30) | 0,87 |
| **ROC-AUC** | Xác suất một mẫu có sự kiện được xếp cao hơn một mẫu không có | 0,50 | 0,90 |

- PR-AUC hợp với sự kiện hiếm. ROC-AUC có thể trông đẹp dù báo động giả còn nhiều.
- Vì mức ngẫu nhiên của PR-AUC bằng tỷ lệ sự kiện, **không so trực tiếp** PR-AUC giữa các ngưỡng mưa hay các mốc thời gian khác nhau.

## 5. Chất lượng xác suất: Brier

**Brier score** là trung bình của (xác suất − thực tế)². Càng thấp càng tốt, 0 là hoàn hảo.

**Brier skill score (BSS)** = 1 − Brier của mô hình / Brier của baseline. Lớn hơn 0 là tốt hơn baseline, bằng 0 là ngang, âm là kém hơn.

| Cách dự báo | Brier | BSS của mô hình so với cách này |
|---|---|---|
| Mô hình | 0,118 | |
| Climatology | 0,220 | 0,47 |
| Khoảng cách tới tâm bão | 0,167 | 0,30 |

Cùng một mô hình, BSS so với climatology cao hơn hẳn so với baseline khoảng cách. Vì vậy **đề xuất** báo cáo cả hai.

**Đường cong hiệu chỉnh** gom các dự báo theo mức xác suất rồi so với tần suất xảy ra thật: trong các lần dự báo khoảng 0,3, có khoảng 30% xảy ra không. Ít cơn bão thì đường này dao động mạnh.

## 6. Chất lượng xếp hạng

| Chỉ số | Là gì | Ví dụ |
|---|---|---|
| **Độ trúng top-k** | Trong k tỉnh xếp cao nhất, bao nhiêu phần thật sự vượt ngưỡng | k = 3 (A, B, C): 2/3 |
| **Tương quan hạng Spearman** | Mức khớp giữa thứ tự xác suất dự báo và thứ tự lượng mưa quan sát, từ −1 đến 1 | Cần lượng mưa (mm), bảng trên không có |

Trường hợp biên (**đề xuất**):

- Lần dự báo không tỉnh nào vượt ngưỡng: loại khỏi top-k và **báo số lần bị loại**.
- Lần dự báo có ít hơn k tỉnh vượt ngưỡng: top-k không thể đạt 1, cần ghi chú khi đọc.
- Spearman không tính được khi mọi tỉnh có cùng một giá trị; loại và báo số lần.

**Chưa chốt:** giá trị k; đánh giá trên tất cả tỉnh (bảng mẫu đang đề xuất xét mọi tỉnh tại mọi `t`) hay thêm cách chỉ tính các tỉnh trong một bán kính quanh bão. Đưa nhiều tỉnh ở rất xa vào làm ROC-AUC và Spearman dễ cao hơn.

## 7. Độ chắc chắn của kết quả

Một con số đơn lẻ không đủ khi chỉ có ít cơn bão.

- **Khoảng tin cậy** tính bằng **bootstrap theo cơn bão**: lấy ngẫu nhiên có lặp các cơn bão trong tập đánh giá (giữ nguyên mọi dòng của mỗi cơn), tính lại chỉ số, lặp nhiều lần. **Đề xuất** lấy theo nhóm bão chồng thời gian như khi [chia tập](../02_du_lieu/chia_tap.md#1-đề-xuất).
- Khi so hai mô hình, tính khoảng tin cậy của **hiệu số** trên cùng các nhóm bão được lấy. Khoảng này còn chứa 0 thì chưa đủ cơ sở nói mô hình nào hơn.

## 8. Cách báo cáo (đề xuất)

| Nội dung | Cách làm |
|---|---|
| Chỉ số | PR-AUC, ROC-AUC, Brier, BSS so với các baseline (chỉ số chính: BSS so với baseline khoảng cách), top-k, Spearman |
| Tách theo | Mốc 24, 48, 72 giờ; ngưỡng mưa; mưa và gió giật riêng |
| Đi kèm | Số cơn bão, số mẫu, tỷ lệ sự kiện, khoảng tin cậy |
| Gộp top-k và Spearman | Tính từng lần dự báo, lấy trung bình trong mỗi cơn bão, rồi trung bình giữa các cơn bão |

Mã trong `src/forecasting/metrics.py` hiện chỉ có MAE, RMSE, MAPE cho hồi quy, **chưa** có chỉ số nào ở trên.

## Lịch sử phiên bản

**Phiên bản hiện tại: 1.2.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 1.2 | 2026-12-04 | Ghi chỉ số chính đã chốt |
| 1.1 | 2026-12-04 | Đồng bộ phạm vi tỉnh đánh giá và đơn vị lấy mẫu bootstrap |
| 1.0 | 2026-12-04 | Bỏ nhãn nháp sau khi góp ý |
| 0.1 | 2026-12-04 | Bản nháp đầu tiên |
