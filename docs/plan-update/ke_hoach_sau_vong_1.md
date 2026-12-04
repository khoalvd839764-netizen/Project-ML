# Kế hoạch cập nhật sau vòng 1

Trạng thái: **đề xuất, chưa chốt** (trừ các mục ghi "đã chốt"). Lập ngày 2026-12-04, giảng viên chưa xem. Chưa viết mã cho bước nào dưới đây.

Quy trình gốc: [quytrinhduan.md](../06_quy_trinh/quytrinhduan.md). Tiêu chí: [tieu_chi_chay.md](../06_quy_trinh/tieu_chi_chay.md). Kết quả vòng 1: [báo cáo](../../reports/03_bao_cao_vong1_day_du_2026-12-04.md).

## 1. Vòng 1 cho biết gì

Số liệu là kiểm chứng chéo trên 1998–2019. Tập kiểm tra 2020–2025 chưa mở.

| Phát hiện | Số liệu | Việc kéo theo |
|---|---|---|
| Logistic M3 hơn baseline khoảng cách | Brier skill score 0,144 [0,097; 0,191] | M3 là mốc cho mô hình tiếp theo |
| Cả ba baseline đều yếu, gần bằng nhau | M3 hơn mỗi cái khoảng 0,14 | Thêm mốc phụ mạnh hơn (B4) |
| Địa hình có ích, khí quyển ích ít, đất chưa thấy ích | +0,040; +0,007; −0,001 | Thử lại với mô hình học được tương tác |
| Đoán quá tay ở xác suất cao | Dự báo 0,49, xảy ra 0,36 | Hiệu chỉnh xác suất |
| Bỏ sót nhiều | Mốc 0,2 chỉ bắt 35% sự kiện | Xem lại mốc mức nguy cơ |
| Có ca báo nhầm chỗ và báo thấp | Haiyan, Podul (11/2013) | Phân tích lỗi, thử biến mới |

## 2. Khác gì so với quy trình gốc

| Quy trình gốc | Cập nhật | Lý do |
|---|---|---|
| Vòng 2 mới thêm khí quyển và đất | Đã làm trong vòng 1 | Bảng mẫu đã có sẵn các biến này |
| Vòng 3: LightGBM | Là vòng tiếp theo | |
| Ba baseline | Thêm B4 làm mốc phụ | B4 được thêm **sau** khi thấy kết quả vòng 1; baseline chính **không đổi** (đã chốt) |

## 3. Các bước

```mermaid
flowchart TD
    A["A. Báo cáo vòng 1<br/>gửi giảng viên"] --> B["B. LightGBM và B4"]
    B --> C["C. Phân tích lỗi,<br/>thử biến mới"]
    C --> D["D. Hiệu chỉnh xác suất,<br/>mốc mức nguy cơ"]
    D --> G{"E. Cổng đóng băng"}
    G -->|"chưa đạt"| C
    G -->|"đạt"| T["F. Test 2020–2025<br/>một lần"]
```

### A. Báo cáo vòng 1

- Gửi giảng viên báo cáo, hoặc bản rút gọn 2–3 trang.
- Cập nhật [huan_luyen.md](../03_kien_truc/huan_luyen.md) (còn ghi "chưa có mã") và điền phần nhận xét trong sổ thí nghiệm.
- Sửa [kiem-tra-ro-ri](../../skills/kiem-tra-ro-ri/SKILL.md): khóa chia là mã nhóm bão, không phải `SID`.

**Xong khi:** đã gửi và tài liệu khớp với mã.

### B. LightGBM và B4

| Mục | Đề xuất |
|---|---|
| Biến của LightGBM | Toàn bộ biến của M4 (gồm độ ẩm đất) |
| Giá trị thiếu | Để trống |
| Dò tham số (vòng trong) | Số lá {7, 15}; số mẫu tối thiểu ở lá {200, 1000}; số cây {100, 300}; tốc độ học cố định 0,03 |
| Trọng số lớp, SMOTE | Không dùng (đã chốt) |
| Cách chia | Giữ `configs/gan_phan.csv`, kiểm chứng lồng nhau (đã chốt) |
| B4 | Logistic gồm `d`, `ln(1 + d)`, hướng của tỉnh so với tâm bão, tần suất tỉnh (tính trên phần học), mưa 24 giờ trước |
| M3 | Chạy lại cùng lượt; kết quả phải trùng vòng 1 |

