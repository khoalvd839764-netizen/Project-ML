# Mô tả Input và Output của mô hình

Trạng thái: **nháp** (2026-12-02), các mục đánh dấu **[CHỐT]** chưa được xác nhận. Tổng quan: [../reports/00_tong_quan.md](../reports/00_tong_quan.md).

## 1. Bài toán

Cho một cơn bão đang ảnh hưởng Việt Nam, dự báo **xác suất mỗi tỉnh chịu mưa cực đoan** trong 24 giờ tới (chính; thêm mốc 48 và 72 giờ), và xếp hạng các tỉnh theo nguy cơ. **Dự báo được cập nhật liên tục:** cứ sau một khoảng thời gian cố định `Δ` (đề xuất 6 giờ), khi bão đã di chuyển, em dự báo lại bằng vị trí và cường độ mới nhất đã quan sát được.

- Đây là **mức nguy hiểm (hazard)**, không phải thiệt hại.
- Mẫu: một bộ ba (cơn bão, thời điểm dự báo, tỉnh).
- Thời điểm đầu `t0`: lúc tâm bão đổ bộ Việt Nam. **[CHỐT]** cách xác định `t0` (điểm đổ bộ nội suy, hay điểm gần bờ nhất khi bão không vào hẳn đất liền).
- Các thời điểm dự báo: `t0`, `t0 + Δ`, `t0 + 2Δ`, ... cho đến khi bão không còn ảnh hưởng (tối đa khoảng 72 giờ sau `t0`). **[CHỐT]** `Δ`: đề xuất **6 giờ**, khớp với tần suất điểm của IBTrACS; có thể thử 3 giờ hoặc 12 giờ.
- Cơn bão "ảnh hưởng Việt Nam": đổ bộ trực tiếp, hay tâm bão cách bờ dưới một ngưỡng km. **[CHỐT]**
- Đơn vị tỉnh: ranh giới FAO GAUL, bản 2015 (64 tỉnh cũ) hoặc bản 2025 (34 tỉnh sau sáp nhập). **[CHỐT]** chưa chọn.

## 2. Input

Chỉ dùng thông tin **có tại thời điểm dự báo `t`** (không dùng gì xảy ra sau `t`). Mỗi lần cập nhật, các biến về bão và khí quyển được lấy lại theo vị trí mới.

| Nhóm | Biến | Nguồn |
|---|---|---|
| Bão | Vĩ độ, kinh độ, gió cực đại, khí áp tâm, hướng và tốc độ di chuyển | IBTrACS |
| Quan hệ bão và tỉnh | Khoảng cách từ tâm bão tới tâm tỉnh; hướng tương đối; khoảng cách từ tỉnh tới điểm đổ bộ | Tính từ trên |
| Địa hình tỉnh | Độ cao trung bình, độ cao tối đa, độ dốc trung bình, khoảng cách tới bờ | Copernicus DEM |
| Khí quyển tại `t` | Điểm sương, khí áp mực biển, gió 10 m (trung bình trong tỉnh) | ERA5 |
| Đất | Độ ẩm đất trước bão | ERA5-Land |
| Diễn biến từ lúc vào bờ (**mới**, vì dự báo cập nhật) | Số giờ kể từ `t0` đến `t`; **mưa đã rơi** từ `t0` đến `t` tại tỉnh (quan sát); bão đang mạnh lên hay yếu đi (đổi gió so với lần cập nhật trước) | Tính từ IBTrACS và IMERG |
| Lịch | Tháng | — |

Số biến nhỏ (khoảng 15–25), vì số cơn bão ít. **[CHỐT]** danh sách biến cuối cùng sau EDA.

## 3. Output

