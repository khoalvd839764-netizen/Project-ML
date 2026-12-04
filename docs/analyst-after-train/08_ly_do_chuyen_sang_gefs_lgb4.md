# Lý do bỏ hướng 2 và hướng 4, chuyển sang GEFS (LGB4)

Lập ngày 2026-12-05. Trạng thái: **đã chạy test** ([kết quả](../test/02_ket_qua_test.md): M9 BSS 0,223 [0,160; 0,290], đạt ba mức). LGB4 được nhận so với LGB2; theo luật chọn của vòng 3, mô hình chọn là M9 (logistic, mục 8.8). M9 đạt cả ba mức trên `phan_1` và ở 4/5 cách chia. Giảng viên chưa xem. Chỉ dùng mùa 1998–2019; mùa test 2020–2025 chưa mở.

Liên quan: [biến hướng 2](06_bien_huong_2.md), [kế hoạch hướng 2](07_ke_hoach_huan_luyen_huong_2.md), [báo cáo hướng 2](../../reports/06_bao_cao_huong2_2026-12-05.md), [kế hoạch cải thiện](04_ke_hoach_cai_thien_tiep.md).

## 1. Tóm tắt

| Câu hỏi | Trả lời |
|---|---|
| Vì sao không giữ LGB3 (hướng 2)? | Mức tăng của LGB3 gần như mất khi bỏ thông tin sau giờ dự báo `t` trong ERA5 |
| Vì sao bỏ CDS (hướng 4)? | Cũng là ERA5 tại `t`; đo nhanh cho thấy gần như trùng thông tin với LGB3 |
| LGB2 có bị ảnh hưởng không? | Ít: lùi biến khí quyển 12 giờ chỉ giảm BSS 0,0065 (ngưỡng đặt trước 0,02) |
| Vì sao chọn GEFS? | Là **dự báo phát trước `t`**, mang thông tin về 24 giờ tới; xem nhanh tăng BSS +0,072 |
| LGB4 là gì? | LGB2 thêm hai biến mưa dự báo GEFS theo tỉnh |

## 2. Vấn đề phát hiện: ERA5 tại `t` "biết trước" vài giờ

ERA5 là số liệu tái phân tích, dựng lại sau bằng mọi quan trắc trong một cửa sổ đồng hóa. Theo hiểu biết hiện có, cửa sổ dài 12 giờ (09–21 và 21–09 UTC), nên trường lúc 00 và 12 UTC có thể chứa quan trắc đến khoảng 9 giờ sau, lúc 06 và 18 UTC khoảng 3 giờ sau. **Chưa đối chiếu được tài liệu ECMWF**: trang tài liệu từ chối kết nối, bài báo Hersbach và cộng sự (2020) bị chặn. Cần kiểm lại trước khi viết vào báo cáo.

Khi dự báo thật, các quan trắc sau `t` chưa có. Nếu mô hình nhờ chúng, điểm kiểm chứng sẽ đẹp hơn thực tế.

## 3. Ba lần kiểm tra

Mỗi lần đều ghi luật vào `experiments/so_thi_nghiem.md` **trước** khi tính. Huấn luyện bằng đúng quy trình lồng theo nhóm bão, 5 cách gán phần.

### 3.1 Mức tăng của LGB3 theo giờ dự báo

Lượt: `experiments/kiem_gio_huong2_20261205_034852`. Script: `scripts/huan_luyen/kiem_theo_gio_huong2.py`.

| Cách chia | LGB3 − LGB2 chung | Ở 00+12 UTC | Ở 06+18 UTC |
|---|---|---|---|
| `phan_1` | +0,009 | +0,018 | −0,000 |
| `phan_2` | +0,015 | +0,023 | +0,007 |
| `phan_3` | +0,021 | +0,028 | +0,015 |
| `phan_4` | +0,014 | +0,022 | +0,006 |
| `phan_5` | +0,024 | +0,027 | +0,020 |
| Trung bình | +0,016 | +0,024 | +0,009 |

