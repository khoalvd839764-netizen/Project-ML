# Địa hình Việt Nam và nguy hiểm do bão

Tệp này quy ước các khái niệm địa hình dùng trong dự án và giải thích địa hình làm nguy hiểm do bão khác nhau giữa các tỉnh ra sao. Mưa và gió là gì: xem [gio_mua_khi_ap.md](gio_mua_khi_ap.md). Mốc mưa, gió: xem [don_vi_va_nguong.md](don_vi_va_nguong.md).

## 1. Địa hình Việt Nam nhìn nhanh

| Đặc điểm | Số liệu |
|---|---|
| Đồi núi | Khoảng 3/4 diện tích đất liền, phần lớn là đồi và núi thấp |
| Đồng bằng | Khoảng 1/4 diện tích đất liền |
| Độ cao | Dưới 1.000 m chiếm khoảng 85%; trên 2.000 m chỉ khoảng 1% |
| Hướng núi chính | Tây Bắc – Đông Nam, xen các dãy hình cánh cung ở Đông Bắc |
| Xu thế | Thấp dần từ núi, cao nguyên phía tây ra đồng bằng và biển |
| Miền Trung | Trường Sơn ở phía tây, đồng bằng ven biển hẹp ở phía đông |
| Bờ biển | Khoảng 3.260 km |

## 2. Quy ước dạng địa hình

Quyết định 18/2021/QĐ-TTg dùng các từ dưới đây khi xếp cấp rủi ro, nhưng Điều 5 (giải thích từ ngữ) **không định nghĩa** chúng. Cột "Cách hiểu" là quy ước mô tả của dự án.

| Dạng | Cách hiểu | Nguy cơ nổi bật khi có bão |
|---|---|---|
| Ven biển | Tỉnh có đường bờ biển | Gió mạnh, nước dâng, sóng lớn |
| Đồng bằng | Đất thấp, bằng phẳng | Ngập lụt, nước thoát chậm |
| Trung du | Vùng đồi chuyển tiếp giữa đồng bằng và núi | Mưa lớn, lũ, sạt lở cục bộ |
| Miền núi | Đất cao, dốc, chia cắt mạnh | Mưa tăng do địa hình, lũ quét, sạt lở đất |

- Một tỉnh có thể thuộc nhiều dạng, ví dụ vừa ven biển vừa có miền núi.
- Ngưỡng độ cao, độ dốc để xếp tỉnh vào từng dạng **chưa chốt**.

**Vùng địa lý** dùng trong Điều 42: Tây Bắc, Việt Bắc, Đông Bắc Bộ, đồng bằng Bắc Bộ, Bắc Trung Bộ, Trung Trung Bộ, Nam Trung Bộ, Tây Nguyên, Nam Bộ.

## 3. Biến địa hình của dự án

Mô hình không dùng nhãn "núi" hay "đồng bằng" mà dùng **số đo**, tính cho từng tỉnh từ bản đồ độ cao Copernicus DEM. Cách tính dưới đây là **đề xuất, chưa chốt và chưa thực hiện**.

| Biến | Định nghĩa | Đơn vị | Ý nghĩa |
|---|---|---|---|
| Độ cao trung bình | Trung bình độ cao so với mực nước biển của mọi ô trong tỉnh | m | Tỉnh cao hay thấp |
| Độ cao tối đa | Độ cao của ô cao nhất trong tỉnh | m | Có núi cao hay không |
| Độ dốc trung bình | Trung bình độ dốc của mọi ô trong tỉnh | độ | Nước chảy nhanh, đất dễ trượt đến mức nào |
| Khoảng cách tới bờ | Khoảng cách ngắn nhất từ tâm tỉnh tới bờ biển | km | Gần hay xa biển |

## 4. Địa hình ảnh hưởng thế nào

| Yếu tố | Cơ chế | Hệ quả | Dự án |
|---|---|---|---|
| Núi chắn gió | Không khí ẩm bị đẩy lên cao, lạnh đi, tạo mưa | Sườn đón gió thường mưa nhiều hơn sườn khuất | Dự báo qua **mưa** |
| Bờ biển | Gió từ biển vào ít bị cản | Gió mạnh hơn ở ven biển; có thể có nước dâng | Dự báo gió giật; không dự báo nước dâng |
| Đi sâu vào đất liền | Ma sát mặt đất và mất nguồn ẩm từ biển làm bão yếu đi | Gió giảm; mưa vẫn có thể lớn | Dự báo mưa, gió giật |
| Độ dốc lớn | Nước dồn nhanh, đất bão hòa dễ trượt | Lũ quét, sạt lở | Không dự báo |
| Vùng trũng, thấp | Nước từ nơi cao dồn về, thoát chậm | Ngập lụt, kể cả khi mưa tại chỗ không quá lớn | Không dự báo |