Cho mỗi (cơn bão, thời điểm dự báo, tỉnh):
1. Xác suất mưa tích lũy 24 giờ tới (mốc chính), thêm mốc 48 và 72 giờ, vượt ngưỡng cực đoan `R*`.
2. **Phụ:** xác suất **gió giật** vượt ngưỡng mạnh `G*` trong cùng các mốc.
3. **Xếp hạng** tỉnh theo xác suất, và mức cảnh báo: xanh, vàng, cam, đỏ, lấy mức cao hơn của hai loại nguy hiểm (không gộp thành một chỉ số vì phải chọn trọng số tùy ý).

**Nhãn:** mưa tích lũy **từ `t` đến `t + 24/48/72 giờ`** tại tỉnh (IMERG), vượt `R*` hay không. Cách tính mưa của tỉnh (mưa lớn nhất ở một ô lưới, hay trung bình theo tỉnh) và ngưỡng `R*` **chưa chốt**, quyết định sau EDA. Phương án ngưỡng `R*`: ngưỡng tuyệt đối (ví dụ 100, 200, 300 mm) hoặc bách phân vị của mưa trong các cơn bão.

**Nhãn gió (phụ):** gió giật lớn nhất trong tỉnh từ `t` đến `t + 24/48/72 giờ` từ ERA5 (băng tần `wind_gust_since_previous_post_processing_10m`), vượt ngưỡng `G*` hay không. `G*` chốt sau EDA. **Lưu ý:** đây là dữ liệu tái phân tích; gió 10 m của ERA5 bị làm phẳng (khoảng 40% gió ở tâm bão trong bão Kajiki 2025), gió giật cao hơn rõ nhưng chưa có số đo trạm để đối chiếu. Dùng chủ yếu để xếp hạng tỉnh.

## 4. Chia dữ liệu

- Chia **theo cơn bão**, không theo dòng. **Tất cả các tỉnh và tất cả các thời điểm cập nhật của một cơn bão** nằm trọn trong train, hoặc val, hoặc test. Nếu để thời điểm này của một cơn bão ở phần học còn thời điểm khác ở phần kiểm tra thì kết quả đẹp giả, vì hai thời điểm cách nhau 6 giờ gần như giống nhau.
- Dự báo cập nhật cho **nhiều dòng hơn**, nhưng không thêm cơn bão mới: số mẫu độc lập vẫn là số cơn bão (khoảng 115).
- Giữ các cơn bão của những năm gần nhất làm tập test, chạm một lần.
- Giai đoạn: từ 1998 đến 2025 (IMERG trên Earth Engine phủ từ 1998). **[CHỐT]** năm cụ thể sau khi đếm số cơn bão.

## 5. Đánh giá

- PR-AUC, ROC-AUC, Brier score và Brier skill score so với climatology theo tỉnh.
- Xếp hạng: độ trúng top-k, tương quan hạng giữa xác suất và mưa quan sát.
- Baseline: tần suất lịch sử theo tỉnh; quy tắc theo khoảng cách tới tâm bão.
- Báo cáo theo từng mốc 24, 48, 72 giờ, **theo số giờ kể từ lúc vào bờ** (lần cập nhật đầu so với các lần sau), và khoảng tin cậy. Mong đợi: dự báo 24 giờ từ lần cập nhật gần hơn chính xác hơn dự báo 72 giờ từ `t0`.
- Giải thích bằng SHAP.

## 6. Hạn chế

- Ít cơn bão độc lập, nên kết quả kém chắc chắn (khoảng tin cậy rộng).
- Mưa là mức nguy hiểm, không phải thiệt hại.
- Nhãn gió là dữ liệu tái phân tích ERA5, thấp hơn thực tế và chưa đối chiếu trạm.
- Nhãn từ IMERG là ước lượng vệ tinh, có sai số ở vùng núi.
- Mô hình dùng đường đi và cường độ **quan sát được tại mỗi thời điểm cập nhật**, nên chưa dự báo trước khi bão vào bờ.
- "Mưa đã rơi" dùng làm đầu vào là số quan sát. Khi vận hành thật, mưa vệ tinh có độ trễ vài giờ; em chưa kiểm tra độ trễ này.
- Mưa sau khi bão vào bờ không chỉ do bão (không khí lạnh, gió mùa...), nên có phần sai số không giải thích được bằng thông tin về bão.
- Ranh giới tỉnh trước sáp nhập 2025.