Luật: xác nhận nghi ngờ khi chênh (00+12 trừ 06+18) dương ở ít nhất 4/5 cách chia và mức ở 06+18 dưới một nửa mức ở 00+12. **Kết quả: xác nhận** (5/5; 0,009 so với ngưỡng 0,012, sát nút). Dự báo `phan_1` trùng tuyệt đối với lượt chính thức.

### 3.2 Đối chứng công bằng: đủ 9 biến hướng 2 lùi 12 giờ (LGB3l)

Lượt: `experiments/doi_chung_lui12_20261205_035626`. Script: `scripts/huan_luyen/doi_chung_lui12_huong2.py`. Mỗi biến lấy tại `t − 12` giờ; ba biến thay đổi là `t − 12` trừ `t − 24`. Trường tại `t − 12` không chứa quan trắc sau `t`.

| Cách chia | LGB3 − LGB2 | LGB3l − LGB2 |
|---|---|---|
| `phan_1` | +0,009 | −0,003 |
| `phan_2` | +0,015 | +0,004 |
| `phan_3` | +0,021 | −0,003 |
| `phan_4` | +0,014 | +0,001 |
| `phan_5` | +0,024 | +0,005 |
| Trung bình | +0,016 | **+0,001** |

LGB3l **không được nhận** (3/5). Ở LGB3l, 00+12 và 06+18 UTC gần như bằng nhau. 137 thời điểm thiếu ngày `t − 24` (ba biến thay đổi để trống); bỏ các thời điểm này kết luận không đổi.

**Kết luận:** phần lớn mức tăng của LGB3 có lẽ đến từ quan trắc sau `t`. Mức dùng được thật nằm giữa khoảng +0,001 và vài phần nghìn.

### 3.3 Mô hình nền LGB2: lùi biến khí quyển M3 12 giờ

Lượt: `experiments/doi_chung_lui12_m3_20261205_040417`. Script: `scripts/huan_luyen/doi_chung_lui12_m3.py`.

| Mô hình | BSS trung bình 5 cách chia | Giảm |
|---|---|---|
| LGB2 | 0,184 | |
| LGB2, M3 lùi 12 giờ | 0,177 | −0,0065 (5/5) |
| LGB2, M3 và độ ẩm đất lùi 12 giờ | 0,174 | −0,010 |
| M6 | 0,167 | |
| M6, M3 lùi 12 giờ | 0,161 | −0,006 |

Luật: LGB2 bị ảnh hưởng đáng kể khi giảm quá 0,02. **Kết quả: không.** Mức giảm lớn hơn ở 06+18 UTC (−0,009) so với 00+12 UTC (−0,004), ngược với kiểu "nhìn trộm". Vì vậy phần giảm có lẽ chủ yếu do thông tin cũ 12 giờ, và 0,0065 là **mức tối đa** do quan trắc sau `t`.

**Kết luận:** giữ LGB2 làm nền. Biến M3 là thông tin tại tỉnh, lùi 12 giờ vẫn giữ phần lớn giá trị; biến hướng 2 thì phụ thuộc gần như hoàn toàn vào đúng lúc `t`.

## 4. Vì sao bỏ CDS (hướng 4)

Đo nhanh trên mùa học, chỉ đọc. Biến tại 850 và 700 hPa: độ ẩm quanh tỉnh, độ dồn ẩm, dòng ẩm vào, lượng ẩm được gió chở (`q·|V|`).

| | Kết quả |
|---|---|
| Khả năng tách đơn biến | Tốt: lượng ẩm được chở ở 850 hPa đạt 0,82 / 0,79 / 0,86 (tất cả / tỉnh xa / đang tạnh) |
| Ghép thêm vào LGB2 | +0,005 BSS, cỡ ngang hướng 2 |
| Ghép thêm vào LGB3 | Khoảng 0 hoặc âm: trùng thông tin |
| Bản lùi 12 giờ | Âm |

CDS cũng là ERA5 tại `t`, nên mang cùng vấn đề ở mục 2. **Không xử lý tiếp**; giữ dữ liệu đã tải.

## 5. Vì sao chọn GEFS

