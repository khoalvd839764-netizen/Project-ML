# Báo cáo vòng 1, ngày 2026-12-04

**Đề tài:** học máy dự báo mức nguy hiểm do bão theo từng tỉnh ở Việt Nam (xác suất mưa cực đoan).
**Người thực hiện:** Lê Võ Đăng Khoa. **Giảng viên hướng dẫn:** Tăng Lê Ngọc Gia Huy.

## 1. Tổng quan nhanh

| Mục | Nội dung |
|---|---|
| Câu hỏi | Khi bão ở gần, tỉnh nào sắp có mưa trung bình trên 100 mm trong 24 giờ tới? |
| Dữ liệu | Tải xong 7.908/7.908 việc, khoảng 5 GB |
| Bảng mẫu | Mùa 1998–2019: 70.754 dòng, 54 cột, 203 cơn bão |
| Mô hình | Ba baseline và logistic regression |
| Kết quả | Mô hình được giữ (M3) giảm khoảng **14% sai số Brier** so với baseline khoảng cách |
| Mức dùng được | **Còn hạn chế:** ở mốc cảnh báo 0,2 chỉ bắt được 35% sự kiện |
| Tập kiểm tra 2020–2025 | **Chưa mở** |

```mermaid
flowchart LR
    A["Tải dữ liệu"] --> B["Xử lý thành bảng mẫu"] --> C["Huấn luyện<br/>baseline và logistic"] --> D["Đánh giá<br/>kiểm chứng chéo"] -.-> E["Test 2020–2025<br/>(chưa làm)"]
```

## 2. Bài toán

| | |
|---|---|
| Thời điểm dự báo `t` | Mỗi mốc 6 giờ khi tâm bão cách đất liền Việt Nam dưới 500 km, giữ mọi cường độ |
| Đơn vị địa lý | 34 tỉnh |
| Một dòng dữ liệu | (cơn bão, thời điểm `t`, tỉnh) |
| Đầu vào | Chỉ thông tin có tại hoặc trước `t` |
| Nhãn chính | Mưa trung bình tỉnh trong 24 giờ sau `t` trên 100 mm |
| Đầu ra | Xác suất xảy ra, cho từng tỉnh |

## 3. Thu thập dữ liệu

Lệnh: `scripts/cao_du_lieu/fetch_raw.py`. Mỗi tệp được ghi nguồn và mã kiểm tra trong `data/raw/manifest.csv`.

| Dữ liệu | Nguồn | Đã có | Dùng làm |
|---|---|---|---|
| Quỹ đạo, sức gió bão | IBTrACS (NOAA) | Tây Bắc Thái Bình Dương | Thời điểm dự báo, đầu vào |
| Mưa theo giờ | GPM IMERG V07 (NASA) | 2.238 ngày quanh các cơn bão | Mưa đã rơi (đầu vào) và đáp án |
| Khí quyển, gió | ERA5 | 2.238 ngày | Đầu vào |
| Độ ẩm đất | ERA5-Land | 2.238 ngày | Đầu vào |
| Độ cao | Copernicus DEM | 128 ô bản đồ | Đầu vào |
| Ranh giới tỉnh | FAO GAUL | Bản 34 tỉnh (dùng chính) và 64 tỉnh | Gộp lưới theo tỉnh |
| Trạm đo mưa | NOAA GHCN-Daily, ISD | Trạm Việt Nam; 69 tệp ISD máy chủ không có | Đối chiếu mưa vệ tinh |

IMERG từ ngày 1/10/2025 là bản tạm.

## 4. Xử lý dữ liệu

Lệnh: `scripts/xu_ly/process_data.py`. Chi tiết: [xử lý dữ liệu](../docs/02_du_lieu/xu_ly_du_lieu.md).

### 4.1 Các bước

| Bước | Làm gì | Vì sao |
|---|---|---|
| 1 | Chọn thời điểm dự báo từ quỹ đạo bão | Điều kiện 500 km biết được ngay tại `t` |
| 2 | Gộp các cơn bão cách nhau không quá 4 ngày thành một nhóm | Chúng dùng chung đoạn mưa; tách ra sẽ rò rỉ |
| 3 | Xác định ô lưới nằm trong từng tỉnh | Mưa là lưới ô, bài toán hỏi theo tỉnh |
| 4 | Tạo đầu vào: bão, khoảng cách và hướng tới tỉnh, mưa 24 giờ trước, khí quyển, độ ẩm đất, địa hình | Chỉ dùng thông tin trước hoặc tại `t` |
| 5 | Tạo đáp án: mưa 24, 48, 72 giờ sau `t` | Để học và chấm |
| 6 | Kiểm tra tự động, gán nhóm bão vào 5 phần | Cố định cách chia cho mọi mô hình |

