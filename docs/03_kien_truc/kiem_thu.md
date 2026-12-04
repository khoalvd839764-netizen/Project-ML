# Quy trình kiểm thử trên tập test

Trạng thái: **dự kiến, chưa có mã**. Bước trước: [huan_luyen.md](huan_luyen.md). Bước sau: [danh_gia.md](danh_gia.md).

"Kiểm thử" ở đây là chạy mô hình đã đóng băng trên các cơn bão chưa từng dùng. Kiểm thử mã bằng pytest (`tests/`) là việc khác.

## 1. Vào và ra

| | Nội dung | Nơi lưu |
|---|---|---|
| Vào | Bảng mẫu, phần mùa bão 2020–2025 | `data/processed/` |
| Vào | Mô hình, baseline và cấu hình đã đóng băng | `models/`, `experiments/` |
| Ra | Tệp dự báo cho từng mô hình | `results/predictions/` |

Cột của tệp dự báo (**đề xuất**): mã bão, mã nhóm, thời điểm `t`, tỉnh, loại nhãn, mốc giờ, ngưỡng, tên mô hình, xác suất, giá trị quan sát, nhãn.

## 2. Điều kiện trước khi chạy

- [ ] Mô hình, tham số, danh sách biến, `R*`, `G*`, ngưỡng xác suất đã chốt.
- [ ] Chỉ số và cách báo cáo đã chốt.
- [ ] Cấu hình đã lưu vào `experiments/`.
- [ ] Đã qua [danh sách kiểm tra rò rỉ](../../skills/kiem-tra-ro-ri/SKILL.md).
- [ ] Đã chạy thông toàn bộ mã trên dữ liệu 1998–2019, để lỗi lộ ra trước khi chạm test.

## 3. Các bước

| Bước | Việc | Điều phải giữ |
|---|---|---|
| 1 | Nạp mô hình và các thống kê tiền xử lý đã lưu | Không tính lại bất cứ thống kê nào trên test |
| 2 | Đọc bảng mẫu phần test | Cùng cách tạo biến như phần học |
| 3 | Dự báo bằng mô hình chính, các mô hình so sánh và các baseline | Cùng một tập dòng cho mọi mô hình |
| 4 | Ghi tệp dự báo | Không sửa tay |

## 4. Quy tắc

- Tập test **chỉ chạy một lần**. Xem kết quả rồi quay lại chỉnh mô hình thì test không còn khách quan.
- Nếu phát hiện lỗi mã sau khi chạy: sửa, chạy lại, và **ghi rõ trong báo cáo** là đã chạy lại và vì sao.
- Chạy thêm một lượt khi bỏ 5 cơn bão sau 30/9/2025 (mưa IMERG còn là bản tạm). Lượt này định trước, không dùng để chọn mô hình: [chia_tap.md](../02_du_lieu/chia_tap.md), mục 5.
- Đây là kết quả trên số liệu hồi cứu, chưa phải dự báo thời gian thực.

## Lịch sử phiên bản

**Phiên bản hiện tại: 1.1.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 1.1 | 2026-12-04 | Có thêm baseline thứ ba |
| 1.0 | 2026-12-04 | Bản đầu tiên |