GEFS (NOAA GEFSv12, bản dự báo lại, thành viên đối chứng) là **dự báo số phát lúc 00 UTC, trước `t`**. Tại mỗi `t`, lấy bản phát 00 UTC mới nhất đã có, giả định trễ 6 giờ, rồi cộng mưa dự báo từ `t` đến `t + 24` giờ. Bản phát dựa trên điều kiện ban đầu lúc 00 UTC nên không chứa quan trắc sau `t`.

Đây đúng là thông tin hai điểm yếu đang thiếu: tỉnh ở xa và tỉnh đang tạnh mà sắp mưa đều cần biết **mưa sẽ rơi ở đâu trong 24 giờ tới**.

Xem nhanh (lượt `experiments/kiem_nhanh_gefs_20261205_041414`, script `scripts/huan_luyen/kiem_nhanh_gefs.py`; chỉ mùa 2000–2019, 64.328 dòng, 941 sự kiện):

| Biến | Tất cả | Tỉnh xa > 500 km | Đang tạnh < 5 mm |
|---|---|---|---|
| **Mưa GEFS trung bình tỉnh** | **0,934** | **0,944** | **0,948** |
| `h2_hoi_tu_300` (tốt nhất hướng 2) | 0,843 | 0,847 | 0,775 |
| Mưa 6 giờ gần nhất | 0,861 | 0,830 | 0,823 |
| LGB2 (cả mô hình) | 0,953 | 0,959 | 0,952 |

Ghép logistic với dự báo LGB2 (ngoài phần học): BSS tăng **+0,072**, dương ở 5/5 cách chia. Trên `phan_1`, mốc 0,2:

| | LGB2 | LGB2 + GEFS | Mức đặt ra |
|---|---|---|---|
| Bắt tỉnh xa | 24,7% | 31,5% | 35% |
| Bắt khi đang tạnh | 12,5% | 31,9% | 20% |
| Cảnh báo đúng | 35,3% | 40,4% | 35% |

Kiểm "nhìn trộm": mức tăng theo giờ là 00 UTC +0,051, 06 UTC +0,095, 12 UTC +0,059, 18 UTC +0,066. Không dồn vào 00/12. Lúc 00 UTC thấp nhất vì phải dùng bản phát từ hôm trước, đúng kỳ vọng với một dự báo thật.

Luật đi tiếp (ghi trước): AUC ≥ 0,85 ở ít nhất một nhóm yếu **và** ghép làm BSS tăng ở ≥ 4/5 cách chia. **Đạt cả hai.**

## 6. LGB4 nâng cấp gì so với LGB2

| | LGB2 (vòng 3) | LGB4 (hướng 3) |
|---|---|---|
| Biến | M1–M4, tần suất tỉnh, mưa 6 giờ gần nhất | Như LGB2, **thêm** `gefs_tb` (mưa GEFS 24 giờ trung bình tỉnh) và `gefs_max` (lớn nhất trên các ô của tỉnh) |
| Loại thông tin | Hiện trạng và quá khứ tại `t` | Thêm **dự báo 24 giờ tới** |
| Mùa học | 1998–2019 | 2000–2019 (GEFS bắt đầu từ 2000) |
| Lưới tham số, cách gán phần | Như vòng 3 | Giữ nguyên |
| So sánh công bằng | | LGB2 và M6 học lại trên đúng các dòng 2000–2019 |
| Bản logistic song song | M6 | M9 = M6 thêm `log(1 + mưa GEFS)` |

Script: `scripts/huan_luyen/train_huong3.py`; bộ giải GRIB2: `src/forecasting/bao/gefs.py`, trùng tuyệt đối với bản đã kiểm.

**Luật nhận (ghi trước):** hiệu BSS (LGB4 − LGB2, so với baseline khoảng cách) trung bình dương và dương ở ít nhất 4/5 cách chia. Ba mức như hướng 2, mốc chung 0,2 trên `phan_1`.

**Kết quả chính thức:** mục 8.

## 7. Rủi ro và giới hạn

