# Vấn đề và phân tích

Phân tích ca sai làm trên dự báo kiểm chứng của M3, không huấn luyện lại. Phần giải thích nguyên nhân là **giả thuyết**. Chưa đối chiếu các ca sai với trạm đo mưa. Mã phân tích chạy tạm, chưa lưu trong dự án.

## 1. Danh sách vấn đề

| # | Vấn đề | Số liệu | Mức |
|---|---|---|---|
| V1 | Cảnh báo còn yếu | Mốc 0,2: bắt 35% sự kiện, 33% cảnh báo đúng | Cao |
| V2 | Bỏ sót mưa mới bắt đầu | Mưa 24 giờ trước dưới 5 mm: chỉ bắt 5%; trên 100 mm: bắt 70% | Cao |
| V3 | Bỏ sót ở xa tâm bão | Trên 800 km chỉ bắt 4%; 500–800 km bắt 18% | Vừa |
| V4 | Lệch có hệ thống theo tỉnh | Nghệ An báo gấp 2 lần, Đắk Lắk chỉ 0,52 lần | Cao, dễ sửa |
| V5 | Đoán quá tay ở mức cao | Dự báo 0,49 thì chỉ xảy ra 0,36 | Vừa |
| V6 | Cải thiện dồn vào ít đợt bão | 10 nhóm chiếm 58% phần M3 hơn B2 | Giới hạn dữ liệu |
| V7 | LightGBM nghi quá khớp | Chênh phần học và kiểm chứng vượt 0,15 | Vừa |

"Bắt" nghĩa là sự kiện được xác suất từ 0,2 trở lên.

## 2. Bỏ sót

288 trên 1.076 sự kiện được xác suất dưới 0,05.

| Trung vị hoặc tỷ lệ | Bắt được | Bỏ sót |
|---|---|---|
| Mưa 24 giờ trước | 50 mm | 11 mm |
| Trước đó dưới 5 mm | 2% | 36% |
| Tỉnh cách tâm trên 500 km | 7% | 33% |
| Bão đi về phía tỉnh (1 là đi thẳng tới) | 0,92 | 0,61 |

- LightGBM cho từ 0,1 trở lên ở chỉ 10% số ca bỏ sót này.
- 95 ca ở xa tâm trên 500 km: chỉ 3 ca có tỉnh cách tâm dưới 300 km cùng vượt ngưỡng. Nhiều ca ở Huế, Đà Nẵng, tháng 11. Có thể mưa không trực tiếp do bão. Thử giả thuyết gió đông bắc: bằng chứng yếu.
- Sáu tỉnh Ninh Bình, Hưng Yên, Bắc Ninh, Hải Phòng, Hà Nội, Phú Thọ: 77 sự kiện, chỉ bắt 3%. Nhóm tỉnh này do người phân tích gộp.

## 3. Báo nhầm

214 dòng được xác suất từ 0,4 mà không có sự kiện.

| Thực tế | Tỷ lệ |
|---|---|
| Mưa 50–100 mm | 56% |
| Phân vị 90 của tỉnh vẫn trên 100 mm | 36% |
| Cùng thời điểm có tỉnh khác vượt ngưỡng | 51% |
| Mưa dưới 25 mm | 18% |

Phần lớn là gần đúng: đúng đợt mưa, lệch mức hoặc lệch tỉnh.

## 4. Lệch theo tỉnh

Tổng xác suất dự báo chia cho số sự kiện thật; 1,0 là khớp.

| Tỉnh | Sự kiện | M3 | LightGBM | B4 |
|---|---|---|---|---|
| Đắk Lắk | 44 | 0,52 | 0,91 | 0,90 |
| Hưng Yên | 20 | 0,53 | 0,65 | 1,01 |
| Gia Lai | 55 | 0,65 | 0,82 | 0,98 |
| Huế | 188 | 0,66 | 0,74 | 0,97 |
| Quảng Ninh | 34 | 1,64 | 1,00 | 0,98 |
| Nghệ An | 37 | 2,00 | 0,96 | 0,95 |
| Lâm Đồng | 18 | 2,06 | 1,51 | 0,74 |

**Giả thuyết:** M3 không biết đặc điểm riêng của từng tỉnh; vài biến địa hình cộng tuyến tính không đủ thay. B4 có tần suất tỉnh nên khớp hơn.

## 5. Giả thuyết chưa được ủng hộ

**Bão đổi hướng:** tỷ lệ đổi hướng trên 45° trong 24 giờ sau là 15% ở ca bỏ sót, 14% ở ca báo nhầm, 8% ở ca bắt được, 17% trên toàn bộ. Chỉ có số liệu cho ca bão còn trong vùng sau 24 giờ. Phép này dùng thông tin sau `t` nên chỉ để chẩn đoán, không được làm đặc trưng.