**Ví dụ dãy Trường Sơn:** nghiên cứu đợt mưa cực đoan tháng 12/2018 ở miền Trung cho thấy dãy núi chắn gió, buộc không khí nâng lên trên đồng bằng ven biển; khi bỏ địa hình khỏi mô hình mô phỏng thì không tái hiện được lượng và phân bố mưa. Đợt mưa này **không do bão**, nên chỉ minh họa cơ chế địa hình.

## 5. Cùng lượng mưa, rủi ro khác nhau theo địa hình

Theo Bảng 4, Phụ lục XII, Quyết định 18/2021/QĐ-TTg (cấp độ rủi ro do mưa lớn). Phạm vi mưa còn phải thỏa điều kiện ở Điều 44.

| Mưa trong 24 giờ | Kéo dài | Đồng bằng, ven biển | Trung du, vùng núi |
|---|---|---|---|
| 100–200 mm | 1–2 ngày | 1 | 1 |
| 100–200 mm | trên 2–4 ngày | 2 | 2 |
| 100–200 mm | trên 4 ngày | 2 | **3** |
| trên 200–400 mm | 1–2 ngày | 2 | 2 |
| trên 200–400 mm | trên 2–4 ngày | 3 | 3 |
| trên 200–400 mm | trên 4 ngày | 3 | **4** |
| trên 400 mm | 1–2 ngày | 3 | 3 |
| trên 400 mm | trên 2–4 ngày | 3 | **4** |
| trên 400 mm | trên 4 ngày | 4 | 4 |

Với gió bão, cấp rủi ro cũng khác theo vùng. Ví dụ theo Điều 42, bão cấp 12–13 trên đất liền Nam Bộ là cấp 5, còn ở các vùng từ Bắc Bộ đến Nam Trung Bộ và Tây Nguyên là cấp 4.

## 6. Vùng xét lũ quét, sạt lở đất

Bảng 6, Phụ lục XII chia một số tỉnh thành bốn khu vực để xét rủi ro lũ quét, sạt lở (cùng với lượng mưa, số ngày mưa trước đó và mức nguy cơ của từng vùng). Tên tỉnh theo thời điểm văn bản ban hành.

| Khu vực | Tỉnh, thành |
|---|---|
| 1 | Lai Châu, Sơn La, Điện Biên, Hòa Bình, Lào Cai, Yên Bái, Hà Giang |
| 2 | Tuyên Quang, Bắc Kạn, Lạng Sơn, Cao Bằng, Thanh Hóa, Nghệ An, Quảng Ngãi |
| 3 | Phú Thọ, Thái Nguyên, Quảng Ninh, Hà Tĩnh, Quảng Bình, Quảng Trị, Thừa Thiên Huế, Đà Nẵng, Quảng Nam, Khánh Hòa, Kon Tum, Gia Lai, Đắk Lắk, Đắk Nông, Lâm Đồng |
| 4 | Vĩnh Phúc, Bắc Giang, Hải Phòng, Bình Định, Phú Yên, Khánh Hòa, Ninh Thuận, Bình Thuận |

Bản văn bản đã đọc ghi Khánh Hòa ở cả khu vực 3 và 4; cần đối chiếu bản chính thức. Dự án **không dự báo** lũ quét, sạt lở.

## 7. Hạn chế

- Số đo trung bình cả tỉnh che mất khác biệt giữa vùng núi và đồng bằng trong cùng tỉnh.
- IMERG có sai số lớn hơn ở vùng núi; ERA5 làm phẳng địa hình nên mưa, gió cục bộ bị mờ đi.
- Hướng sườn đón gió phụ thuộc hướng gió từng thời điểm; bốn biến ở mục 3 chưa mô tả được điều này.

## Nguồn

- Mục 1: [trang Địa lý, Cổng Thông tin điện tử Chính phủ](https://vanban.chinhphu.vn/dia-ly-68387).
- Mục 4, ví dụ Trường Sơn: Wang, C.-C. và Nguyen, D. V. (2023), [NHESS 23, 771–788](https://nhess.copernicus.org/articles/23/771/2023/).
- Mục 2, 5, 6: [Quyết định 18/2021/QĐ-TTg](https://vupc.mae.gov.vn/Data/files/18_2021_QD-TTg.doc), Điều 5, 42, 44 và Phụ lục XII. Chưa xác minh các sửa đổi sau này.
- Cột "Cách hiểu" và "Nguy cơ nổi bật" ở mục 2, các cơ chế ở mục 4 và các hạn chế ở mục 7 là kiến thức phổ thông, **cần bổ sung nguồn**.

## Lịch sử phiên bản

**Phiên bản hiện tại: 1.0.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng. Sửa nhỏ (câu chữ, bổ sung, đính chính) tăng số sau: 1.0 → 1.1. Đổi quyết định, ngưỡng hoặc cấu trúc tệp tăng số trước: 1.x → 2.0.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 1.0 | 2026-12-04 | Bản đầu tiên: quy ước dạng địa hình, biến địa hình, ảnh hưởng tới nguy hiểm do bão |
