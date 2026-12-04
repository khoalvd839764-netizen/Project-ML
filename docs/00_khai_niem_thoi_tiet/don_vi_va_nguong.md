# Đơn vị và ngưỡng

Quy ước đọc số liệu và các mốc được coi là đáng chú ý.

## 1. Đơn vị và quy đổi

**Đã chốt (2026-12-04): dự án thống nhất theo quy ước của Việt Nam.**

| Đại lượng | Quy ước trong tài liệu và kết quả |
|---|---|
| Mưa | Tổng lượng mưa tính bằng **mm**, mốc chính trong **24 giờ** (thêm 48 và 72 giờ) |
| Gió trung bình | Trung bình **2 phút**, ghi bằng **km/h**, kèm cấp Beaufort khi phân cấp |
| Gió giật | Gió tăng tức thời, khoảng **2 giây**, ghi bằng km/h |
| Khí áp | **hPa** |
| Thời gian | Văn bản ghi giờ Việt Nam; dữ liệu lưu giờ UTC |

Dữ liệu gốc dùng đơn vị khác thì quy đổi theo bảng dưới.

| Đại lượng | Đơn vị gặp trong dữ liệu | Quy đổi |
|---|---|---|
| Tốc độ gió | knot (kt) | 1 kt = 1,852 km/h = 0,514 m/s |
| Tốc độ gió | m/s | 1 m/s = 3,6 km/h |
| Khoảng cách | hải lý (nmile) | 1 nmile = 1,852 km |
| Khí áp | hPa, mb, Pa | 1 hPa = 1 mb = 100 Pa |
| Nhiệt độ | K, °C | °C = K − 273,15 |
| Cường độ mưa (IMERG) | mm/giờ, mỗi ảnh 30 phút | Lượng mưa (mm) = tổng giá trị các ảnh × 0,5 |

## 2. Thời gian

- Dữ liệu dùng giờ **UTC**. Giờ Việt Nam = UTC + 7.
- "Mưa 24 giờ tới" là 24 giờ liên tục tính từ thời điểm dự báo, không phải một ngày theo lịch.

## 3. Cùng một cơn gió, mỗi cơ quan một con số

Tốc độ gió trung bình phụ thuộc khoảng thời gian lấy trung bình. Khoảng càng ngắn thì số thường càng lớn.

| Trung bình | Cơ quan |
|---|---|
| 1 phút | Cơ quan Mỹ |
| 2 phút | CMA (Trung Quốc); Việt Nam theo Quyết định 18/2021/QĐ-TTg |
| 3 phút | IMD (Ấn Độ) |
| 10 phút | Tokyo (Nhật Bản), HKO (Hồng Kông) |

Ví dụ bão Kajiki lúc 16 giờ ngày 25/8/2025 (giờ Việt Nam):

| Cơ quan | Trung bình | kt | km/h |
|---|---|---|---|
| Tokyo | 10 phút | 65 | khoảng 120 |
| CMA | 2 phút | 76 | khoảng 141 |
| Mỹ | 1 phút | 85 | khoảng 157 |

- Không so trực tiếp các số này, và không gán cấp gió Việt Nam cho số lấy trung bình khác 2 phút.
- Cột `WMO_WIND` của IBTrACS **không được quy đổi** về cùng một khoảng trung bình.
- Dự án lấy **trung bình 2 phút** làm chuẩn (mục 1). Trong IBTrACS, cơ quan dùng khoảng này là CMA, nên **đề xuất** lấy cột `CMA_WIND` (đổi kt sang km/h) làm nguồn gió bão. Không tự quy đổi số của cơ quan khác sang 2 phút.
- Lưu ý: `CMA_WIND` là phân tích của Trung Quốc, không phải số liệu chính thức của Việt Nam. Đếm sơ bộ tại các thời điểm dự báo (tâm cách đất liền dưới 500 km): thiếu giá trị này ở khoảng 18% thời điểm giai đoạn 1998–2019 và khoảng 9% giai đoạn 2020–2025; chi tiết ở [input_output.md](../04_bai_toan_va_mo_hinh/input_output.md), mục 3.
- Gió 10 m của ERA5 không phải trung bình 2 phút và không quy đổi được bằng đổi đơn vị, nên không gán cấp gió cho số này. Định nghĩa gió giật của ERA5 cũng cần đối chiếu với mốc 2 giây.

## 4. Thang cấp gió Beaufort (cấp 6 đến 17)

Theo Phụ lục III, Quyết định 18/2021/QĐ-TTg.

