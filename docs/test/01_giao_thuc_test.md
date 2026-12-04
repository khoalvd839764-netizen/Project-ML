# Giao thức chạy test mùa 2020–2025

Lập ngày 2026-12-05, **trước khi tạo bảng hay xem bất kỳ dữ liệu nhãn nào của mùa test**. Mọi mục dưới đây đóng băng; không đổi sau khi thấy kết quả. Giảng viên chưa xem.

Liên quan: [báo cáo hướng 3](../../reports/07_bao_cao_huong3_2026-12-05.md), [lý do chọn GEFS](../analyst-after-train/08_ly_do_chuyen_sang_gefs_lgb4.md).

## 1. Mô hình

| Vai trò | Mô hình | Biến | Tham số |
|---|---|---|---|
| **Chính** | M9 (logistic) | Biến của M6 thêm `log(1 + gefs_tb)`, `log(1 + gefs_max)` | C chọn bằng vòng trong trên `phan_1`, như khi kiểm chứng |
| Phụ, báo song song | LGB4 (LightGBM) | Biến của LGB2 thêm `gefs_tb`, `gefs_max` | Lưới như vòng 3, chọn bằng vòng trong trên `phan_1` |
| Tham chiếu | LGB2, M6 | Như vòng 3 | Như trên |
| Baseline chính | Khoảng cách (`khoang_cach`) | `kc_tinh_gan_km`, `log_kc_tinh_gan` | |

Mọi mô hình **học lại một lần trên toàn bộ mùa 2000–2019** (64.328 dòng, các dòng có GEFS), rồi dự báo mùa test. Không học gì từ mùa test.

## 2. Dữ liệu mùa test

| Mục | Cách làm |
|---|---|
| Thời điểm dự báo | Mọi mốc 6 giờ của các cơn mùa 2020–2025, tâm cách đất liền dưới 500 km (642 mốc, 62 cơn, theo `data/interim/moc_du_bao.csv`) |
| Biến bão, địa hình, khí quyển, đất, mưa trước đó | Cùng mã với mùa học (`build_table`, mưa 6 giờ như `them_mua_6h.py`) |
| Mưa dự báo GEFS | GEFS **vận hành**, thành viên đối chứng, bản phát 00 UTC mới nhất có tại `t` (trễ 6 giờ); cộng các khung 6 giờ từ `t` đến `t + 24` giờ; trung bình và lớn nhất trên ô của tỉnh |
| Phiên bản GEFS | Từ ngày phát 2020-09-23: GEFSv12, lưới 0,25° (cùng hệ với bản dự báo lại). Trước đó: GEFSv11, lưới 1°, **10 ngày phát** |
| Nhãn | Mưa IMERG trung bình tỉnh 24 giờ từ `t` vượt 100 mm; dòng thiếu nhãn bỏ ra |

## 3. Chỉ số và cách báo

| Chỉ số | Cách tính |
|---|---|
| **Chính:** BSS của M9 so với baseline khoảng cách | Khoảng tin cậy 95% lấy lại theo nhóm bão, 2.000 lần, seed 42 |
| Hiệu BSS M9 − LGB2, LGB4 − LGB2, LGB4 − M9 | Cùng cách |
| Brier, PR-AUC, ROC-AUC | Cho mọi mô hình |
| Ba mức ở mốc 0,2 | Tỉnh cách tâm > 500 km bắt từ 35%; mưa 24 giờ trước < 5 mm bắt từ 20%; cảnh báo đúng từ 35% |
| Mốc nguy cơ của M9 | 0,09 / 0,22 / 0,34: tỷ lệ xảy ra và phần bắt được ở mỗi mức |
| Theo khoảng cách, theo mưa trước, theo năm, theo tỉnh | Mô tả |
| Phần GEFSv11 | Báo riêng chỉ số khi bỏ các dòng dùng bản phát trước 2020-09-23 |

Mức đủ sự kiện theo tiêu chí E (từ 200 sự kiện và 20 nhóm thì "kết luận", dưới 100 hoặc dưới 10 nhóm thì "chỉ mô tả").

## 4. Thế nào là thành công

| Kết luận | Điều kiện |
|---|---|
| Mô hình có ích trên mùa mới | Cận dưới khoảng 95% của BSS M9 so với baseline khoảng cách lớn hơn 0 |
| Đạt mục tiêu dự án | Thêm điều kiện: ba mức đạt trên mùa test |
| GEFS có ích trên mùa mới | Hiệu BSS M9 − LGB2 dương (báo khoảng tin cậy) |

Kết quả nào cũng được báo nguyên văn, kể cả khi kém hơn kiểm chứng.

## 5. Cấm

- Chạy test nhiều lần, hoặc đổi mô hình, biến, tham số, mốc sau khi thấy kết quả.
- Dùng kết quả test để chọn giữa M9 và LGB4.
- Xem nhãn mùa test trước khi giao thức này được ghi vào sổ thí nghiệm kèm mã băm.

Nếu phát hiện **lỗi kỹ thuật** (ví dụ giải mã sai dữ liệu) sau khi chạy: sửa lỗi, chạy lại, và ghi rõ cả hai lần cùng lý do trong báo cáo.

## 6. Mã dùng

| Bước | Tệp |
|---|---|
| Tải GEFS vận hành | `scripts/cao_du_lieu/fetch_gefs_van_hanh.py` |
| Tạo bảng mùa test | `scripts/test/tao_bang_test.py` |
| Học lại và chạy test | `scripts/test/chay_test.py` |
| Báo cáo | `docs/test/02_ket_qua_test.md`, notebook `notebooks/training_report/08_ket_qua_test.ipynb` |
