# Gợi ý khắc phục và triển khai

Trạng thái: **đề xuất, chưa chốt, chưa viết mã**. Lịch chung: [kế hoạch sau vòng 1](../plan-update/ke_hoach_sau_vong_1.md).

## 1. Vấn đề và cách khắc phục

Mã vấn đề theo [tệp phân tích](02_van_de_va_phan_tich.md#1-danh-sách-vấn-đề).

| Thứ tự | Cách khắc phục | Nhắm vào | Công | Kỳ vọng |
|---|---|---|---|---|
| 1 | M5 = M3 thêm logit tần suất tỉnh | V4 | Ít | Khả năng có ích nhất |
| 2 | Mưa 6 giờ gần nhất trước `t` | V2 | Vừa, tính lại bảng | Không chắc: 6 giờ cũng chưa mưa thì không giúp |
| 3 | Độ ẩm và gió trên cao | V2, V3 | Nhiều, có thể tải thêm | Chưa biết |
| 4 | Hiệu chỉnh xác suất (sigmoid) | V5 | Ít | Sửa độ tin cậy, không tăng nhiều khả năng xếp hạng |
| 5 | Chốt lại mốc mức nguy cơ | V1 | Ít | Cân lại giữa bỏ sót và báo nhầm |

V6 và V7 gắn với số đợt bão ít, không khắc phục bằng thêm biến.

## 2. Triển khai từng bước

### Bước 1: M5

1. Dùng lại phần biến đổi tần suất tỉnh của B4, học chỉ trên phần học.
2. M5 gồm biến của M3 và logit tần suất tỉnh; lưới `C` như M3.
3. Chạy cùng 5 cách chia, so cặp với M3.
4. Kiểm thử: đổi nhãn phần đang chấm thì dự báo phần đó không đổi.
5. Xem lại bảng lệch theo tỉnh.

Nếu M5 được nhận, thử LightGBM kèm cùng thông tin **một lần**, quyết định theo luật cũ.

### Bước 2 và 3: biến mới

1. Thêm cột vào bảng, giữ nguyên các cột cũ; ghi mã băm bảng mới.
2. Kiểm thử không dùng dữ liệu sau `t`.
3. Mỗi lần một nhóm biến.

### Bước 4 và 5: hiệu chỉnh và mốc

Làm sau khi đã chọn mô hình, trên dự báo ngoài phần học, rồi ghi mốc trước khi chạy test.

## 3. Điều kiện giữ kết quả đáng tin

- Điều kiện nhận ghi **trước**: BSS tăng trung bình và tăng ở ít nhất 4/5 cách chia.
- Tối đa 3 thử nghiệm biến (bước 1–3), ghi cả lần thất bại.
- Các biến này được chọn **sau khi xem lỗi** trên dữ liệu kiểm chứng, nên điểm có thể lạc quan; phải ghi trong báo cáo.
- Không nới lưới LightGBM đến khi nó thắng; không đổi ngưỡng 100 mm hay baseline chính.
- Không mở tập test để xem thử.

## 4. Nếu thiếu thời gian

Làm bước 1, 4, 5 rồi đóng băng và chạy test (dự kiến 18–24/1/2027).
