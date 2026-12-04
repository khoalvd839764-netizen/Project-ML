# Tệp dữ liệu nào phục vụ việc gì

Mô hình cần trả lời: **khi bão đang ở một vị trí, tỉnh nào sắp mưa rất to?** Mỗi tệp dưới đây phục vụ một phần của câu hỏi đó. Nguồn và hạn chế: [nguon_du_lieu.md](nguon_du_lieu.md). Ý nghĩa biến: [tu_dien_bien.md](tu_dien_bien.md). Dòng mẫu: [du_lieu_mau.md](du_lieu_mau.md).

Đường dẫn tính từ thư mục `data/`.

## 1. Bảng tra nhanh

| Tệp | Phục vụ việc gì | Vào mô hình với vai trò |
|---|---|---|
| `raw/ibtracs/ibtracs.WP.list.v04r01.csv` | Biết bão ở đâu, mạnh bao nhiêu, đi thế nào; xác định thời điểm dự báo (tâm cách đất liền dưới 500 km) | Đầu vào, khung |
| `interim/danh_sach_bao.csv` | Chọn cơn bão, ngày cần tải, chia train và test | Khung |
| `raw/ranh_gioi/*.geojson` | Biết hình dạng, vị trí từng tỉnh | Khung |
| `raw/dem_90m/*.npz` | Biết tỉnh cao, dốc thế nào | Đầu vào |
| `raw/imerg_luoi/**.npz` | Biết mưa đã rơi và mưa sẽ rơi | **Nhãn chính**, đầu vào |
| `raw/era5_luoi/**.npz` | Biết gió, khí áp, độ ẩm không khí | Đầu vào, **nhãn phụ** |
| `raw/era5land_luoi/**.npz` | Biết đất đã ngậm nước đến đâu | Đầu vào |
| `raw/ghcn_daily/` | Kiểm tra mưa vệ tinh với mưa đo tại trạm | Đối chiếu, không vào mô hình |
| `raw/isd/` | Kiểm tra gió ERA5 với gió đo tại trạm | Đối chiếu, không vào mô hình |
| `raw/imerg/kajiki_2025_imerg_tinh.csv`, `raw/era5/kajiki_2025_gio_era5_tinh.csv` | Kiểm tra cách tải mới có ra đúng số của mẫu cũ | Đối chiếu |
| `raw/manifest.csv` | Ghi mỗi tệp tải từ đâu, lúc nào | Quản lý |
| `raw/progress.json` | Xem tiến độ tải | Quản lý |
| `raw/ibtracs/ibtracs.last3years.list.v04r01.csv` | Bản tải thử | **Không dùng** |

## 2. Theo từng câu hỏi

| Câu hỏi | Tệp trả lời | Biến tạo ra (**đề xuất**) |
|---|---|---|
| Bão thế nào? | IBTrACS | Gió, khí áp, hướng, tốc độ di chuyển |
| Bão cách tỉnh bao xa? | IBTrACS và ranh giới tỉnh | Khoảng cách, hướng tương đối |
| Tỉnh có địa hình thế nào? | DEM và ranh giới tỉnh | Độ cao, độ dốc, khoảng cách tới bờ |
| Không khí và đất đang ra sao? | ERA5, ERA5-Land | Điểm sương, khí áp, gió 10 m, độ ẩm đất |
| Tỉnh đã mưa bao nhiêu? | IMERG, **trước** lúc dự báo | Mưa trong 24 giờ trước lúc dự báo |
| Sau đó có mưa rất to không? | IMERG, **sau** lúc dự báo | Nhãn chính: 24, 48, 72 giờ |
| Sau đó có gió giật mạnh không? | ERA5, **sau** lúc dự báo | Nhãn phụ |
| Số liệu có đáng tin không? | GHCN-Daily, ISD | Không tạo biến |

IMERG và ERA5 vừa làm đầu vào vừa làm nhãn, **chỉ khác thời gian**. Lấy số sau lúc dự báo làm đầu vào là rò rỉ, kết quả sẽ đẹp giả. Giờ nào được dùng: [tu_dien_bien.md](tu_dien_bien.md), mục 13.

## 3. Các tệp ghép với nhau

