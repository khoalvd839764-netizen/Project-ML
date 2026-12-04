# Quy trình đánh giá

Trạng thái: **dự kiến, chưa có mã, chưa có kết quả**. Định nghĩa chỉ số: [chi_so_danh_gia.md](../01_khai_niem_cong_nghe/chi_so_danh_gia.md). Bước trước: [huan_luyen.md](huan_luyen.md), [kiem_thu.md](kiem_thu.md).

Đánh giá là tính chỉ số từ các tệp dự báo và rút ra kết luận. Bước này **không học lại và không đổi mô hình**.

## 1. Hai lần dùng

| Lần | Dữ liệu | Mục đích |
|---|---|---|
| Trong lúc huấn luyện | Dự báo kiểm chứng 1998–2019 | Chọn mô hình, tham số, ngưỡng |
| Sau kiểm thử | Dự báo test 2020–2025 | Kết quả cuối để báo cáo |

Cả hai dùng **cùng một mã tính chỉ số**.

## 2. Vào và ra

| | Nội dung | Nơi lưu |
|---|---|---|
| Vào | Tệp dự báo (xác suất và giá trị quan sát) | `experiments/`, `results/predictions/` |
| Ra | Bảng so sánh mô hình | `results/tables/` |
| Ra | Biểu đồ, bản đồ | `results/figures/` |

## 3. Các bước

| Bước | Việc |
|---|---|
| 1 | Đếm số cơn bão, số mẫu, tỷ lệ sự kiện của phần đang đánh giá |
| 2 | Tính chỉ số phân loại: PR-AUC, ROC-AUC, Brier, Brier skill score so với các baseline; chỉ số chính là BSS so với baseline khoảng cách |
| 3 | Tính chỉ số xếp hạng: độ trúng top-k, Spearman |
| 4 | Tính khoảng tin cậy bằng cách lấy mẫu lại theo nhóm bão |
| 5 | Tách kết quả theo mốc giờ, ngưỡng, mưa và gió giật, trước và sau khi tâm bão đã vào đất liền |
| 6 | Xem lỗi: cơn bão và tỉnh nào mô hình sai nhiều nhất; đường cong hiệu chỉnh |
| 7 | Giải thích mô hình bằng SHAP |
| 8 | So kết quả kiểm chứng với kết quả test, ghi kết luận |

Bước 4 lấy mẫu theo **nhóm bão** (các cơn chồng thời gian đi cùng nhau), cho khớp với cách chia.

## 4. Cách kết luận (đề xuất)

| Tình huống | Được nói |
|---|---|
| Khoảng tin cậy của hiệu số so với baseline khoảng cách nằm hoàn toàn về phía tốt hơn | Mô hình tốt hơn baseline trên tập này |
| Khoảng đó còn chứa 0 | Chưa đủ cơ sở nói mô hình tốt hơn |
| Test kém hơn hẳn kiểm chứng | Báo cả hai, nêu nguyên nhân có thể, không chỉnh lại mô hình |
| Quá ít sự kiện ở một ngưỡng hay mốc | Chỉ báo số lượng, không kết luận |

Mô hình không hơn baseline vẫn là một kết quả, phải báo cáo trung thực. SHAP cho biết mô hình dựa vào biến nào, **không chứng minh nguyên nhân**.

## 5. Chưa chốt

- Giá trị k.
- Phạm vi tỉnh: đề xuất xét mọi tỉnh và báo thêm riêng nhóm cách tâm bão dưới 500 km.
- Chỉ số xếp hạng nào là chính.
- Ít sự kiện đến mức nào thì không kết luận.

## Lịch sử phiên bản

**Phiên bản hiện tại: 1.2.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 1.2 | 2026-12-04 | Ghi chỉ số chính đã chốt; thêm baseline thứ ba |
| 1.1 | 2026-12-04 | Tách kết quả trước và sau khi bão vào đất liền; ghi đề xuất phạm vi tỉnh |
| 1.0 | 2026-12-04 | Bản đầu tiên |
