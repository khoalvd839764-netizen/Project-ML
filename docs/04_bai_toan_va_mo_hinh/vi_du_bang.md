# Ví dụ bảng minh họa (dữ liệu giả)

**Toàn bộ số trong tệp này là số bịa để minh họa hình dạng bảng, không phải kết quả thật.** Bão X và các tỉnh A đến F không có thật. Định nghĩa: [input_output.md](input_output.md).

Giờ trong bảng là **UTC** (giờ Việt Nam = UTC + 7). Ngưỡng dùng trong ví dụ: mưa 100 mm (ngưỡng tạm), gió giật 62 km/h (**chưa chốt**).

## Bảng 1. Một dòng huấn luyện

Bão X, `t` = 2026-09-20 18:00, Tỉnh A. Hiển thị dọc cho dễ đọc, thực tế là một dòng ngang.

| Nhóm | Cột | Giá trị giả |
|---|---|---|
| Khóa | Mã bão, mã nhóm, `t`, tỉnh | Bão X, nhóm X, 2026-09-20 18:00, A |
| Bão | Vĩ độ, kinh độ tâm | 17,2; 107,8 |
| Bão | Gió mạnh nhất (km/h), khí áp tâm (hPa) | 120; 970 |
| Bão | Hướng (độ), tốc độ di chuyển (km/h) | 285; 18 |
| Diễn biến | Gió thay đổi so với 6 giờ trước (km/h) | +5 |
| Diễn biến | Giờ kể từ lần đầu vào vùng 500 km | 30 |
| Bão và đất liền, tỉnh | Tâm tới đất liền, tâm tới Tỉnh A (km) | 90; 150 |
| Bão và tỉnh | Hướng tương đối (độ) | 290 |
| Địa hình | Độ cao trung bình, tối đa (m) | 220; 1.600 |
| Địa hình | Độ dốc (độ), khoảng cách tới bờ (km) | 9,5; 35 |
| Khí quyển | Điểm sương (°C), khí áp mực biển (hPa), gió 10 m (km/h) | 25,8; 1.002; 22 |
| Đất | Độ ẩm đất (m³/m³) | 0,38 |
| Mưa đã rơi | Mưa 24 giờ trước `t` (mm) | 10 |
| Lịch | Tháng | 9 |

**Nhãn** (lấy từ sau `t`, không được lọt vào các cột trên):

| Cửa sổ sau `t` | Mưa trung bình tỉnh (mm) | Nhãn mưa chính | Phân vị 90 các ô (mm) | Nhãn mưa phụ | Ô lưới lớn nhất (mm) | Gió giật lớn nhất (km/h) | Nhãn gió |
|---|---|---|---|---|---|---|---|
| 24 giờ | 244 | 1 | 330 | 1 | 390 | 105 | 1 |
| 48 giờ | 260 | 1 | 350 | 1 | 410 | 105 | 1 |
| 72 giờ | 262 | 1 | 352 | 1 | 412 | 105 | 1 |

## Bảng 2. Đầu ra tại một thời điểm: xếp hạng tỉnh

Bão X, `t` = 2026-09-20 18:00. Xếp theo xác suất mưa 24 giờ (mặc định). Hai [nhãn mức nguy cơ](input_output.md#nhãn-mức-nguy-cơ) đứng cạnh nhau, mốc tạm, không có nhãn tổng.

| Hạng | Tỉnh | Nguy cơ mưa rất to (24 giờ) | Nguy cơ gió giật mạnh (24 giờ) | Mưa 48 giờ | Mưa 72 giờ |
|---|---|---|---|---|---|
| 1 | A | Rất cao (0,63) | Cao (0,52) | 0,70 | 0,71 |
| 2 | B | Cao (0,58) | Cao (0,55) | 0,66 | 0,68 |
| 3 | C | Cao (0,40) | Rất cao (0,60) | 0,53 | 0,55 |
| 4 | D | Trung bình (0,31) | Trung bình (0,33) | 0,45 | 0,49 |
| 5 | E | Thấp (0,12) | Trung bình (0,20) | 0,24 | 0,27 |
| 6 | F | Thấp (0,02) | Thấp (0,03) | 0,05 | 0,05 |

- Tỉnh C có nguy cơ gió giật cao nhất nhưng vẫn đứng hạng 3 khi xếp theo mưa. Xếp theo gió thì C đứng đầu.
- Nhãn gió dựa trên ERA5, chưa đối chiếu trạm, kém chắc hơn nhãn mưa.
- Mức nguy cơ ở đây không phải cấp độ rủi ro thiên tai.

## Bảng 3. Một tỉnh qua các lần cập nhật

Bão X, Tỉnh A. Mỗi dòng là một lần dự báo mới, cách nhau 6 giờ.

| `t` | Giờ kể từ khi vào vùng | Tâm tới đất liền (km) | Tâm tới Tỉnh A (km) | Mưa 24 giờ **trước** `t` (mm) | Nguy cơ mưa rất to (24 giờ tới) | Mưa thật 24 giờ **sau** `t` (mm) | Nhãn |
|---|---|---|---|---|---|---|---|
| 09-20 12:00 | 24 | 180 | 240 | 5 | Cao (0,48) | 210 | 1 |
| 09-20 18:00 | 30 | 90 | 150 | 10 | Rất cao (0,63) | 244 | 1 |
| 09-21 00:00 | 36 | 0 | 70 | 33 | Rất cao (0,78) | 230 | 1 |
| 09-21 06:00 | 42 | 0 | 120 | 141 | Cao (0,55) | 124 | 1 |
| 09-21 12:00 | 48 | 0 | 230 | 210 | Trung bình (0,20) | 56 | 0 |

- Khoảng cách tới đất liền bằng 0 là tâm đã vào đất liền Việt Nam. Dự báo bắt đầu từ trước đó, khi tâm mới vào vùng 500 km; bảng chỉ trích năm mốc.
- "Mưa 24 giờ trước `t`" ở dòng cuối (210) chính là "mưa thật 24 giờ sau `t`" ở dòng đầu.
- Mọi dòng của Bão X, ở mọi tỉnh, nằm cùng một phần khi chia dữ liệu.
- Cột mưa thật và nhãn chỉ có khi huấn luyện và đánh giá.

## Lịch sử phiên bản

**Phiên bản hiện tại: 2.0.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 2.0 | 2026-12-04 | Theo vùng 500 km; thêm cột nhãn phụ phân vị 90 |
| 1.1 | 2026-12-04 | Bảng 2 và 3 hiển thị nhãn mức nguy cơ kèm xác suất |
| 1.0 | 2026-12-04 | Bản đầu tiên: ba bảng giả theo cách sinh thời điểm vùng 200 km |