### 4.2 Ví dụ một dòng

Bão Doksuri, `t` = 01 giờ ngày 15/9/2017 (giờ Việt Nam), tỉnh Hà Tĩnh:

| Thông tin | Giá trị |
|---|---|
| Sức gió bão tại `t` | 77 kt |
| Khoảng cách tâm bão tới tỉnh | 256 km |
| Mưa trung bình 24 giờ trước | 56,7 mm |
| Mưa trung bình 24 giờ sau (đáp án) | 118,4 mm, vượt 100 mm nên nhãn là 1 |

### 4.3 Kết quả xử lý

| Giai đoạn | Cơn bão | Thời điểm dự báo | Nhóm bão |
|---|---|---|---|
| Học 1998–2019 (đã tạo bảng) | 203 | 2.081 | 165 |
| Kiểm tra 2020–2025 (mới đếm) | 62 | 642 | 48 |

| Mưa 24 giờ, trung bình tỉnh (1998–2019) | Dòng | Nhóm bão | Đánh giá |
|---|---|---|---|
| Trên 100 mm | 1.076 (1,5%) | 90 | Đủ để kết luận |
| Trên 200 mm | 100 | 24 | Sát ngưỡng chỉ mô tả |
| Trên 400 mm | 3 | 2 | Chỉ mô tả |

Ngưỡng giữ ở **100 mm**: ứng với mốc "mưa rất to" và đủ mẫu.

Tỷ lệ mưa trên 100 mm theo khoảng cách từ tâm bão tới tỉnh:

| 0–100 km | 100–200 | 200–300 | 300–500 | 500–800 | trên 800 |
|---|---|---|---|---|---|
| 3,6% | 5,7% | 5,3% | 3,5% | 0,65% | 0,19% |

Gần tâm nhất chưa phải nơi mưa to nhiều nhất.

### 4.4 Dữ liệu thiếu và lỗi đã sửa

- Gió và khí áp bão thiếu 17,9% số dòng, gió thay đổi so với 6 giờ trước thiếu 19,5%, tốc độ và hướng bão thiếu khoảng 2%. Để trống và đánh dấu; chỉ điền lúc huấn luyện.
- Đã sửa lỗi một số đảo xa phía nam bị tính là đất liền khi đo khoảng cách.

### 4.5 Độ tin cậy của dữ liệu

| Kiểm tra | Kết quả |
|---|---|
| Kiểm tra bảng: trùng dòng, thiếu tỉnh, khoảng giá trị, phạm vi mùa | Đạt |
| Cách tính mưa theo tỉnh so với mẫu tính riêng trên Google Earth Engine | Bão Kajiki, 7 tỉnh, lệch tối đa 3,8 mm |
| Mưa vệ tinh so với 16 trạm đo, 1998–2019 | Tương quan ngày khoảng 0,70. Trạm đo trên 100 mm 263 lần, trong đó vệ tinh cũng trên 100 mm 96 lần |

## 5. Huấn luyện

Lệnh: `scripts/huan_luyen/train_bao.py`. Chỉ dùng mùa 1998–2019.

### 5.1 Baseline: các cách đoán đơn giản để làm mốc

| Baseline | Câu hỏi nó trả lời | Cách làm |
|---|---|---|
| B1: tần suất tỉnh | Tỉnh này xưa nay hay mưa to khi có bão không? | Tỷ lệ sự kiện của tỉnh trên phần học, kéo nhẹ về tỷ lệ chung |
| B2: khoảng cách (**mốc chính**) | Tỉnh cách tâm bão bao xa? | Logistic với `d` và `ln(1 + d)`, để đường xác suất tăng rồi giảm được |
| B3: mưa đã rơi | Hôm qua đang mưa to không? | Logistic với `ln(1 + mưa 24 giờ trước)` |

Baseline học riêng, không ảnh hưởng đến việc học của mô hình; chúng chỉ dùng để so khi chấm.

### 5.2 Mô hình: logistic regression, thêm dần nhóm biến

| Mô hình | Biến đầu vào |
|---|---|
| M1 | Bão (vị trí, gió, khí áp, tốc độ, hướng, gió thay đổi, số giờ trong vùng, khoảng cách tới đất liền), quan hệ bão và tỉnh (khoảng cách, hướng), tháng, mưa 24 giờ trước |
| M2 | M1 và địa hình (độ cao, độ dốc, tỷ lệ trên 500 m, khoảng cách tới bờ) |
| M3 | M2 và khí quyển ERA5 tại `t` (điểm sương, khí áp, gió 10 m) |
| M4 | M3 và độ ẩm đất |

Quy tắc giữ một nhóm biến, **đặt trước khi chạy:** Brier skill score tăng trung bình và tăng ở ít nhất 4 trên 5 cách chia phần.

### 5.3 Cách đánh giá