## 7. Ví dụ bảng minh họa (dữ liệu giả)

**Toàn bộ số dưới đây là số bịa để minh họa hình dạng bảng, không phải kết quả thật.** Tên cơn bão và ngày là giả định. Ngưỡng cảnh báo là giá trị tạm.

### Bảng A. Quỹ đạo bão (IBTrACS, 6 giờ một điểm)

Cơn bão giả định "Bão X", 2026:

| ngay_gio | vi_do | kinh_do | gio_cuc_dai (km/h) | khi_ap (hPa) | toc_do_di_chuyen (km/h) |
|---|---|---|---|---|---|
| 2026-09-20 06:00 | 16,2 | 111,1 | 140 | 948 | 20 |
| 2026-09-20 12:00 | 16,6 | 109,9 | 135 | 951 | 21 |
| 2026-09-20 18:00 | 17,1 | 108,6 | 130 | 955 | 19 |
| **2026-09-21 00:00 (`t0`)** | 17,4 | 107,0 | 120 | 960 | 19 |
| 2026-09-21 06:00 | 17,9 | 105,6 | 100 | 972 | 19 |
| 2026-09-21 12:00 | 18,4 | 104,2 | 80 | 982 | 20 |
| 2026-09-21 18:00 | 18,9 | 102,9 | 60 | 990 | 22 |
| 2026-09-22 00:00 | 19,3 | 101,6 | 45 | 996 | 22 |

`t0` = 2026-09-21 00:00, điểm đầu tiên nằm trên đất liền (17,4; 107,0), gần Quảng Trị. Các thời điểm cập nhật tiếp theo là các dòng sau đó, cách nhau 6 giờ.

### Bảng B. Một dòng huấn luyện (cơn bão × thời điểm × tỉnh)

Ví dụ (Bão X, thời điểm `t0` = 2026-09-21 00:00, tỉnh Quảng Bình, tọa độ tỉnh giả định 17,1; 106,0), hiển thị dọc cho dễ đọc, thực tế là một dòng ngang:

| Cột | Giá trị | Ý nghĩa |
|---|---|---|
| bao_id | 2026_X | Mã cơn bão |
| thoi_diem_du_bao | 2026-09-21 00:00 | Thời điểm `t` (ở đây là `t0`) |
| tinh | Quang Binh | Tỉnh |
| gio_ke_tu_t0 | 0 | Số giờ kể từ `t0` |
| mua_da_roi (mm) | 0 | Mưa đã rơi từ `t0` đến `t` tại tỉnh (quan sát) |
| doi_gio_so_voi_lan_truoc (km/h) | −10 | Gió bão lúc `t` trừ gió lần cập nhật trước (120 − 130) |
| gio_cuc_dai | 120 | Gió cực đại của bão lúc `t` (km/h) |
| khi_ap | 960 | Khí áp tâm lúc `t` (hPa) |
| toc_do_di_chuyen | 19 | Tốc độ di chuyển (km/h) |
| huong_di_chuyen | 280 | Hướng di chuyển (độ) |
| khoang_cach_tam_bao_tinh | 110 | Từ tâm bão lúc `t` tới tỉnh (km) |
| khoang_cach_tinh_diem_do_bo | 110 | Từ tỉnh tới điểm đổ bộ (km); bằng khoảng cách trên vì `t` = `t0` |
| huong_tuong_doi | 175 | Tỉnh nằm ở hướng nào so với tâm bão (độ) |
| do_cao_tb | 220 | Độ cao trung bình tỉnh (m) |
| do_cao_max | 1980 | Độ cao tối đa (m) |
| do_doc_tb | 9,5 | Độ dốc trung bình (độ) |
| khoang_cach_toi_bo | 35 | Khoảng cách tới bờ (km) |
| diem_suong | 25,8 | Điểm sương lúc `t` (°C) |
| do_am_dat_truoc_bao | 0,38 | Độ ẩm đất (thể tích) |
| thang | 9 | Tháng |

