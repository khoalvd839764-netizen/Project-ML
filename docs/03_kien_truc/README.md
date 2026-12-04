# Mục lục: Kiến trúc dự án

Thư mục này mô tả dự án gồm những phần nào, dữ liệu đi qua ra sao và quy trình huấn luyện, kiểm thử, đánh giá. Người đọc: người thực hiện, giảng viên hướng dẫn và trợ lý AI. Dữ liệu: [thư mục 02](../02_du_lieu/README.md). Khái niệm học máy và công cụ: [thư mục 01](../01_khai_niem_cong_nghe/README.md).

## Thứ tự nên đọc

| Thứ tự | Tệp | Nội dung chính | Phiên bản |
|---|---|---|---|
| 1 | [tong_quan.md](tong_quan.md) | Các thành phần, bản đồ mã, ràng buộc thiết kế, bước kế tiếp | 2.3 |
| 2 | [luong_du_lieu.md](luong_du_lieu.md) | Các bước xử lý, đầu vào, đầu ra, lệnh chạy được | 2.4 |
| 3 | [huan_luyen.md](huan_luyen.md) | Quy trình huấn luyện (dự kiến) | 1.2 |
| 4 | [kiem_thu.md](kiem_thu.md) | Chạy trên tập test (dự kiến) | 1.1 |
| 5 | [danh_gia.md](danh_gia.md) | Tính chỉ số và kết luận (dự kiến) | 1.2 |

## Cần tìm gì thì mở tệp nào

| Câu hỏi | Tệp và mục |
|---|---|
| Phần nào đã chạy được? | [tong_quan.md](tong_quan.md), mục 3 |
| Tệp mã này làm gì? | [tong_quan.md](tong_quan.md), mục 3 |
| Làm gì tiếp theo? | [tong_quan.md](tong_quan.md), mục 5 |
| Điều gì chưa chốt làm thay đổi thiết kế? | [tong_quan.md](tong_quan.md), mục 6 |
| Bước này đọc gì, ghi gì? | [luong_du_lieu.md](luong_du_lieu.md), mục 2 |
| Giờ nào được làm đầu vào, giờ nào làm nhãn? | [luong_du_lieu.md](luong_du_lieu.md), mục 3 |
| Chạy lệnh nào? | [luong_du_lieu.md](luong_du_lieu.md), mục 4 |
| Huấn luyện theo các bước nào? | [huan_luyen.md](huan_luyen.md), mục 3 |
| Khi nào được chạy tập test? | [kiem_thu.md](kiem_thu.md), mục 2 và 4 |
| Khi nào được nói mô hình tốt hơn? | [danh_gia.md](danh_gia.md), mục 4 |

## Quy ước chung

- Trạng thái dùng thống nhất bốn mức: **đã chạy**, **đang dở**, **khung cũ**, **dự kiến**. Định nghĩa ở [tong_quan.md](tong_quan.md), mục 3.
- Phần **dự kiến** chỉ ghi quy trình, đầu vào và đầu ra, chưa thiết kế lớp, hàm hay module.
- Khi thêm, đổi tên tệp hoặc đổi mục, cập nhật mục lục này.
- Mỗi tệp có mục "Lịch sử phiên bản" ở cuối; sửa nội dung thì tăng phiên bản, đồng thời cập nhật cột "Phiên bản" ở bảng trên.
- Điều ghi **đề xuất** hoặc **chưa chốt** chưa được dùng như kết luận.

## Lịch sử phiên bản

**Phiên bản hiện tại: 1.8.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 1.8 | 2026-12-04 | Cập nhật phiên bản hai tệp theo bảng mẫu mới |
| 1.7 | 2026-12-04 | Cập nhật phiên bản tệp sau khi sửa liên kết |
| 1.6 | 2026-12-04 | Cập nhật phiên bản các tệp sau khi chia thư mục `scripts/` |
| 1.5 | 2026-12-04 | Cập nhật phiên bản hai tệp sau khi có mã xử lý |
| 1.4 | 2026-12-04 | Cập nhật phiên bản các tệp theo các quyết định vòng 0 |
| 1.3 | 2026-12-04 | Cập nhật phiên bản hai tệp theo trạng thái đã tải xong |
| 1.2 | 2026-12-04 | Đồng bộ thời điểm dự báo theo vùng 200 km |
| 1.1 | 2026-12-04 | Thêm `huan_luyen.md`, `kiem_thu.md`, `danh_gia.md` |
| 1.0 | 2026-12-04 | Bản đầu tiên: mục lục hai tệp |
