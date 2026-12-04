# Kết quả test mùa 2020–2025

Chạy ngày 2026-12-05, **một lần**, theo [giao thức test](01_giao_thuc_test.md). Giao thức và mã được ghi vào `experiments/so_thi_nghiem.md` kèm mã băm trước khi tạo bảng test. Lượt chạy: `experiments/test_20261205_051516` (không đưa lên git). Chi tiết và hình: [notebook 08](../../notebooks/training_report/08_ket_qua_test.ipynb), hình ở `reports/hinh/test/`.

## 1. Tóm tắt

| Điều kiện trong giao thức | Kết quả | Kết luận |
|---|---|---|
| Cận dưới khoảng 95% BSS M9 so với baseline khoảng cách > 0 | BSS **0,223 [0,160; 0,290]** | **Đạt: mô hình có ích trên mùa mới** |
| Ba mức trên mùa test (mốc 0,2) | Tỉnh xa 37,7%; đang tạnh 37,1%; cảnh báo đúng 39,7% | **Đạt**, nhưng hai nhóm yếu ít sự kiện, chỉ mang tính mô tả |
| GEFS có ích (M9 − LGB2) | **+0,078 [0,025; 0,121]** | **Đạt** |

Mùa test: 21.828 dòng, 457 sự kiện, 62 cơn, 48 nhóm bão (30 có sự kiện), mức "kết luận" theo tiêu chí E. Mọi mô hình học trên 2000–2019, không học gì từ mùa test.

## 2. So với kiểm chứng

| Mô hình | BSS kiểm chứng (2000–2019, `phan_1`) | BSS test [khoảng 95%] | Chênh | PR-AUC test |
|---|---|---|---|---|
| M6 | 0,168 | 0,157 [0,086; 0,221] | −0,010 | 0,308 |
| LGB2 (vòng 3) | 0,183 | 0,158 [0,087; 0,237] | −0,026 | 0,327 |
| **M9 (chính)** | **0,259** | **0,223 [0,160; 0,290]** | −0,036 | **0,436** |
| LGB4 (phụ) | 0,261 | 0,216 [0,150; 0,291] | −0,044 | 0,420 |

![Test và kiểm chứng](../../reports/hinh/test/test_va_kiem_chung.png)

- Điểm tụt so với kiểm chứng là dự kiến, vì đã thử nhiều hướng trên dữ liệu kiểm chứng.
- M9 tụt ít hơn LGB4 và vẫn nhỉnh hơn (LGB4 − M9 = −0,009 [−0,040; 0,028]), đúng với lý do chọn mô hình đơn giản.
- Thứ hạng giữ nguyên: mô hình có GEFS hơn rõ mô hình không có GEFS.

## 3. Ba mức và mức nguy cơ

| Chỉ số (mốc 0,2) | Cần | LGB2 | **M9** | LGB4 |
|---|---|---|---|---|
| Bắt tỉnh cách tâm > 500 km (53 sự kiện) | từ 35% | 15,1% (8) | **37,7% (20)** | 41,5% (22) |
| Bắt khi mưa 24 giờ trước < 5 mm (35 sự kiện) | từ 20% | 14,3% (5) | **37,1% (13)** | 48,6% (17) |
| Cảnh báo đúng | từ 35% | 34,5% | **39,7%** | 39,3% |
| Số cảnh báo / báo nhầm | | 568 / 372 | 610 / 368 | 563 / 342 |
| Bắt toàn bộ | | 42,9% | 53,0% | 48,4% |

![Ba mức](../../reports/hinh/test/ba_muc.png)

Hai nhóm yếu chỉ có 53 và 35 sự kiện (dưới 100, mức "chỉ mô tả"): thêm hay bớt 2–3 sự kiện là tỷ lệ đổi vài điểm phần trăm.

| Mức nguy cơ M9 | Từ xác suất | Tỷ lệ xảy ra trong mức: kiểm chứng → test |
|---|---|---|
| Thấp | dưới 0,09 | 0,4% → 0,7% |
| Trung bình | 0,09 | 16% → 19% |
| Cao | 0,22 | 27% → 30% |
| Rất cao | 0,34 | 51% → **45%** |

![Mức nguy cơ](../../reports/hinh/test/muc_nguy_co.png)

Các mức vẫn tăng đúng thứ tự. Mức Rất cao chỉ đúng 45%, dưới mục tiêu 50%.

## 4. Dự báo so với thực tế

