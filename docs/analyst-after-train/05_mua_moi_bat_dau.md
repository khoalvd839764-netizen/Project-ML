# Mưa mới bắt đầu: vấn đề và thông tin cần thêm

Lập ngày 2026-12-05. Phần cách khắc phục là **giả thuyết, chưa kiểm chứng**. Số liệu là kiểm chứng chéo trên 1998–2019.

## 1. Vấn đề

"Mưa mới bắt đầu" là khi một tỉnh có mưa trung bình 24 giờ trước dưới 5 mm, rồi 24 giờ sau vượt 100 mm. Bão đang trong vùng dự báo (tâm cách đất liền dưới 500 km), không nhất thiết sắp đổ bộ.

```text
 24 giờ trước                 thời điểm dự báo                24 giờ sau
 gần như không mưa  ───────────────┼───────────────  mưa trên 100 mm
```

| Số liệu | Giá trị |
|---|---|
| Sự kiện thuộc loại này | 171 |
| M3 bắt được (mốc 0,2) | 8 sự kiện, khoảng 5% |
| LGB2 bắt được (mốc 0,2) | 19 sự kiện, khoảng 11% |
| M3 khi mưa 24 giờ trước trên 100 mm, để so | khoảng 70% |
| Tỷ lệ xảy ra khi tỉnh đang tạnh | 171 trên 40.064 dòng, khoảng 4 trên 1.000 |

## 2. Vì sao khó

Mô hình dựa nhiều vào mưa đã rơi. Khi tỉnh đang tạnh, manh mối mạnh nhất không còn, chỉ còn vị trí bão, địa hình và khí quyển sát mặt đất. Mô hình không biết khí quyển 24 giờ tới ra sao.

Đây lại là lúc cảnh báo có ích nhất, vì nơi đó chưa thấy mưa.

## 3. Cần thông tin gì

Cần thấy **hơi ẩm đang đi tới**, tức độ ẩm và gió ở xung quanh và trên cao, không chỉ khí áp.

| Hướng | Thông tin | Cần tải thêm |
|---|---|---|
| 2 | Gió, độ ẩm sát mặt đất ở phía ngoài biển | Đã tải lưới vùng rộng, đã kiểm |
| 3 | Chỉ số gió mùa, không khí lạnh | Không |
| 4 | Độ ẩm, gió ở 850 hPa (khoảng 1,5 km) và 700 hPa (khoảng 3 km) | Có, qua Copernicus CDS |
| 5 | Dự báo mô hình số trị cho 24 giờ tới | Có, nhiều; đổi phạm vi đề tài |

"850 hPa" và "700 hPa" là cách gọi **độ cao** theo khí áp. Dữ liệu cần lấy ở đó là độ ẩm và gió; khí áp sát mặt đất dự án đã có.

## 4. Cách làm và mức chấp nhận

Theo [kế hoạch cải thiện tiếp theo](04_ke_hoach_cai_thien_tiep.md): đi từ hướng 2; mức tạm chấp nhận đề xuất cho loại này là bắt từ 20%, trong khi cảnh báo đúng trên toàn bộ không thấp hơn 35%.
