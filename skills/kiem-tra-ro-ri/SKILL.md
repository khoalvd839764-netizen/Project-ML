---
name: kiem-tra-ro-ri
description: Danh sách kiểm tra rò rỉ dữ liệu và cách đánh giá trước khi kết luận về mô hình.
---

# Kiểm tra rò rỉ và đánh giá

- [ ] Không có `SID` nào xuất hiện ở hơn một phần train, validation, test.
- [ ] Mọi đặc trưng đều có tại thời điểm dự báo `t`; không cột nào lấy từ sau `t`.
- [ ] Climatology và mọi thống kê (chuẩn hóa, ngưỡng bách phân vị, điền thiếu) chỉ tính trên phần train.
- [ ] Ngưỡng xác suất chọn trên validation, không trên test.
- [ ] Tập test chỉ chạm một lần.
- [ ] Đã so với cả ba baseline.
- [ ] Khoảng tin cậy tính bằng lấy mẫu lại theo cơn bão.
- [ ] Cấu hình và seed đã lưu vào `experiments/`.

Giải thích khái niệm: [hoc_may_co_ban.md](../../docs/01_khai_niem_cong_nghe/hoc_may_co_ban.md), [chi_so_danh_gia.md](../../docs/01_khai_niem_cong_nghe/chi_so_danh_gia.md).