| Cấp | m/s | km/h | Mức nguy hại trên đất liền |
|---|---|---|---|
| 6 | 10,8–13,8 | 39–49 | Cây cối rung chuyển, khó đi ngược gió |
| 7 | 13,9–17,1 | 50–61 | Như trên |
| 8 | 17,2–20,7 | 62–74 | Gãy cành cây, tốc mái, thiệt hại nhà cửa; không thể đi ngược gió |
| 9 | 20,8–24,4 | 75–88 | Như trên |
| 10 | 24,5–28,4 | 89–102 | Đổ cây cối, nhà cửa, cột điện; thiệt hại rất nặng |
| 11 | 28,5–32,6 | 103–117 | Như trên |
| 12 | 32,7–36,9 | 118–133 | Sức phá hoại cực kỳ lớn |
| 13 | 37,0–41,4 | 134–149 | Như trên |
| 14 | 41,5–46,1 | 150–166 | Như trên |
| 15 | 46,2–50,9 | 167–183 | Như trên |
| 16 | 51,0–56,0 | 184–201 | Như trên |
| 17 | 56,1–61,2 | 202–220 | Như trên |

## 5. Mưa: quy định của Việt Nam

**Định nghĩa** (Điều 5):

| Loại | Tổng lượng mưa trong 24 giờ |
|---|---|
| Mưa lớn | trên 50 mm |
| Mưa to | trên 50 mm đến 100 mm |
| Mưa rất to | trên 100 mm |

**Cấp độ rủi ro thiên tai do mưa lớn** (Điều 44, tóm lược):

| Lượng mưa trong 24 giờ | Cấp rủi ro có thể gặp |
|---|---|
| 100–200 mm (hoặc 50–100 mm trong 12 giờ) | 1 đến 3 |
| trên 200 đến 400 mm | 2 đến 4 |
| trên 400 mm | 3 đến 4 |

Cấp cụ thể **còn tùy số ngày mưa kéo dài, địa hình và phạm vi** (một tỉnh hay nhiều tỉnh, tỷ lệ huyện, xã). Chỉ biết lượng mưa 24 giờ thì chưa xác định được cấp, nên dự án **không dự báo cấp độ rủi ro**.

## 6. Mốc của dự án

### Mưa (đầu ra chính)

| Mốc trong 24 giờ | Vai trò |
|---|---|
| trên 100 mm | Bắt đầu đáng chú ý; **ngưỡng tạm của nhãn chính (đã chốt)** |
| trên 200 mm | Nguy hiểm cao; theo số đếm tạm chỉ đủ để mô tả |
| trên 400 mm | Chỉ để mô tả; dự đoán là rất ít mẫu, chưa đếm |

Ngưỡng chính thức `R*` **chưa chốt**, chốt sau khi khám phá dữ liệu 1998–2019. **Đã chốt (2026-12-04):** mưa của tỉnh lấy trung bình làm nhãn chính, phân vị 90 các ô làm nhãn phụ, trên 34 tỉnh; số đếm tạm ở [input_output.md](../04_bai_toan_va_mo_hinh/input_output.md#nhãn). Mốc cho 48 và 72 giờ chưa bàn.

### Gió giật (đầu ra phụ)

- Đề xuất mốc đáng chú ý: **62 km/h** (bằng đầu cấp 8). **Chưa chốt.**
- Thang Beaufort ở trên phân cấp theo gió trung bình, **không phải ngưỡng gió giật** theo quy định. Dùng mốc này cho gió giật là lựa chọn của dự án.
- Gió của ERA5 thường thấp hơn thực tế, nên ngưỡng chính thức `G*` có thể phải đặt theo bách phân vị.

## Nguồn

- Quyết định 18/2021/QĐ-TTg, Điều 5, Điều 44 và Phụ lục III: [bản trên vupc.mae.gov.vn](https://vupc.mae.gov.vn/Data/files/18_2021_QD-TTg.doc). Có hiệu lực từ 01/07/2021; chưa xác minh các sửa đổi sau này. Tiêu chí theo huyện cần xem lại do thay đổi đơn vị hành chính năm 2025.
- Khoảng lấy trung bình gió: [tài liệu kỹ thuật IBTrACS v04r01](https://www.ncei.noaa.gov/sites/default/files/2025-04/IBTrACS_version4r01_Technical_Details.pdf).
- Số liệu Kajiki: IBTrACS v04r01.

## Lịch sử phiên bản

**Phiên bản hiện tại: 2.1.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng. Sửa nhỏ (câu chữ, bổ sung, đính chính) tăng số sau: 1.0 → 1.1. Đổi quyết định, ngưỡng hoặc cấu trúc tệp tăng số trước: 1.x → 2.0.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 2.1 | 2026-12-04 | Bỏ đảo xa phía nam khỏi phép đo (số mẫu mới) và đưa địa hình, ERA5, độ ẩm đất vào bảng mẫu |
| 2.0 | 2026-12-04 | Chốt ngưỡng tạm 100 mm và cách lấy mưa của tỉnh; số đếm CMA_WIND theo vùng 500 km |
| 1.1 | 2026-12-04 | Thay số đếm `CMA_WIND` tại điểm đất liền bằng số đếm tại thời điểm dự báo vùng 200 km |
| 1.0 | 2026-12-04 | Bản đầu tiên: thống nhất đơn vị theo Việt Nam (gió trung bình 2 phút), Beaufort, quy định mưa, mốc của dự án |
