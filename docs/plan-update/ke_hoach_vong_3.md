# Kế hoạch cải tiến vòng 3

Trạng thái: **đề xuất, chưa chốt, chưa viết mã**. Lập ngày 2026-12-04, giảng viên chưa xem. Chỉ dùng mùa 1998–2019.

Căn cứ: [phân tích sau huấn luyện](../analyst-after-train/02_van_de_va_phan_tich.md). Bản đang giữ: **M3**.

## 1. Mục tiêu

Sửa hai điểm yếu dễ tiếp cận nhất: lệch theo tỉnh và bỏ sót mưa mới bắt đầu.

## 2. Các thử nghiệm, theo thứ tự

| # | Bản mới | Thay đổi | So với | Điều kiện nhận |
|---|---|---|---|---|
| T1 | M5 | M3 thêm logit tần suất sự kiện của tỉnh, tính trên phần học | M3 | BSS tăng trung bình và tăng ở ít nhất 4/5 cách chia |
| T2 | M6 | Bản tốt nhất sau T1, thêm mưa 6 giờ trước `t` (trung bình và lớn nhất của tỉnh, lấy log) | Bản tốt nhất sau T1 | Như trên |
| T3 | LGB2 | LightGBM thêm các thông tin đã được nhận ở T1, T2; lưới giữ như vòng 2 | Logistic tốt nhất | Khoảng tin cậy 95% của hiệu Brier nằm hoàn toàn về phía LGB2 (đã chốt) |

T3 chỉ chạy khi T1 hoặc T2 được nhận.

```mermaid
flowchart TD
    A["M3"] --> B{"T1: M5 đạt?"}
    B -->|"có"| C["tốt nhất = M5"]
    B -->|"không"| D["tốt nhất = M3"]
    C --> E{"T2: M6 đạt?"}
    D --> E
    E --> F["T3: LGB2 so với<br/>logistic tốt nhất"]
    F --> G["Chốt mô hình,<br/>sang hiệu chỉnh"]
```

## 3. Báo thêm (chẩn đoán, không dùng để nhận hay bỏ)

- Tổng xác suất chia số sự kiện theo từng tỉnh.
- Tỷ lệ bắt được (xác suất từ 0,2) khi mưa 24 giờ trước dưới 5 mm.
- Chỉ số theo các nhóm con như hai vòng trước.

## 4. Không làm trong vòng này

| Việc | Lý do |
|---|---|
| Biến độ ẩm, gió trên cao | Tốn công, có thể phải tải thêm |
| Biến bão đổi hướng | Phân tích chưa ủng hộ |
| Nới lưới LightGBM, đổi ngưỡng, đổi baseline chính | Dễ làm điểm đẹp giả |
| Hiệu chỉnh xác suất, mốc mức nguy cơ | Làm sau khi chốt mô hình |

## 5. Giới hạn phải nêu khi báo cáo

- T1 và T2 được chọn **sau khi xem lỗi** trên chính dữ liệu kiểm chứng, nên điểm có thể lạc quan.
- Tần suất tỉnh trên các dòng học được tính từ chính các dòng đó (như B4); cờ D7 dùng để theo dõi quá khớp.
- Kỳ vọng cải thiện nhỏ. Không bản nào đạt thì giữ M3, vẫn ghi vào sổ.

## 6. Xong khi

- Có quyết định cho T1, T2, T3 và mô hình chính, ghi trong sổ thí nghiệm.
- Báo cáo vòng 3 và notebook kết quả.
- Sau đó: hiệu chỉnh xác suất, mốc mức nguy cơ, đóng băng, [test một lần](ke_hoach_sau_vong_1.md#4-lịch-đề-xuất).

## Lịch sử phiên bản

**Phiên bản hiện tại: 1.0.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 1.0 | 2026-12-04 | Bản đầu tiên: ba thử nghiệm của vòng 3 |