**Nhãn (chỉ có khi huấn luyện và đánh giá):**

| Cột | Giá trị | Ý nghĩa |
|---|---|---|
| mua_24h (mm) | 210 | Mưa tích lũy 24 giờ từ `t` (IMERG) |
| mua_48h (mm) | 340 | 48 giờ |
| mua_72h (mm) | 390 | 72 giờ |
| y_mua_24h, y_mua_48h, y_mua_72h | 1, 1, 1 | Có vượt ngưỡng `R*` không (với `R*` giả định) |
| gio_giat_24h (km/h) | 105 | Gió giật lớn nhất trong 24 giờ từ `t` (ERA5) |
| gio_giat_72h (km/h) | 118 | 72 giờ |
| y_gio_24h, y_gio_48h, y_gio_72h | 1, 1, 1 | Có vượt ngưỡng `G*` không (với `G*` giả định) |

Nhãn lấy từ mưa và gió **sau** `t`, nên không được lọt vào các cột đặc trưng.

Cùng cặp (Bão X, Quảng Bình) còn có các dòng khác cho `t0 + 6h`, `t0 + 12h`, ...; mỗi dòng có đặc trưng và nhãn riêng (xem bảng E). Tất cả các dòng của Bão X nằm cùng một phần khi chia dữ liệu.

### Bảng C. Output mô hình tại một thời điểm (cơn bão × thời điểm × tỉnh × mốc)

Bão X tại `t0` = 2026-09-21 00:00, mốc 24 giờ tới:

| bao_id | thoi_diem | tinh | moc | xac_suat_mua_cuc_doan | xac_suat_gio_giat | muc_canh_bao (cao hơn của hai) |
|---|---|---|---|---|---|---|
| 2026_X | 2026-09-21 00:00 | Quang Binh | 24 giờ | 0,64 | 0,52 | Đỏ |
| 2026_X | 2026-09-21 00:00 | Quang Tri | 24 giờ | 0,60 | 0,55 | Đỏ |
| 2026_X | 2026-09-21 00:00 | Ha Tinh | 24 giờ | 0,41 | 0,58 | Cam |

Mức cảnh báo từ **xác suất cao hơn của hai loại nguy hiểm** (mưa, gió giật): dưới 0,20 Xanh; từ 0,20 đến dưới 0,40 Vàng; từ 0,40 đến dưới 0,60 Cam; từ 0,60 trở lên Đỏ. Ngưỡng tạm, sẽ chọn trên tập kiểm chứng. Không gộp mưa và gió thành một chỉ số vì phải chọn trọng số tùy ý. Ví dụ Hà Tĩnh: mưa 0,41 nhưng gió giật 0,58, nên mức cuối theo gió là Cam.

### Bảng D. Bảng cuối cho một cơn bão tại một thời điểm (xếp hạng tỉnh)

Bão X tại `t0`, xếp hạng theo xác suất cao hơn của hai loại nguy hiểm trong 24 giờ tới. Cột mưa 72 giờ chỉ để tham khảo.

| Hạng | Tỉnh | Mưa 24 giờ | Gió giật 24 giờ | Mức cuối (24 giờ) | Mưa 72 giờ (tham khảo) |
|---|---|---|---|---|---|
| 1 | Quảng Bình | 0,64 | 0,52 | Đỏ | 0,71 |
| 2 | Quảng Trị | 0,60 | 0,55 | Đỏ | 0,68 |
| 3 | Hà Tĩnh | 0,41 | 0,58 | Cam | 0,55 |
| 4 | Thừa Thiên Huế | 0,38 | 0,35 | Vàng | 0,52 |
| 5 | Nghệ An | 0,22 | 0,30 | Vàng | 0,41 |
| 6 | Đà Nẵng | 0,13 | 0,27 | Vàng | 0,27 |
| 7 | Quảng Nam | 0,15 | 0,18 | Xanh | 0,30 |
| 8 | Thanh Hóa | 0,08 | 0,12 | Xanh | 0,19 |
| 9 | Quảng Ngãi | 0,05 | 0,07 | Xanh | 0,12 |
| 10 | Ninh Bình | 0,02 | 0,03 | Xanh | 0,05 |

