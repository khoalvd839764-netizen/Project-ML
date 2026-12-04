# Mục lục: Bài toán và mô hình

Thư mục này ghi bài toán của dự án và các lựa chọn về input, output, mô hình, đánh giá. Người đọc: người thực hiện, giảng viên hướng dẫn và trợ lý AI. Khái niệm thời tiết: [thư mục 00](../00_khai_niem_thoi_tiet/README.md). Khái niệm học máy: [thư mục 01](../01_khai_niem_cong_nghe/README.md). Dữ liệu: [thư mục 02](../02_du_lieu/README.md). Quy trình: [thư mục 03](../03_kien_truc/README.md).

## Thứ tự nên đọc

| Thứ tự | Tệp | Nội dung chính | Phiên bản |
|---|---|---|---|
| 1 | [input_output.md](input_output.md) | Bài toán, thời điểm dự báo, input, nhãn, output, hạn chế | 2.4 |
| 2 | [vi_du_bang.md](vi_du_bang.md) | Ba bảng ví dụ bằng dữ liệu giả | 2.0 |
| 3 | [mo_hinh_va_danh_gia.md](mo_hinh_va_danh_gia.md) | Lựa chọn mô hình và cách đánh giá | 2.1 |

## Cần tìm gì thì mở tệp nào

| Câu hỏi | Tệp và mục |
|---|---|
| Dự báo cái gì? | [input_output.md](input_output.md), mục 1 và 2 |
| Dự báo vào lúc nào, cơn bão nào được xét? | [input_output.md](input_output.md), mục 3 |
| Có bao nhiêu cơn bão và thời điểm dự báo? | [input_output.md](input_output.md), mục 3 |
| Mô hình nhận những biến nào? | [input_output.md](input_output.md), mục 4 |
| Nhãn và đầu ra là gì? | [input_output.md](input_output.md), mục 5 |
| Dự án không làm được gì? | [input_output.md](input_output.md), mục 6 |
| Một dòng dữ liệu trông thế nào? | [vi_du_bang.md](vi_du_bang.md), bảng 1 |
| Mô hình nào là chính? | [mo_hinh_va_danh_gia.md](mo_hinh_va_danh_gia.md), mục 2 và 3 |
| Nhãn mức nguy cơ hiển thị ra sao, mốc chọn thế nào? | [input_output.md](input_output.md), mục 5; [mo_hinh_va_danh_gia.md](mo_hinh_va_danh_gia.md), mục 6 |
| Thế nào là thành công? | [mo_hinh_va_danh_gia.md](mo_hinh_va_danh_gia.md), mục 5 |
| Còn gì chưa chốt? | [input_output.md](input_output.md), mục 7; [mo_hinh_va_danh_gia.md](mo_hinh_va_danh_gia.md), mục 7 |

## Đã chốt

| Ngày | Quyết định |
|---|---|
| 2026-12-04 | Dự báo tại mỗi mốc 6 giờ khi tâm bão cách đất liền Việt Nam dưới 500 km, thay cho mốc `t0` đổ bộ (bán kính 500 km thay cho 200 km chọn trước đó cùng ngày) |
| 2026-12-04 | 34 tỉnh (GAUL 2025); mưa trung bình tỉnh là nhãn chính, phân vị 90 là nhãn phụ; ngưỡng tạm 100 mm/24 giờ; giữ mọi cường độ |
| 2026-12-04 | Chỉ số chính Brier skill score so với baseline khoảng cách; thêm baseline mưa 24 giờ trước; kiểm chứng lồng nhau; phạm vi tối thiểu nếu trễ; gửi giảng viên hai lần trước test |
| 2026-12-04 | Hai nhãn mức nguy cơ riêng cho mưa rất to và gió giật mạnh, bốn mức, kèm xác suất, không có nhãn tổng (mốc còn tạm) |

[Đề xuất gửi giảng viên](../../reports/00_tong_quan.md) đã đồng bộ với các quyết định này. Mức nguy cơ: theo thư mục này.

## Quy ước chung

- Khi thêm, đổi tên tệp hoặc đổi mục, cập nhật mục lục này.
- Mỗi tệp có mục "Lịch sử phiên bản" ở cuối; sửa nội dung thì tăng phiên bản, đồng thời cập nhật cột "Phiên bản" ở bảng trên.
- Điều ghi **đề xuất** hoặc **chưa chốt** chưa được dùng như kết luận.

## Lịch sử phiên bản

**Phiên bản hiện tại: 2.4.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 2.4 | 2026-12-04 | Cập nhật phiên bản hai tệp theo bảng mẫu mới |
| 2.3 | 2026-12-04 | Cập nhật phiên bản tệp sau khi sửa liên kết |
| 2.2 | 2026-12-04 | Cập nhật phiên bản các tệp sau khi chia thư mục `scripts/` |
| 2.1 | 2026-12-04 | `input_output.md` lên 2.1 |
| 2.0 | 2026-12-04 | Ghi các quyết định vòng 0; cập nhật cột phiên bản |
| 1.1 | 2026-12-04 | Thêm quyết định hai nhãn mức nguy cơ; cập nhật cột phiên bản |
| 1.0 | 2026-12-04 | Bản đầu tiên: mục lục ba tệp |