| Rủi ro | Ảnh hưởng | Cách xử lý |
|---|---|---|
| Mùa test cần GEFS vận hành 2020–2025 | Phải tải thêm (cần người thực hiện cho phép) | Kho công khai `noaa-gefs-pds` có dữ liệu từ 2020 |
| Trước khoảng 23/9/2020 GEFS vận hành là phiên bản cũ v11, thô hơn | Các cơn đầu mùa 2020 có thể kém | Báo riêng phần này khi chạy test |
| Bản dự báo lại dùng mô hình năm 2020 cho cả 2000–2019 | Tốt hơn dự báo vận hành thời đó; không ảnh hưởng mùa test vì test dùng cùng mô hình | Ghi rõ trong báo cáo |
| Giả định phát hành trễ 6 giờ chưa kiểm | Nếu thực tế trễ hơn, ở 06 UTC phải dùng bản hôm trước | Kiểm tài liệu NOAA |
| Mất mùa 1998–1999 | Ít dữ liệu học hơn (64.328 so với 70.754 dòng) | So sánh trên cùng dòng |
| Mô hình toàn cầu yếu ở mưa cực lớn do địa hình | Có thể vẫn hụt ở tỉnh xa | Báo theo khoảng cách và theo tỉnh |
| Đã thử nhiều hướng trên cùng dữ liệu kiểm chứng | Điểm kiểm chứng lạc quan | Sau LGB4 dừng thêm biến, chạy test một lần |

## 8. Kết quả chính thức LGB4

Lượt: `experiments/huong3_20261205_042458` (6,4 phút). Mã chưa commit, đã ghi trong sổ. Mùa 2000–2019: 64.328 dòng, 941 sự kiện. Mọi mô hình học lại trên cùng các dòng này.

### 8.1 Nhận hay không

| So sánh | Hiệu BSS TB | `phan_1` | `phan_2` | `phan_3` | `phan_4` | `phan_5` | Kết luận |
|---|---|---|---|---|---|---|---|
| LGB4 − LGB2 | **+0,075** | +0,077 | +0,087 | +0,074 | +0,063 | +0,076 | **Nhận** (5/5) |
| M9 − M6 | +0,087 | +0,092 | +0,094 | +0,075 | +0,083 | +0,092 | Logistic cũng hưởng lợi (5/5) |
| LGB4 − M9 | +0,002 | +0,002 | +0,010 | +0,008 | −0,005 | −0,003 | Gần bằng nhau (3/5) |

Mức tăng gấp khoảng 5 lần hướng 2 (+0,016), và lần này không dựa vào quan trắc sau `t`.

### 8.2 Chỉ số trên `phan_1`

| Mô hình | Brier | PR-AUC | ROC-AUC | BSS so với khoảng cách [khoảng 95%] |
|---|---|---|---|---|
| M6 | 0,01173 | 0,306 | 0,945 | 0,168 [0,111; 0,220] |
| LGB2 | 0,01151 | 0,334 | 0,952 | 0,183 [0,136; 0,231] |
| M9 | 0,01044 | 0,437 | 0,970 | 0,259 [0,203; 0,311] |
| **LGB4** | **0,01042** | **0,426** | **0,969** | **0,261 [0,206; 0,309]** |

LGB4 so với LGB2: BSS +0,095 [0,054; 0,131]. Khoảng tin cậy **không chứa 0**, khác với LGB3.

### 8.3 Ba mức, mốc 0,2

| Chỉ số | Cần | LGB2 `phan_1` | **LGB4 `phan_1`** | LGB4 TB 5 cách chia (thấp nhất–cao nhất) | M9 TB 5 cách chia |
|---|---|---|---|---|---|
| Bắt tỉnh xa > 500 km (146 sự kiện) | từ 35% | 16,4% (24) | **36,3% (53)** | 34,2% (25,3–39,0) | 41,6% |
| Bắt khi đang tạnh (160 sự kiện) | từ 20% | 10,0% (16) | **39,4% (63)** | 35,4% (30,6–39,4) | 27,6% |
| Cảnh báo đúng | từ 35% | 34,9% | **40,1%** | 40,2% (39,8–40,9) | 39,2% |
| Bắt toàn bộ | | 40,1% | 52,5% | 52,5% | 52,3% |
| Số cảnh báo / báo nhầm | | 1.085 / 706 | 1.267 / 759 | | |