| Theo năm | Sự kiện | BSS LGB2 | BSS M9 |
|---|---|---|---|
| 2020 | 68 | 0,207 | 0,213 |
| 2021 | 85 | 0,132 | 0,160 |
| 2022 | 36 | 0,189 | 0,325 |
| 2023 | 24 | 0,171 | 0,203 |
| 2024 | 95 | 0,099 | 0,167 |
| 2025 | 149 | 0,177 | 0,279 |

M9 dương và hơn LGB2 ở cả 6 mùa.

![Theo cơn bão](../../reports/hinh/test/theo_con_bao.png)

| Cơn | Sự kiện | M9 bắt | Ghi chú |
|---|---|---|---|
| Wutip 2025 | 22 | 20 | Tốt |
| Sonca 2022, Noru 2022 | 11, 11 | 10, 11 | Tốt, nhưng báo nhầm nhiều (22, 18) |
| **Yagi 2024** | 68 | 23 | GEFS đúng vùng mưa lớn Bắc Bộ, nhưng M9 chỉ cho 0,2–0,38 |
| **Bualoi 2025** | 44 | 19 | Đúng ở Hà Tĩnh; bỏ sót Phú Thọ, Thái Nguyên do GEFS dự báo thấp và lệch thời gian |
| **Matmo 2025** | 21 | 2 | Hụt |
| **Rai 2021** (tháng 12) | 14 | 0 | Hụt hoàn toàn |

![Yagi](../../reports/hinh/test/ban_do_yagi_2024.png)

![Diễn biến Bualoi](../../reports/hinh/test/dien_bien_bualoi_2025.png)

Bỏ 986 dòng dùng GEFS phiên bản cũ (trước 23/9/2020): BSS M9 0,217, gần như không đổi.

### Vì sao bỏ sót (phân tích sau test, chỉ để hiểu)

| GEFS dự báo cho tỉnh có mưa > 100 mm | Sự kiện | M9 bắt (mốc 0,2) |
|---|---|---|
| Dưới 25 mm | 56 | 2 (4%) |
| 25–50 mm | 110 | 39 (35%) |
| 50–100 mm | 153 | 81 (53%) |
| Từ 100 mm | 138 | 120 (87%) |

197/215 lần bỏ sót (92%) là khi GEFS dự báo dưới 100 mm. Khi GEFS đặt đúng vùng mưa lớn, M9 bắt được phần lớn. Ngoại lệ: Bualoi 2025 (Phú Thọ, Hà Nội) GEFS báo khoảng 100 mm nhưng M9 vẫn cho rất thấp; nguyên nhân chưa rõ.

Bản đồ 8 cơn (4 dự báo tốt: Sonca, Noru 2022, Wutip 2025, Sinlaku 2020; 4 dự báo kém: Rai 2021, Matmo, Bualoi 2025, Conson 2021): [báo cáo nhanh PDF](../../reports/bao_cao_nhanh_gvhd_test_2026-12-05.pdf), hình `reports/hinh/test/ban_do4_*.png`.

## 5. Điểm yếu thấy được

1. **Xác suất cao báo quá tay:** M9 cho 0,52 thì thực tế 0,37; cho 0,73 thì 0,59.
2. **Bão cực mạnh hiếm gặp** (Yagi): xếp đúng tỉnh nhưng xác suất thấp. Có thể vì dữ liệu học ít ca tương tự; đây là giả thuyết, chưa kiểm.
3. **Phụ thuộc GEFS:** GEFS sai về lượng hoặc thời gian thì mô hình sai theo (Bualoi, Conson, Rai).
4. Nhóm tỉnh xa và đang tạnh có ít sự kiện, nên kết quả đạt mức chưa chắc chắn.

## 6. Giới hạn

- Đáp án là mưa vệ tinh IMERG, có thể thấp hơn thực tế ở mưa do địa hình.
- Giả định GEFS phát hành trễ 6 giờ chưa kiểm; cửa sổ đồng hóa ERA5 chưa đối chiếu tài liệu ECMWF.
- Từ nay mùa test **đã dùng**. Mọi cải tiến sau này chỉ được đánh giá bằng kiểm chứng trên 2000–2019, hoặc trên mùa mới hơn (2026 trở đi). Không được chạy lại test để chọn mô hình.

## 7. Chạy lại

| | |
|---|---|
| Tải GEFS vận hành | `.venv/bin/python scripts/cao_du_lieu/fetch_gefs_van_hanh.py` (0,43 GB, 206 ngày phát) |
| Tạo bảng test | `.venv/bin/python scripts/test/tao_bang_test.py --mo-test` |
| Chạy test | `.venv/bin/python scripts/test/chay_test.py` (dừng nếu đã có lượt test) |
| Mã băm | Ghi trong `experiments/test_20261205_051516/thong_tin.json` |
