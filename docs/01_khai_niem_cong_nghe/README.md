# Mục lục: Khái niệm học máy và công cụ

Thư mục này giải thích các khái niệm học máy, các mô hình, chỉ số đánh giá và công cụ của dự án. Người đọc: người thực hiện, giảng viên hướng dẫn và trợ lý AI. Khái niệm thời tiết: xem [thư mục 00](../00_khai_niem_thoi_tiet/README.md).

## Thứ tự nên đọc

| Thứ tự | Tệp | Nội dung chính | Phiên bản |
|---|---|---|---|
| 1 | [hoc_may_co_ban.md](hoc_may_co_ban.md) | Khái niệm chung, chia dữ liệu, rò rỉ, SHAP | 3.1 |
| 2 | [mo_hinh_climatology.md](mo_hinh_climatology.md) | Baseline tần suất lịch sử theo tỉnh | 1.1 |
| 3 | [mo_hinh_khoang_cach.md](mo_hinh_khoang_cach.md) | Baseline khoảng cách tới tâm bão | 1.2 |
| 4 | [mo_hinh_logistic_regression.md](mo_hinh_logistic_regression.md) | Logistic regression | 1.1 |
| 5 | [mo_hinh_random_forest.md](mo_hinh_random_forest.md) | Random forest | 1.1 |
| 6 | [mo_hinh_lightgbm.md](mo_hinh_lightgbm.md) | LightGBM | 1.2 |
| 7 | [chi_so_danh_gia.md](chi_so_danh_gia.md) | Chỉ số đánh giá và cách báo cáo | 1.2 |
| 8 | [cong_cu.md](cong_cu.md) | Công cụ và hiện trạng mã | 1.4 |

## Cần tìm gì thì mở tệp nào

| Câu hỏi | Tệp và mục |
|---|---|
| Mẫu, đặc trưng, nhãn của dự án là gì? | [hoc_may_co_ban.md](hoc_may_co_ban.md), mục 1 |
| Vì sao cần baseline? | [hoc_may_co_ban.md](hoc_may_co_ban.md), mục 2 |
| Quá khớp, sự kiện hiếm, trọng số lớp | [hoc_may_co_ban.md](hoc_may_co_ban.md), mục 4 và 5 |
| Chia dữ liệu và rò rỉ | [hoc_may_co_ban.md](hoc_may_co_ban.md), mục 6 |
| SHAP | [hoc_may_co_ban.md](hoc_may_co_ban.md), mục 7 |
| Một mô hình hoạt động và cài đặt ra sao? | Tệp `mo_hinh_*.md` tương ứng |
| Precision, recall, PR-AUC, Brier | [chi_so_danh_gia.md](chi_so_danh_gia.md), mục 3 đến 5 |
| Top-k, Spearman, khoảng tin cậy | [chi_so_danh_gia.md](chi_so_danh_gia.md), mục 6 và 7 |
| Thư viện nào đã cài, mã đang ở đâu? | [cong_cu.md](cong_cu.md) |

## Quy ước chung

- Khi thêm, đổi tên tệp hoặc đổi mục, cập nhật mục lục này.
- Mỗi tệp có mục "Lịch sử phiên bản" ở cuối; sửa nội dung thì tăng phiên bản, đồng thời cập nhật cột "Phiên bản" ở bảng trên.
- Điều ghi **đề xuất** hoặc **chưa chốt** chưa được dùng như kết luận.

## Lịch sử phiên bản

**Phiên bản hiện tại: 1.6.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 1.6 | 2026-12-04 | Cập nhật phiên bản hai tệp |
| 1.5 | 2026-12-04 | Cập nhật phiên bản các tệp sau khi chia thư mục `scripts/` |
| 1.4 | 2026-12-04 | Cập nhật phiên bản các tệp theo các quyết định vòng 0 |
| 1.3 | 2026-12-04 | Cập nhật phiên bản hoc_may_co_ban.md |
| 1.2 | 2026-12-04 | Cập nhật phiên bản các tệp sau khi đồng bộ thời điểm dự báo theo vùng 200 km |
| 1.1 | 2026-12-04 | Năm tệp mô hình chuyển thành bản chính thức |
| 1.0 | 2026-12-04 | Bản đầu tiên: mục lục tám tệp |