**LGB4 đạt cả ba mức trên `phan_1`**, là cách đo chính đã chốt. Mức tỉnh xa đạt **sát nút**: trung bình 5 cách chia là 34,2%, có cách chia chỉ 25,3%. Cần nói rõ điều này khi báo cáo.

### 8.4 Theo khoảng cách (bắt ở mốc 0,2, `phan_1`)

| Khoảng cách | Sự kiện | M6 | LGB2 | LGB4 |
|---|---|---|---|---|
| Dưới 200 km | 196 | 47% | 42% | **59%** |
| 200–300 km | 214 | 52% | 51% | **60%** |
| 300–500 km | 385 | 38% | 42% | **55%** |
| 500–800 km | 110 | 26% | 22% | **34%** |
| Trên 800 km | 36 | 14% | 0% | **44%** |

### 8.5 Kiểm tra độ tin cậy

| Kiểm tra | Kết quả |
|---|---|
| Mức tăng theo giờ (LGB4 − LGB2) | 00 UTC +0,026; 06 UTC +0,102; 12 UTC +0,093; 18 UTC +0,085. Không dồn vào 00/12; thấp nhất lúc 00 UTC vì dùng bản phát hôm trước, đúng kỳ vọng |
| Chênh học và kiểm chứng (ngưỡng 0,15) | LGB4 0,146, LGB2 0,149, M9 0,048: đạt |
| Hội tụ | Đạt |

### 8.6 Điều cần quyết định

1. **LGB4 hay M9?** Hai mô hình gần ngang nhau (khác +0,002, tốt hơn ở 3/5 cách chia). M9 là logistic: đơn giản, ít quá khớp hơn hẳn (0,048 so với 0,146), dễ giải thích, bắt tỉnh xa tốt hơn (41,6% so với 34,2%) nhưng bắt khi đang tạnh kém hơn (27,6% so với 35,4%). Vòng 3 chọn LightGBM chỉ khi khoảng tin cậy của hiệu Brier so với logistic tốt nhất nằm trên 0; ở đây chưa tính khoảng đó. **Đã quyết định theo luật vòng 3: chọn M9** (mục 8.8).
2. **Mốc nguy cơ** (0,06; 0,15; 0,37) được chọn cho LGB2. Xác suất của LGB4 đã khác, nên phải chọn lại theo cùng quy tắc trước khi chạy test.
3. **Tải GEFS vận hành 2020–2025** cho mùa test (cần người thực hiện cho phép). Kiểm giả định trễ 6 giờ.

### 8.7 Bước tiếp theo đề xuất

1. ~~Chọn giữa LGB4 và M9~~: đã chọn M9 (mục 8.8).
2. ~~Chọn lại mốc nguy cơ cho M9~~: đã chọn 0,09; 0,22; 0,34 (mục 8.9).
3. Dừng thêm biến. Đóng băng mô hình, biến, tham số, mốc.
4. Tải và xử lý GEFS vận hành cùng các nguồn khác cho 2020–2025; chạy test **một lần**.
5. Cập nhật báo cáo, ghi rõ bài học ERA5 tại `t` (mục 3) là một phát hiện của đề tài.

### 8.8 Chọn mô hình theo luật vòng 3

Luật lấy nguyên từ vòng 3, ghi vào sổ trước khi tính: chọn LightGBM (LGB4) chỉ khi khoảng tin cậy 95% của hiệu Brier (logistic tốt nhất M9 trừ LGB4), lấy lại cặp theo nhóm bão (2000 lần, seed 42) trên `phan_1`, nằm hoàn toàn trên 0. Ngược lại chọn logistic. Kết quả lưu ở `experiments/huong3_20261205_042458/chon_mo_hinh.json`.

| | Giá trị |
|---|---|
| Hiệu Brier (M9 − LGB4), `phan_1` | 0,000021 [−0,000215; 0,000263] |
| Khoảng chứa 0 | Có |
| **Chọn** | **M9** |
| Các cách chia khác (chỉ báo thêm) | Khoảng đều chứa 0; LGB4 nhỉnh hơn ở `phan_2`, `phan_3`, M9 nhỉnh hơn ở `phan_4`, `phan_5` |