```
IBTrACS (tâm bão theo giờ) ─┐
Ranh giới tỉnh ─────────────┼─> khoảng cách, hướng bão và tỉnh ─┐
DEM ──> địa hình theo tỉnh ─┘                                   │
ERA5, ERA5-Land (trước và tại lúc dự báo) ──> khí quyển, đất ───┼─> bảng (bão × thời điểm × tỉnh)
IMERG (trước lúc dự báo) ──> mưa đã rơi ────────────────────────┤
IMERG, gió giật ERA5 (sau lúc dự báo) ──> nhãn ─────────────────┘
GHCN-Daily, ISD ──> chỉ để đối chiếu
```

Bảng ghép đã có bão, mưa, địa hình, ERA5, ERA5-Land ([xu_ly_du_lieu.md](xu_ly_du_lieu.md)); nhãn gió chưa tạo.

## 4. Ví dụ một dòng

Bão Kajiki, tỉnh Hà Tĩnh, dự báo lúc 06 giờ UTC (13 giờ Việt Nam) ngày 25/8/2025. Đây là một thời điểm dự báo vì là mốc 6 giờ và tâm bão cách đất liền Việt Nam dưới 500 km.

| Thông tin | Giá trị | Lấy từ |
|---|---|---|
| Tâm bão cách ranh giới tỉnh | khoảng 20 km | IBTrACS, ranh giới bản 2015 |
| Gió bão (`CMA_WIND`) | 87 kt | IBTrACS |
| Mưa 24 giờ trước, địa hình, khí quyển, độ ẩm đất | chưa tính | IMERG, DEM, ERA5, ERA5-Land |
| Đáp án: mưa trung bình tỉnh trong 24 giờ sau đó | khoảng 159 mm | IMERG, ranh giới bản 2015 |

Số mưa tính thử từ lưới đã tải, lấy các ô có tâm nằm trong tỉnh. Khoảng cách và mưa trong bảng tính theo đa giác bản 2015; Hà Tĩnh không sáp nhập năm 2025, nhưng chưa tính lại theo bản 2025 đang dùng. Với mốc 100 mm thì dòng này có nhãn 1. `R*` chính thức **chưa chốt**; cách lấy mưa của tỉnh và ranh giới đã chốt ở [input_output.md](../04_bai_toan_va_mo_hinh/input_output.md).

## Dữ liệu bổ sung (chưa dùng trong mô hình)

| Thư mục trong `data/raw/` | Câu hỏi muốn trả lời | Nhắm vào điểm yếu | Trạng thái 2026-12-05 |
|---|---|---|---|
| `era5rong_luoi/` | Ngoài biển có luồng ẩm đang vào tỉnh không; phía bắc có không khí lạnh không | Tỉnh xa tâm bão; mưa mới bắt đầu | Đã tải, đã kiểm; đã thành biến ở bảng v3 |
| `era5_tren_cao_cds/` | Trên cao ẩm hay khô; gió đưa ẩm đi đâu | Như trên | Đang tải |
| `gefs_du_bao/` | Mô hình số trị dự báo ngày tới mưa bao nhiêu | Mưa mới bắt đầu; chỉ có 2000–2019 | Đã tải, đã kiểm |

Các câu trong cột giữa là **giả thuyết** về ích lợi. Chi tiết nguồn: [nguon_du_lieu.md](nguon_du_lieu.md#dữ-liệu-bổ-sung-cho-vòng-cải-thiện).

## Lịch sử phiên bản

**Phiên bản hiện tại: 3.5.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 3.5 | 2026-12-05 | ERA5 vùng rộng đã thành biến ở bảng v3 |
| 3.4 | 2026-12-05 | Trạng thái tải của dữ liệu bổ sung |
| 3.3 | 2026-12-05 | Thêm vai trò của dữ liệu bổ sung (chưa tải) |
| 3.2 | 2026-12-04 | Bỏ đảo xa phía nam khỏi phép đo (số mẫu mới) và đưa địa hình, ERA5, độ ẩm đất vào bảng mẫu |
| 3.1 | 2026-12-04 | Bảng ghép đợt 1 đã tạo |
| 3.0 | 2026-12-04 | Theo vùng 500 km và ranh giới 34 tỉnh |
| 2.0 | 2026-12-04 | Theo thời điểm dự báo vùng 200 km: sửa mưa đã rơi và ví dụ một dòng |
| 1.0 | 2026-12-04 | Bản đầu tiên: vai trò từng tệp dữ liệu |
