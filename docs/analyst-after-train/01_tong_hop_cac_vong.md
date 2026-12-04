# Tổng hợp các vòng huấn luyện

Chi tiết: [báo cáo vòng 1](../../reports/03_bao_cao_vong1_day_du_2026-12-04.md), [báo cáo vòng 2](../../reports/04_bao_cao_vong2_2026-12-04.md).

## 1. Các lượt chạy

| Vòng | Lượt chạy | Mã commit | Làm gì |
|---|---|---|---|
| 1 | `vong1_20261204_202806` | `44e3de9` | Ba baseline; logistic M1–M4 thêm dần nhóm biến |
| 2 | `vong2_20261204_212903` | `e1e6f80` | Thêm baseline B4 và LightGBM |

Cùng bảng mẫu: 70.754 dòng, 165 nhóm bão, 1.076 dòng sự kiện thuộc 90 nhóm. Nhãn: mưa trung bình tỉnh 24 giờ trên 100 mm.

## 2. Kết quả (mọi tỉnh)

BSS là Brier skill score so với baseline khoảng cách (B2); khoảng trong ngoặc là 95%.

| Mô hình | Brier | PR-AUC | BSS [khoảng 95%] |
|---|---|---|---|
| B1: tần suất tỉnh | 0,01457 | 0,057 | 0,006 [−0,005; 0,018] |
| B2: khoảng cách | 0,01466 | 0,047 | 0 |
| B3: mưa 24 giờ trước | 0,01454 | 0,070 | 0,008 [−0,004; 0,020] |
| B4: baseline mạnh hơn | 0,01312 | 0,212 | 0,105 [0,070; 0,139] |
| M1: bão và mưa | 0,01316 | 0,221 | 0,102 [0,063; 0,142] |
| M2: thêm địa hình | 0,01260 | 0,269 | 0,140 [0,100; 0,180] |
| **M3: thêm khí quyển (đang giữ)** | **0,01255** | **0,277** | **0,144 [0,097; 0,191]** |
| M4: thêm độ ẩm đất | 0,01255 | 0,275 | 0,144 [0,099; 0,189] |
| LightGBM | 0,01222 | 0,307 | 0,166 [0,126; 0,208] |

## 3. Quyết định

| Câu hỏi | Quyết định | Căn cứ |
|---|---|---|
| Giữ địa hình | Có | BSS tăng trung bình 0,040, ở 5/5 cách chia |
| Giữ khí quyển | Có, ích ít | Tăng 0,007, ở 5/5 cách chia |
| Giữ độ ẩm đất | Không | −0,001, chỉ 1/5 cách chia |
| Thay M3 bằng LightGBM | **Không** | LightGBM so với M3: 0,026 [−0,004; 0,057], khoảng còn chứa 0 |
| M3 có hơn baseline mạnh hơn | Có, ít | M3 so với B4: 0,044 [0,005; 0,084] |