**M9 = M6 thêm log(1 + mưa GEFS trung bình tỉnh) và log(1 + mưa GEFS lớn nhất trong tỉnh)**, logistic hồi quy.

| Chỉ số ở mốc 0,2 | Cần | M9 `phan_1` | M9 qua 5 cách chia |
|---|---|---|---|
| Bắt tỉnh xa > 500 km | từ 35% | **43,2%** | 31,5–45,9% |
| Bắt khi đang tạnh | từ 20% | **28,8%** | 25,6–28,8% |
| Cảnh báo đúng | từ 35% | **39,7%** | 38,5–39,9% |
| Đạt cả ba | | **Có** | 4/5 cách chia (`phan_4` hụt tỉnh xa) |
| Số cảnh báo / báo nhầm | | 1.248 / 752 | |

Vì sao M9 là lựa chọn hợp lý ngoài việc đúng luật:
- BSS ngang LGB4 (0,259 so với 0,261 trên `phan_1`).
- Chênh học và kiểm chứng rất thấp (0,048 so với 0,146): ít quá khớp, kỳ vọng giữ điểm tốt hơn khi chạy test.
- Đạt ba mức ổn định hơn: 4/5 cách chia, trong khi LGB4 có cách chia chỉ bắt 25% tỉnh xa.
- Hệ số logistic giải thích được, dễ trình bày với giảng viên.

Đổi lại, M9 bắt sự kiện khi tỉnh đang tạnh kém hơn LGB4 (28,8% so với 39,4% trên `phan_1`), nhưng vẫn trên mức 20%.

### 8.9 Mốc mức nguy cơ cho M9

Quy tắc lấy nguyên từ vòng 3 (`configs/bao.yaml`, mục `huan_luyen_vong3.moc_nguy_co`), ghi vào sổ trước khi tính. Chọn trên dự báo ngoài phần học của `phan_1`, lưới bước 0,01:
- **Trung bình:** mốc lớn nhất còn bắt ít nhất 70% sự kiện.
- **Cao:** mốc lớn nhất còn bắt ít nhất 50% sự kiện.
- **Rất cao:** mốc nhỏ nhất có ít nhất 50% cảnh báo đúng, với ít nhất 100 dòng.

Kết quả lưu ở `experiments/huong3_20261205_042458/moc_nguy_co.csv`.

| Mức | Từ xác suất | Số dòng từ mốc | Tỷ lệ xảy ra từ mốc | Bắt được từ mốc | Mốc qua 5 cách chia | Mốc cũ (LGB2) |
|---|---|---|---|---|---|---|
| Trung bình | **0,09** | 2.355 | 29% | 71% | 0,08–0,09 | 0,06 |
| Cao | **0,22** | 1.137 | 42% | 50% | 0,20–0,22 | 0,15 |
| Rất cao | **0,34** | 696 | 51% | 38% | 0,33–0,35 | 0,37 |

Ba mốc tăng dần và rất ổn định qua 5 cách chia. Chia theo từng mức (`phan_1`):

| Mức | Số dòng | Số sự kiện | Tỷ lệ xảy ra |
|---|---|---|---|
| Thấp (dưới 0,09) | 61.973 | 270 | 0,4% |
| Trung bình (0,09–0,22) | 1.218 | 199 | 16% |
| Cao (0,22–0,34) | 441 | 118 | 27% |
| Rất cao (từ 0,34) | 696 | 354 | 51% |

So với LGB2: ở mức Rất cao, M9 bắt 38% sự kiện (LGB2 23%) với cùng tỷ lệ đúng khoảng 50%. Báo thêm cho LGB4: 0,08; 0,22; 0,33.

Lưu ý: M9 hơi báo quá tay ở xác suất cao (mục 6 của notebook 07), nhưng mốc Rất cao được chọn theo tỷ lệ đúng thực tế nên không bị ảnh hưởng. Chưa thử hiệu chỉnh xác suất cho M9; ở vòng 3, hiệu chỉnh bị loại vì không cải thiện.