- **Kiểm chứng chéo lồng nhau:** chia nhóm bão thành 5 phần. Vòng ngoài lần lượt học 4 phần và chấm phần còn lại. Vòng trong, chỉ trong phần học, chọn độ phạt `C` trong {0,001; 0,01; 0,1; 1; 10}.
- **Không rò rỉ:** cả nhóm bão nằm cùng một phần; điền thiếu và chuẩn hóa chỉ học trên phần học.
- **Brier:** trung bình của (xác suất − kết quả 0/1)². Càng nhỏ càng tốt.
- **Brier skill score (BSS)** = 1 − Brier mô hình / Brier mốc. Bằng 0 là ngang mốc, dương là tốt hơn.
- **PR-AUC:** khả năng đẩy sự kiện lên đầu danh sách; đoán ngẫu nhiên khoảng 0,015.
- **Khoảng tin cậy 95%:** lấy mẫu lại 2.000 lần theo nhóm bão.

## 6. Kết quả

Mọi con số là kiểm chứng chéo trên 1998–2019. Mọi lượt học hội tụ, không cờ nghi ngờ nào bật.

### 6.1 So sánh mô hình

| Mô hình | Brier | PR-AUC | BSS so với B2 [khoảng 95%] |
|---|---|---|---|
| B1: tần suất tỉnh | 0,01457 | 0,057 | 0,006 [−0,005; 0,018] |
| B2: khoảng cách | 0,01466 | 0,047 | 0 |
| B3: mưa đã rơi | 0,01454 | 0,070 | 0,008 [−0,004; 0,020] |
| M1 | 0,01316 | 0,221 | 0,102 [0,063; 0,142] |
| M2 | 0,01260 | 0,269 | 0,140 [0,100; 0,180] |
| **M3 (giữ)** | **0,01255** | **0,277** | **0,144 [0,097; 0,191]** |
| M4 | 0,01255 | 0,275 | 0,144 [0,099; 0,189] |

M3 hơn B1 với BSS 0,139 và hơn B3 với BSS 0,137.

![So sánh Brier skill score](hinh/vong1/so_sanh_bss.png)

### 6.2 Nhóm biến nào có ích

| Nhóm thêm | BSS tăng trung bình | Số cách chia tốt hơn | Quyết định |
|---|---|---|---|
| Địa hình | 0,040 | 5/5 | Giữ |
| Khí quyển | 0,007 | 5/5 | Giữ, mức tăng nhỏ |
| Độ ẩm đất | −0,001 | 1/5 | Bỏ |

Với khí quyển, ở cách chia chính khoảng tin cậy của hiệu số giữa M2 và M3 vẫn chứa 0.

### 6.3 Độ vững

| Phép kiểm tra | BSS của M3 so với B2 |
|---|---|
| Năm cách chia phần khác nhau | 0,137 đến 0,154 |
| Học 1998–2013, chấm 2014–2019 | 0,161 [0,104; 0,225] |
| Chỉ các tỉnh cách tâm dưới 500 km | 0,157 [0,107; 0,207] |
| Dòng thiếu số gió bão (kèm cảnh báo vì ít sự kiện) | 0,078 [0,017; 0,142] |

Nhóm thời điểm tâm bão đã vào đất liền có quá ít sự kiện (83 dòng), chỉ mô tả.

### 6.4 Xác suất và cảnh báo

![Biểu đồ độ tin cậy](hinh/vong1/do_tin_cay.png)

Xác suất khá sát thực tế đến khoảng 0,3. Ở khoảng 0,4 đến 0,6, dự báo trung bình 0,49 nhưng chỉ xảy ra 0,36.

| Cảnh báo khi xác suất từ | Số dòng cảnh báo | Bắt được sự kiện | Cảnh báo đúng |
|---|---|---|---|
| 0,05 | 4.724 | 73% | 17% |
| 0,10 | 2.578 | 56% | 24% |
| 0,20 | 1.141 | 35% | 33% |
| 0,40 | 375 | 15% | 43% |
| 0,60 | 112 | 6% | 60% |

### 6.5 Mô hình dựa vào đâu

![Hệ số của M3](hinh/vong1/he_so_m3.png)

Hệ số lớn nhất thuộc về khoảng cách tới bờ, khoảng cách tới tâm bão, hướng của tỉnh so với tâm và độ dốc địa hình. Nhiều biến tương quan với nhau, nên không đọc hệ số như quan hệ nguyên nhân.

### 6.6 Ví dụ trên bản đồ

Đây là dự báo của mô hình chưa học nhóm bão đó.

**Đoán tốt: Doksuri 2017.** Ba tỉnh có xác suất cao nhất (Quảng Trị 0,88; Hà Tĩnh 0,82; Huế 0,62) đều mưa trên 100 mm.