**Điều kiện chọn mô hình chính (đã chốt):** LightGBM chỉ thay M3 khi khoảng tin cậy của hiệu số trên chỉ số chính nằm hoàn toàn về phía LightGBM. Không đạt thì giữ M3.

**Cách đọc B4:** M3 hoặc LightGBM hơn B4 rõ thì các biến thêm vào có giá trị thật; gần bằng thì phần lớn cái lợi đến từ vài biến đơn giản. Tiêu chí thành công vẫn so với B2 (đã chốt).

**Xong khi:** có quyết định mô hình chính, kèm SHAP nếu chọn LightGBM.

### C. Phân tích lỗi và biến mới

Xem các ca bỏ sót và báo nhầm trước, rồi mới chọn biến. Ứng viên, đều là **giả thuyết**:

| Biến | Ý tưởng | Cần |
|---|---|---|
| Mưa 6 giờ gần nhất trước `t` | Mưa đang mạnh lên hay yếu đi | Tính lại bảng |
| Bão đổi hướng trong 12 giờ trước `t` | Bão đang ngoặt | Tính lại bảng |
| Gió thổi vào sườn núi | Mưa địa hình | Thêm bước tính hướng dốc |
| Độ ẩm, gió trên cao | Mưa miền Trung cuối mùa | Kiểm tra dữ liệu đã tải, có thể phải tải thêm |

- Tối đa **4 thử nghiệm**, mỗi lần một nhóm biến.
- **Điều kiện nhận (đã chốt ở vòng 1):** Brier skill score tăng trung bình và tăng ở ít nhất 4 trên 5 cách chia phần.
- Bản mới có tên mới, không ghi đè bản đang giữ. Ghi cả lần thất bại vào sổ.
- Biến mới chỉ dùng thông tin tại hoặc trước `t`, kèm kiểm thử.

**Xong khi:** hết số thử nghiệm, hoặc hai lần liên tiếp không nhận thay đổi nào.

### D. Hiệu chỉnh xác suất và mốc mức nguy cơ

- Chỉ làm sau khi đã chọn mô hình. Ưu tiên sigmoid, học trên dự báo ngoài phần học.
- So bằng biểu đồ độ tin cậy và Brier, trên dự báo không dùng để học phép hiệu chỉnh.
- Chọn mốc cho bốn mức nguy cơ trên dự báo kiểm chứng. Tiêu chí chọn mốc **chưa chốt**.

**Xong khi:** mốc đã ghi, trước khi chạy test.

### E. Cổng đóng băng

Theo [mục G của tiêu chí chạy](../06_quy_trinh/tieu_chi_chay.md#9-g-cổng-test): mô hình, tham số, biến, `R*`, mốc và chỉ số không đổi nữa; góp ý đã xử lý; mã đã commit.

Cần viết thêm: mã tạo bảng và đếm sự kiện cho mùa 2020–2025.

### F. Test

Chạy **một lần**. Kết luận theo [ba mức đã chốt](../06_quy_trinh/tieu_chi_chay.md#8-f-kết-quả-đạt). Sau test không chỉnh mô hình; ý tưởng còn lại ghi vào hướng phát triển.

## 4. Lịch đề xuất

Đang đi trước lịch gốc. Ngày test giữ theo lịch gốc.

| Thời gian | Việc | Mốc |
|---|---|---|
| 7–13/12 | A | Gửi giảng viên lần một |
| 14–27/12 | B | Quyết định mô hình chính |
| 28/12–10/1 | C | |
| 11–17/1 | D, xử lý góp ý | Gửi giảng viên lần hai |
| 18–24/1 | E, F | **Test** |
| 25/1–14/2 | Phân tích, hoàn thành báo cáo, dự phòng | Nộp |

Trễ thì cắt C trước, giữ A, B, E, F.

## 5. Cần chốt

| Câu hỏi | Đề xuất |
|---|---|
| Có thêm B4 không | Có |
| Lưới tham số LightGBM | Như mục B |
| Số thử nghiệm biến mới | Tối đa 4 |
| Tiêu chí chọn mốc nguy cơ | Hỏi giảng viên: ưu tiên ít bỏ sót hay ít báo nhầm |

## Lịch sử phiên bản

**Phiên bản hiện tại: 1.0.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 1.0 | 2026-12-04 | Bản đầu tiên: kế hoạch sau kết quả vòng 1 |