Bản đồ tô màu theo mức cảnh báo là sản phẩm trình bày chính. Sau 6 giờ, bảng này được tính lại với vị trí mới của bão (xem bảng E).

### Bảng E. Dự báo cập nhật liên tục cho một tỉnh (ví dụ giả)

Bão X, tỉnh Quảng Bình (tọa độ giả định 17,1; 106,0), `Δ` = 6 giờ. Mỗi dòng là một lần cập nhật dùng vị trí mới nhất của bão (khớp bảng A):

| Lần cập nhật | Thời điểm | Giờ kể từ `t0` | Tâm bão cách tỉnh (km) | Gió bão (km/h) | Mưa đã rơi (mm) | Xác suất mưa cực đoan trong 24 giờ tới |
|---|---|---|---|---|---|---|
| 0 (`t0`) | 09-21 00:00 | 0 | 110 | 120 | 0 | 0,64 |
| 1 | 09-21 06:00 | 6 | 100 | 100 | 70 | 0,67 |
| 2 | 09-21 12:00 | 12 | 240 | 80 | 150 | 0,45 |
| 3 | 09-21 18:00 | 18 | 385 | 60 | 190 | 0,21 |
| 4 | 09-22 00:00 | 24 | 525 | 45 | 210 | 0,08 |

Con số là giả định, chỉ để minh họa. Dòng 0 khớp với bảng B (mưa 24 giờ từ `t0` là 210 mm, bằng "mưa đã rơi" ở dòng 4) và bảng C, D (0,64). Bão tiến gần tỉnh rồi xa dần nên xác suất tăng nhẹ rồi giảm; mỗi lần cập nhật chỉ dự báo 24 giờ tiếp theo nên không phải đoán xa như dự báo một lần lúc `t0`.

### Luồng từ bảng này sang bảng kia

```
Bảng A (quỹ đạo bão) -> xác định cơn bão ảnh hưởng và t0
   -> với mỗi thời điểm cập nhật t0, t0+6h, ... ghép với tỉnh, địa hình, khí quyển -> Bảng B (cơn bão x thời điểm x tỉnh, ~15-25 cột)
   -> lấy mưa IMERG và gió giật ERA5 sau mỗi thời điểm t -> nhãn mưa (chính) và nhãn gió (phụ)
   -> chia theo cơn bão: train / val / test
   -> mô hình -> Bảng C (xác suất) -> xếp hạng -> Bảng D + bản đồ; lặp lại sau mỗi 6 giờ (Bảng E)
```

## 8. Việc còn mở

- [ ] Cách xác định `t0` và định nghĩa cơn bão "ảnh hưởng Việt Nam".
- [ ] Cách tính mưa của tỉnh và ngưỡng `R*` (sau EDA).
- [ ] Danh sách biến cuối cùng.
- [ ] Năm chia train, val, test (sau khi đếm số cơn bão).
- [ ] Xác nhận giả định: mưa là đầu ra chính và gió giật là đầu ra phụ; dự báo cập nhật mỗi `Δ` giờ; đơn vị theo tỉnh.
- [ ] Khoảng cập nhật `Δ` (đề xuất 6 giờ).
- [ ] Ngưỡng `R*` và `G*` phải tương đương về mức nguy hiểm, nếu không khi lấy mức cao hơn của hai loại thì một loại luôn "thắng".
- [ ] Giảng viên xác nhận hướng.
