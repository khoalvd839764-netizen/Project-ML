# Gió, mưa, khí áp và các đại lượng liên quan

Tệp này giải thích các đại lượng dự án dự báo (mưa, gió giật) và các đại lượng dùng làm thông tin đầu vào. Đơn vị và ngưỡng: xem [don_vi_va_nguong.md](don_vi_va_nguong.md).

## 1. Mưa (đầu ra chính)

Mưa là **nước rơi từ mây xuống đất**, đo bằng milimét (mm): độ cao lớp nước nếu không chảy đi và không thấm. **1 mm là 1 lít nước trên 1 m².**

| Khái niệm | Ý nghĩa | Ví dụ minh họa |
|---|---|---|
| Cường độ (mm/giờ) | Mưa mạnh hay nhẹ tại thời đoạn đó | 10 mm/giờ |
| Tích lũy (mm) | Tổng lượng mưa trong một khoảng thời gian | 10 mm/giờ suốt 10 giờ = 100 mm |
| Cửa sổ 24, 48, 72 giờ | Khoảng thời gian dùng để cộng mưa | Mưa 24 giờ tới |

Dự án quan tâm **mưa tích lũy**, vì mưa vừa nhưng kéo dài vẫn có thể nguy hiểm.

**Mưa tại điểm khác mưa của tỉnh.** Trong một tỉnh, nơi mưa rất to, nơi mưa ít. Lấy trung bình cả tỉnh sẽ cho số thấp hơn, lấy ô lớn nhất sẽ cho số cao hơn. Dự án **đã chốt** (2026-12-04): trung bình tỉnh làm nhãn chính, phân vị 90 các ô làm nhãn phụ. Ví dụ: [bao_va_ap_thap.md](bao_va_ap_thap.md), mục 5.

## 2. Gió

Gió là **không khí đang chuyển động**, mô tả bằng tốc độ và hướng.

| Loại | Ý nghĩa | Ví dụ minh họa (số giả) |
|---|---|---|
| Gió trung bình (duy trì) | Tốc độ trung bình trong một khoảng thời gian quy ước | Trong 2 phút, trung bình 60 km/h |
| Gió giật | Gió tăng vọt tức thời, xác định trong khoảng 2 giây | Trong 2 phút đó có lúc vọt lên 85 km/h |
| Gió mạnh nhất của bão | Gió trung bình lớn nhất trong xoáy bão (Việt Nam: trung bình 2 phút) | Dùng để phân cấp bão |
| Gió 10 m | Gió ở độ cao 10 m so với mặt đất | |

**Gió mạnh nhất của bão khác gió tại tỉnh.** Con số phân cấp bão là gió mạnh nhất trong cơn bão. Một tỉnh ở xa nơi đó thường chịu gió yếu hơn.

## 3. Khí áp

Khí áp là **sức ép của không khí**, đo bằng hPa (hay mb).

| Khái niệm | Ý nghĩa |
|---|---|
| Khí áp tâm | Khí áp thấp nhất ở tâm bão; thường càng thấp thì bão càng mạnh |
| Khí áp mực biển | Khí áp quy về mực nước biển để so sánh giữa các nơi |

Ví dụ bão Kajiki 2025: khi mạnh nhất trên biển, khí áp tâm khoảng 950 mb; lúc 19 giờ ngày 25/8 (giờ Việt Nam), sau khi vào đất liền, là 980 mb.

## 4. Ẩm, đất và địa hình

| Khái niệm | Ý nghĩa | Vì sao dự án quan tâm |
|---|---|---|
| Điểm sương | Nhiệt độ mà tại đó không khí bão hòa hơi nước khi bị làm lạnh | Càng cao thì không khí càng nhiều ẩm để tạo mưa |
| Độ ẩm đất | Tỷ lệ thể tích nước trong đất | Đất đã ẩm thấm được ít hơn |
| Độ cao, độ dốc | Hình dạng mặt đất của tỉnh | Núi đẩy không khí ẩm đi lên, thường làm mưa tăng ở sườn đón gió |

Chi tiết về địa hình Việt Nam: [dia_hinh.md](dia_hinh.md).

## 5. Số liệu đến từ đâu

| Loại | Cách có được | Cần cẩn thận |
|---|---|---|
| Quan trắc trạm | Đo trực tiếp tại một điểm | Thưa, không phủ hết mọi nơi |
| Ước lượng vệ tinh (IMERG, cho mưa) | Suy ra từ vệ tinh, phủ rộng | Có sai số, nhất là vùng núi |
| Tái phân tích (ERA5, cho khí quyển và gió) | Mô hình khí tượng kết hợp quan trắc quá khứ | Thường làm phẳng cực trị, gió mạnh bị thấp đi |
| Quỹ đạo tốt nhất (IBTrACS, cho bão) | Vị trí và cường độ bão do các cơ quan phân tích | Mỗi cơ quan cho số khác nhau |

Chi tiết nguồn và tên cột: [../02_du_lieu/nguon_du_lieu.md](../02_du_lieu/nguon_du_lieu.md), [../02_du_lieu/tu_dien_bien.md](../02_du_lieu/tu_dien_bien.md).

## Nguồn

- Gió giật (2 giây) và gió mạnh nhất (2 phút): Điều 5, Quyết định 18/2021/QĐ-TTg.
- Khí áp Kajiki: IBTrACS v04r01, cột `WMO_PRES`.
- Các giải thích về khí áp, điểm sương, độ ẩm đất, địa hình và loại dữ liệu là kiến thức phổ thông, **cần bổ sung nguồn**.

## Lịch sử phiên bản

**Phiên bản hiện tại: 1.2.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng. Sửa nhỏ (câu chữ, bổ sung, đính chính) tăng số sau: 1.0 → 1.1. Đổi quyết định, ngưỡng hoặc cấu trúc tệp tăng số trước: 1.x → 2.0.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 1.2 | 2026-12-04 | Ghi cách lấy mưa của tỉnh đã chốt |
| 1.1 | 2026-12-04 | Thêm link sang tệp địa hình ở mục 4 |
| 1.0 | 2026-12-04 | Bản đầu tiên: mưa, gió, khí áp, ẩm, đất, địa hình, loại số liệu |
