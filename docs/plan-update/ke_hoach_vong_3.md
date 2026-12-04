# Kế hoạch cải tiến vòng 3

Trạng thái: **đề xuất, chưa chốt, chưa viết mã**. Lập ngày 2026-12-04, giảng viên chưa xem. Chỉ dùng mùa 1998–2019.

Căn cứ: [phân tích sau huấn luyện](../analyst-after-train/02_van_de_va_phan_tich.md). Bản đang giữ: **M3**.

## 1. Mục tiêu

Làm cả năm gợi ý trong một vòng: lệch theo tỉnh, bỏ sót mưa mới bắt đầu, thiếu thông tin trên cao, xác suất đoán quá tay và mốc mức nguy cơ.

## 2. Các thử nghiệm, theo thứ tự

| # | Bản mới | Thay đổi | So với | Điều kiện nhận |
|---|---|---|---|---|
| T1 | M5 | M3 thêm logit tần suất sự kiện của tỉnh, tính trên phần học | M3 | BSS tăng trung bình và tăng ở ít nhất 4/5 cách chia |
| T2 | M6 | Bản tốt nhất sau T1, thêm mưa 6 giờ trước `t` (trung bình và lớn nhất của tỉnh, lấy log) | Bản tốt nhất sau T1 | Như trên |
| T4 | M7 | Bản tốt nhất sau T2, thêm độ ẩm và gió ở 850, 700 hPa tại `t` | Bản tốt nhất sau T2 | Như T1 |
| T3 | LGB2 | LightGBM thêm các thông tin đã được nhận ở T1, T2, T4; lưới giữ như vòng 2 | Logistic tốt nhất | Khoảng tin cậy 95% của hiệu Brier nằm hoàn toàn về phía LGB2 (đã chốt) |
| T5 | Hiệu chỉnh | Sigmoid cho mô hình được chọn, học trong phần học | Xác suất gốc | Brier giảm trung bình và ở ít nhất 4/5 cách chia |
| T6 | Mốc nguy cơ | Trung bình: mốc lớn nhất còn bắt ≥ 70% sự kiện; Cao: ≥ 50%; Rất cao: mốc nhỏ nhất có cảnh báo đúng ≥ 50% và ≥ 100 dòng | | Ba mốc tăng dần |

Thứ tự chạy: T1, T2, T4, T3, T5, T6. T3 chỉ chạy khi T1, T2 hoặc T4 được nhận. T4 cần nguồn dữ liệu mới: phải kiểm tra nguồn và được người thực hiện đồng ý trước khi tải; không lấy được thì bỏ qua và ghi lại.

```mermaid
flowchart LR
    A["M3"] --> T1["T1: M5"] --> T2["T2: M6"] --> T4["T4: M7"] --> T3["T3: LGB2"] --> C["Chọn mô hình"] --> T5["T5: hiệu chỉnh"] --> T6["T6: mốc nguy cơ"] --> D["Đóng băng"]
```

## 3. Báo thêm (chẩn đoán, không dùng để nhận hay bỏ)

- Tổng xác suất chia số sự kiện theo từng tỉnh.
- Tỷ lệ bắt được (xác suất từ 0,2) khi mưa 24 giờ trước dưới 5 mm.
- Chỉ số theo các nhóm con như hai vòng trước.

## 4. Không làm trong vòng này

| Việc | Lý do |
|---|---|
| Biến bão đổi hướng | Phân tích chưa ủng hộ |
| Nới lưới LightGBM, đổi ngưỡng, đổi baseline chính | Dễ làm điểm đẹp giả |
| Mở tập test | Chỉ sau khi đóng băng |

## 5. Giới hạn phải nêu khi báo cáo

- Các biến mới được chọn **sau khi xem lỗi** trên chính dữ liệu kiểm chứng, nên điểm có thể lạc quan.
- Quy tắc chọn mốc nguy cơ là đề xuất, giảng viên chưa xem; mốc chọn trên dữ liệu kiểm chứng.
- Tần suất tỉnh trên các dòng học được tính từ chính các dòng đó (như B4); cờ D7 dùng để theo dõi quá khớp.
- Kỳ vọng cải thiện nhỏ. Không bản nào đạt thì giữ M3, vẫn ghi vào sổ.

## 6. Xong khi

- Có quyết định cho T1–T6 và mô hình chính, ghi trong sổ thí nghiệm.
- Báo cáo vòng 3 và notebook kết quả.
- Sau đó: đóng băng, [test một lần](ke_hoach_sau_vong_1.md#4-lịch-đề-xuất).

## Lịch sử phiên bản

**Phiên bản hiện tại: 1.1.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 1.1 | 2026-12-04 | Gộp thêm biến trên cao, hiệu chỉnh xác suất và mốc nguy cơ vào cùng vòng |
| 1.0 | 2026-12-04 | Bản đầu tiên: ba thử nghiệm của vòng 3 |
