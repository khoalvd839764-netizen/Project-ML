# Nguồn dữ liệu và vai trò của từng tệp

Tệp này trả lời: dữ liệu lấy ở đâu, mỗi tệp đóng góp gì cho dự án, tin được đến đâu. Ý nghĩa từng cột: [tu_dien_bien.md](tu_dien_bien.md). Dòng mẫu: [du_lieu_mau.md](du_lieu_mau.md). Chia train, test: [chia_tap.md](chia_tap.md).

Quy ước: dữ liệu gốc lưu ở `data/raw/<nguồn>/`, không sửa tay, không đưa lên git. Giờ lưu theo UTC.

## 1. Mỗi tệp đóng góp gì

Xem [vai_tro_tep.md](vai_tro_tep.md): bảng tra nhanh, sơ đồ ghép và ví dụ một dòng.

## 2. Chi tiết từng nguồn

| Nguồn | Mã hoặc địa chỉ | Độ phân giải | Phạm vi tải | Hạn chế |
|---|---|---|---|---|
| IBTrACS v04r01, lưu vực Tây Bắc Thái Bình Dương | [trang IBTrACS](https://www.ncei.noaa.gov/products/international-best-track-archive) | Chủ yếu 3 giờ một điểm | Cả tệp, mùa 1884–2026 | Mỗi cơ quan cho số khác nhau; bán kính gió thưa |
| GPM IMERG V07 | Earth Engine `NASA/GPM_L3/IMERG_V07` ([giới thiệu](https://gpm.nasa.gov/data/imerg)) | 0,1°, 30 phút (lưu cộng theo giờ) | Từ 1998-01-01 trên Earth Engine | Ước lượng vệ tinh, sai số ở vùng núi. Bản cuối đến 2025-09-30, sau đó là bản tạm (truy vấn 2026-12-04). Trước giữa 2000 dùng vệ tinh thế hệ trước |
| ERA5 hằng giờ | Earth Engine `ECMWF/ERA5/HOURLY` ([giới thiệu](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels)) | 0,25°, 1 giờ | Đến 2026-11-28 trên Earth Engine | Tái phân tích, làm phẳng cực trị. Ở Kajiki, gió 10 m chỉ khoảng 40% gió tâm bão |
| ERA5-Land hằng giờ | Earth Engine `ECMWF/ERA5_LAND/HOURLY` ([giới thiệu](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land)) | 0,1°, tải 4 mốc mỗi ngày | Đến 2026-11-27 trên Earth Engine | Không có số liệu trên biển |
| Copernicus DEM GLO-30 | Earth Engine `COPERNICUS/DEM/GLO30_2024_1` | Gốc 30 m, lưu khoảng 90 m | 8–24°B, 102–110°Đ | Là mô hình bề mặt, có thể gồm cả cây và công trình |
| FAO GAUL cấp 1 | Earth Engine `FAO/GAUL/2025/level1`, `FAO/GAUL/2015/level1` | Đa giác | Việt Nam: 34 tỉnh (2025), 64 tỉnh (2015) | Bản 2015 đã bị Earth Engine đánh dấu ngừng dùng, còn tỉnh cũ như Hà Tây |
| NOAA GHCN-Daily | `https://www.ncei.noaa.gov/pub/data/ghcn/daily/` | Ngày | 56 trạm Việt Nam | Ngày theo lịch, không khớp cửa sổ tính từ `t`; thưa. Ngày 2026-12-02 đếm được 13 trạm có từ 15 năm số liệu mưa trong 2000–2025 |
| NOAA ISD | `https://www.ncei.noaa.gov/pub/data/noaa/` | Thường 3 giờ | Trạm Việt Nam, 1998–2025 | Gió trung bình, ngày 2026-12-02 thấy cột gió giật trống ở trạm đã thử; số liệu 2025 của trạm đã thử chỉ đến 24/8 |

**Điều khoản sử dụng và yêu cầu trích dẫn của các nguồn: chưa đọc**, phải làm trước khi công bố. Tài khoản Earth Engine đang dùng ở chế độ phi thương mại.

## 3. Phạm vi tải

| Mục | Giá trị |
|---|---|
| Giai đoạn bão | 1998–2025 |
| Chọn bão | Tâm từng cách đất liền Việt Nam dưới 500 km: 267 cơn (dưới 200 km: 218 cơn; có điểm quỹ đạo nằm trong đất liền: 133 cơn) |
| Ngày tải | Từ 3 ngày trước đến 3 ngày sau khi bão ở trong bán kính: 2.238 ngày |
| Khung lưới | Khoảng 7–24°B, 101,5–111°Đ |

**Thời điểm dự báo (đã chốt 2026-12-04):** các mốc 6 giờ mà tâm bão cách đất liền Việt Nam dưới 500 km ([định nghĩa](../04_bai_toan_va_mo_hinh/input_output.md#3-thời-điểm-dự-báo-và-cơn-bão-được-xét)), bán kính trùng với bán kính đã tải; 265 trong 267 cơn đã tải có thời điểm dự báo (phép đo mẫu bỏ thêm đảo xa phía nam). Các thời điểm này, cùng 24 giờ trước và 72 giờ sau, nằm trong khoảng ngày tải ở trên.

Các số đếm trên tính từ `interim/danh_sach_bao.csv` và đỉnh ranh giới GAUL 2025 đã lấy thưa; số "trong đất liền" chỉ xét các điểm quỹ đạo, chưa nội suy giữa hai điểm. Chạy lại bằng `scripts/cao_du_lieu/fetch_raw.py` cho danh sách bão; các số khác mới tính bằng đoạn mã tạm, chưa đưa vào `scripts/`.

## 4. Chưa tải

| Dữ liệu | Tình trạng |
|---|---|
| DesInventar Việt Nam (thiệt hại) | Chỉ cho hướng mở rộng. Ngày 2026-12-02 xem gói xuất: 185 bản ghi bão, 52 tỉnh, 1989–2010 |
| EM-DAT | Cần đăng ký, chưa kiểm tra |
| ESA WorldCover (lớp phủ đất) | Đặc trưng tùy chọn |
| Dự báo quỹ đạo chính thức (JTWC) | Chưa xác thực được nguồn lưu trữ cho Tây Bắc Thái Bình Dương |
| Khoảng cách tới bờ | Không có sẵn, tự tính từ ranh giới |

Định nghĩa mưa to, mưa rất to và mốc của dự án: [don_vi_va_nguong.md](../00_khai_niem_thoi_tiet/don_vi_va_nguong.md). Ngưỡng `R*`, `G*` **chưa chốt**.

## 5. Chưa chốt

- Nguồn gió bão: đề xuất `CMA_WIND`.
- `R*` chính thức và `G*`.

**Đã chốt (2026-12-04):** vùng 500 km, bản 34 tỉnh (GAUL 2025) làm bản chính, mưa của tỉnh lấy trung bình (phụ: phân vị 90), giữ mọi cường độ. Chi tiết: [input_output.md](../04_bai_toan_va_mo_hinh/input_output.md#3-thời-điểm-dự-báo-và-cơn-bão-được-xét).

## Nhật ký tải

Chi tiết từng tệp (thời điểm, dung lượng, mã kiểm tra) ghi tự động vào `data/raw/manifest.csv`.

| Ngày | Nội dung | Trạng thái |
|---|---|---|
| 2026-12-02 | IBTrACS bản 3 năm: 19.987 dòng, 6 lưu vực, mùa 2023–2026 | Xong |
| 2026-12-02 | IBTrACS lưu vực Tây Bắc Thái Bình Dương đầy đủ: 249.317 dòng, khoảng 115 MB | Xong (ngày suy từ thời gian sửa tệp) |
| 2026-12-02 | IMERG mẫu: Kajiki 2025, mưa 24, 48, 72 giờ, 7 tỉnh (GAUL 2015) | Xong |
| 2026-12-02 | ERA5 mẫu: Kajiki 2025, gió 10 m và gió giật, 6 tỉnh (GAUL 2015) | Xong |
| 2026-12-04 | `scripts/fetch_raw.py`: ranh giới hai bản | Xong |
| 2026-12-04 | Chạy thử 4 ngày (25–28/8/2025) IMERG, ERA5, ERA5-Land. Mưa 24 giờ gộp từ lưới khớp mẫu theo trung bình tỉnh ở 7 tỉnh; ô lớn nhất lệch ở một số tỉnh vì cách chọn ô (Quảng Trị 18,7 và 9,4 mm) | Xong |
| 2026-12-04 | Địa hình 94/128 ô; mưa, gió, độ ẩm đất hàng loạt và phần lớn trạm chưa tải | Tạm dừng, sau đó tải tiếp |
| 2026-12-04 | `scripts/fetch_raw.py` tải toàn bộ, xong lúc 17:19 giờ Việt Nam: 7.908/7.908 việc, 0 lỗi. Địa hình 128/128 ô; IMERG, ERA5, ERA5-Land mỗi nguồn 2.238 ngày; trạm 1.066 việc, trong đó 69 tệp ISD máy chủ không có (`.404`) | Xong |
| 2026-12-04 | Kiểm tra sau tải: dung lượng và mã kiểm tra khớp `manifest.csv`; mọi giờ IMERG đủ 2 ảnh; 41 ngày (2025-10-01 đến 2025-12-06) có ảnh bản tạm. Kiểm bằng đoạn mã tạm, chưa đưa vào `scripts/` | Xong |

## Lịch sử phiên bản

**Phiên bản hiện tại: 3.2.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 3.2 | 2026-12-04 | Bỏ đảo xa phía nam khỏi phép đo (số mẫu mới) và đưa địa hình, ERA5, độ ẩm đất vào bảng mẫu |
| 3.1 | 2026-12-04 | Đổi đường dẫn script sang `scripts/cao_du_lieu/` và `scripts/xu_ly/` |
| 3.0 | 2026-12-04 | Theo vùng 500 km và các quyết định vòng 0 |
| 2.1 | 2026-12-04 | Ghi nhật ký tải xong toàn bộ và kiểm tra sau tải |
| 2.0 | 2026-12-04 | Chốt thời điểm dự báo theo vùng 200 km, bỏ mục còn mở về `t0` |
| 1.1 | 2026-12-04 | Chuyển phần vai trò từng tệp sang `vai_tro_tep.md` |
| 1.0 | 2026-12-04 | Bản đầu tiên: vai trò từng tệp, chi tiết nguồn, phạm vi tải, nhật ký tải |
