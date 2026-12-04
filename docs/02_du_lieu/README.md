# Mục lục: Dữ liệu

Thư mục này mô tả dữ liệu của dự án: nguồn, vai trò, cây thư mục, biến, dòng mẫu và cách chia tập. Khái niệm thời tiết: [thư mục 00](../00_khai_niem_thoi_tiet/README.md). Khái niệm học máy: [thư mục 01](../01_khai_niem_cong_nghe/README.md).

## Thứ tự nên đọc

| Thứ tự | Tệp | Nội dung chính | Phiên bản |
|---|---|---|---|
| 1 | [vai_tro_tep.md](vai_tro_tep.md) | Tệp dữ liệu nào phục vụ việc gì | 3.5 |
| 2 | [nguon_du_lieu.md](nguon_du_lieu.md) | Nguồn, hạn chế, phạm vi và nhật ký tải | 3.6 |
| 3 | [du_lieu_mau.md](du_lieu_mau.md) | Dòng mẫu của từng tệp | 1.1 |
| 4 | [tu_dien_bien.md](tu_dien_bien.md) | Ý nghĩa và đơn vị của biến | 3.2 |
| 5 | [chia_tap.md](chia_tap.md) | Đề xuất train, validation, test | 3.1 |
| 6 | [cay_thu_muc.md](cay_thu_muc.md) | Mỗi thư mục trong `data/` chứa gì, các đuôi tệp | 1.8 |
| 7 | [xu_ly_du_lieu.md](xu_ly_du_lieu.md) | Xử lý dữ liệu làm gì, vì sao, ví dụ trước và sau | 1.3 |

## Cần tìm gì thì mở tệp nào

| Câu hỏi | Tệp và mục |
|---|---|
| Tệp dữ liệu này dùng làm gì? | [vai_tro_tep.md](vai_tro_tep.md) |
| Nguồn nào, hạn chế gì? | [nguon_du_lieu.md](nguon_du_lieu.md), mục 2 |
| Đã tải đến đâu? | [nguon_du_lieu.md](nguon_du_lieu.md), nhật ký tải |
| Thư mục nào trong `data/` chứa gì? | [cay_thu_muc.md](cay_thu_muc.md) |
| Đuôi tệp này là gì, mở bằng gì? | [cay_thu_muc.md](cay_thu_muc.md), mục 6 |
| Dữ liệu gốc được xử lý thế nào, bảng mẫu có cột gì? | [xu_ly_du_lieu.md](xu_ly_du_lieu.md) |
| Tệp trông thế nào? | [du_lieu_mau.md](du_lieu_mau.md) |
| Cột này nghĩa là gì, đơn vị gì? | [tu_dien_bien.md](tu_dien_bien.md) |
| Làm sao biết bão gần tỉnh nào? | [tu_dien_bien.md](tu_dien_bien.md), mục 13 |
| Dữ liệu nào để học, để kiểm tra? | [chia_tap.md](chia_tap.md) |

## Quy ước chung

- Khi thêm, đổi tên tệp hoặc đổi mục, cập nhật mục lục này.
- Mỗi tệp có mục "Lịch sử phiên bản" ở cuối; sửa nội dung thì tăng phiên bản, đồng thời cập nhật cột "Phiên bản" ở bảng trên.
- Điều ghi **đề xuất** hoặc **chưa chốt** chưa được dùng như kết luận.

## Lịch sử phiên bản

**Phiên bản hiện tại: 2.9.**

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 2.9 | 2026-12-05 | Nguồn dữ liệu: GEFS vận hành cho mùa test, trạng thái CDS |
| 2.8 | 2026-12-05 | Cập nhật phiên bản bốn tệp theo bảng v3 |
| 2.7 | 2026-12-05 | Ba tệp cập nhật trạng thái tải và kiểm tra dữ liệu bổ sung |
| 2.6 | 2026-12-05 | Ba tệp thêm dữ liệu bổ sung (script đã viết, chưa tải) |
| 2.5 | 2026-12-04 | Cập nhật phiên bản các tệp theo bảng mẫu mới |
| 2.4 | 2026-12-04 | `xu_ly_du_lieu.md` thêm liên kết notebook |
| 2.3 | 2026-12-04 | Thêm `xu_ly_du_lieu.md` |
| 2.2 | 2026-12-04 | Cập nhật phiên bản các tệp sau khi chia thư mục `scripts/` |
| 2.1 | 2026-12-04 | `cay_thu_muc.md` lên 1.3 |
| 2.0 | 2026-12-04 | Các tệp theo vùng 500 km và ranh giới 34 tỉnh |
| 1.5 | 2026-12-04 | `cay_thu_muc.md` lên 1.1: thêm mục đuôi tệp |
| 1.4 | 2026-12-04 | Cập nhật phiên bản ba tệp theo trạng thái đã tải xong |
| 1.3 | 2026-12-04 | Thêm `cay_thu_muc.md` |
| 1.2 | 2026-12-04 | Bốn tệp lên 2.0 theo thời điểm dự báo vùng 200 km |
| 1.1 | 2026-12-04 | Thêm `vai_tro_tep.md` |
| 1.0 | 2026-12-04 | Bản đầu tiên: mục lục bốn tệp |