![Bản đồ Doksuri](hinh/vong1/ban_do_doksuri.png)

**Báo nhầm chỗ: Haiyan, 10/11/2013.** Xác suất cao ở miền Trung (Huế 0,88), nhưng tỉnh vượt ngưỡng lại là Quảng Ninh.

![Bản đồ Haiyan](hinh/vong1/ban_do_haiyan.png)

**Báo thấp: Podul, 15/11/2013.** Đà Nẵng mưa 263 mm nhưng chỉ được xác suất 0,12.

![Bản đồ Podul](hinh/vong1/ban_do_podul.png)

## 7. Rút ra được gì

1. **Dự báo được ở mức khởi đầu:** mô hình hơn cả ba baseline một cách ổn định.
2. **Một thông tin đơn lẻ không đủ:** ba baseline yếu gần như nhau; cái lợi đến khi kết hợp nhiều thông tin.
3. **Địa hình đóng góp rõ;** khí quyển thêm rất ít; độ ẩm đất chưa thấy ích trong mô hình tuyến tính.
4. **Xác suất đáng tin ở mức thấp và vừa,** đoán quá tay ở mức cao.
5. **Chưa đủ để cảnh báo thật:** từ mốc 0,2 trở lên bỏ sót 65% sự kiện. Mốc tạm của các mức nguy cơ cần xem lại.

## 8. Hạn chế

- **Baseline khoảng cách yếu:** không hơn tần suất tỉnh, nên hơn nó chưa phải thành tích lớn.
- **Cải thiện tập trung:** M3 tốt hơn B2 ở 70 trên 90 nhóm bão có sự kiện, nhưng 10 nhóm chiếm 58% phần giảm sai số.
- **Có đợt kém hơn baseline,** nặng nhất là nhóm tháng 11/2013 (Haiyan, Krosa, Podul).
- **Bỏ sót:** 288 trên 1.076 sự kiện được xác suất dưới 0,05.
- **Đáp án là mưa ước lượng từ vệ tinh,** còn lệch đáng kể so với trạm ở mức mưa rất to.
- **Số liệu hồi cứu:** quỹ đạo bão và ERA5 được phân tích lại sau, nên chạy thời gian thực sẽ kém hơn.
- **Chọn M3 trong bốn cấu hình trên cùng dữ liệu kiểm chứng,** nên điểm có thể hơi lạc quan.
- **Chưa làm:** kết quả theo Bắc, Trung, Nam; mưa 48 và 72 giờ; gió giật; bảng cho tập kiểm tra; đọc điều khoản và cách trích dẫn nguồn dữ liệu. Bảng mẫu mới nhất chưa được chạy lại lần hai để xác nhận ra tệp giống hệt.

## 9. Kế hoạch tiếp theo

1. Thêm một baseline mạnh hơn làm **mốc phụ** (khoảng cách, hướng, tần suất tỉnh, mưa đã rơi); mốc chính giữ nguyên.
2. Huấn luyện LightGBM; chỉ thay M3 nếu khoảng tin cậy của hiệu số nghiêng hẳn về LightGBM.
3. Phân tích các ca sai, thử một số ít biến mới.
4. Hiệu chỉnh xác suất và chốt mốc mức nguy cơ.
5. Đóng băng mô hình, chạy tập kiểm tra 2020–2025 một lần.

## 10. Xin thầy/cô góp ý

1. Vùng dự báo 500 km và 34 tỉnh có phù hợp không?
2. Ngưỡng 100 mm cho mưa trung bình tỉnh 24 giờ nên giữ hay đổi?
3. Giữ baseline khoảng cách làm mốc chính và thêm một mốc phụ mạnh hơn có được không?
4. Nên chọn mốc các mức nguy cơ theo tiêu chí nào: ưu tiên ít bỏ sót hay ít báo nhầm?
5. Có cách nào tiếp cận số liệu mưa trạm của Việt Nam để kiểm tra mưa vệ tinh ở mức tỉnh không?

## 11. Chạy lại

| | |
|---|---|
| Xử lý dữ liệu | `.venv/bin/python scripts/xu_ly/process_data.py` |
| Huấn luyện | `.venv/bin/python scripts/huan_luyen/train_bao.py` |
| Cấu hình | `configs/bao.yaml` |
| Mã commit của lượt huấn luyện | `44e3de9` |
| Kết quả lượt chạy | `experiments/vong1_20261204_202806` (không đưa lên git) |

Xem chi tiết và tự chọn cơn bão: [notebook kết quả](../notebooks/training_report/02_ket_qua_vong1.ipynb). Đề xuất đề tài: [tổng quan](00_tong_quan.md). Tiêu chí đánh giá: [tiêu chí chạy](../docs/06_quy_trinh/tieu_chi_chay.md).
