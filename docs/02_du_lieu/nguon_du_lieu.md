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

## Dữ liệu bổ sung cho vòng cải thiện

Phục vụ [kế hoạch cải thiện tiếp theo](../analyst-after-train/04_ke_hoach_cai_thien_tiep.md). ERA5 vùng rộng đã thành biến hướng 2 trong [bảng v3](xu_ly_du_lieu.md#biến-bổ-sung-bảng-v3), **chưa dùng để huấn luyện**; hai nguồn còn lại chưa xử lý. Script nằm trong `scripts/cao_du_lieu/`.

| Hướng | Dữ liệu | Nguồn | Biến | Vùng, mốc giờ | Script |
|---|---|---|---|---|---|
| 2, 3 | ERA5 mặt đất vùng rộng | Earth Engine `ECMWF/ERA5/HOURLY` | Gió u, v 10 m; điểm sương 2 m; nhiệt độ 2 m; khí áp mực biển | 100–120°Đ, 5–35°B, 0,25°; 00, 06, 12, 18 UTC | `fetch_era5_rong.py` |
| 4 | ERA5 trên cao | Copernicus CDS `reanalysis-era5-pressure-levels` | Độ ẩm riêng `q`; gió `u`, `v` ở 850 và 700 hPa | Như trên | `fetch_cds_tren_cao.py` |
| 5 | Mưa dự báo | NOAA GEFSv12 reforecast, kho công khai trên AWS | `apcp_sfc`, thành viên đối chứng, bản phát 00 UTC, tới +48 giờ | Toàn cầu, 0,25° | `fetch_gefs_du_bao.py` |
| 5 (test) | Mưa dự báo vận hành | NOAA GEFS vận hành, kho `noaa-gefs-pds` trên AWS | APCP 6 giờ, thành viên đối chứng, bản phát 00 UTC, tới +48 giờ | GEFSv12 0,25° từ 2020-09-23; trước đó GEFSv11 1° (nội suy về 0,25°) | `fetch_gefs_van_hanh.py` |

### Trạng thái ngày 2026-12-05

| Dữ liệu | Đã tải, mùa học | Dung lượng | Thêm cho mùa test (ước tính) | Dùng được chưa |
|---|---|---|---|---|
| ERA5 vùng rộng | 771/771 ngày, 1998–2019 | 421 MB | 0,14 GB, chưa tải | Được, cho hướng 2 và 3 |
| ERA5 trên cao | Đã tải xong 131 yêu cầu (02:30 giờ Việt Nam) | 408 MB | Chưa tải | **Không dùng**: cùng vấn đề ERA5 tại `t` chứa quan trắc sau `t` ([phân tích](../analyst-after-train/08_ly_do_chuyen_sang_gefs_lgb4.md)) |
| GEFS | 626/626 ngày phát, 2000–2019 | 3,4 GB | GEFS vận hành: 206/206 ngày phát, 0,43 GB, đã tải | **Đã dùng** cho M9 (mô hình chính) và test |

### Kết quả kiểm tra (đoạn mã tạm, chưa đưa vào `scripts/`)

| Dữ liệu | Đã kiểm | Kết quả |
|---|---|---|
| ERA5 vùng rộng, mọi tệp | Danh sách ngày (ngày chứa `t` và `t − 12` giờ); dung lượng và mã kiểm tra với `manifest.csv`; biến, giờ, lưới 121 × 81; ô thiếu; trường hằng, trường lặp | Đạt: không thiếu, không thừa, không ô `-9999` hay NaN |
| ERA5 vùng rộng, mọi tệp | So với `era5_luoi/` ở phần chồng nhau (4 biến chung, 4 mốc giờ, 771 ngày) | Trùng từng giá trị |
| ERA5 vùng rộng | Khoảng giá trị | Gió u, v: −29,7 đến 30,8 m/s; điểm sương 229,7–303,5 K; nhiệt độ 233,3–316,1 K; khí áp mực biển 963–1069 hPa |
| GEFS, mọi tệp | Danh sách ngày phát; dung lượng và mã với `manifest.csv`; từng bản tin GRIB2 trọn vẹn, đúng ngày phát 00 UTC, lưới toàn cầu 1440 × 721; khớp tệp `.idx` | Đạt, 10.021 bản tin, đủ các khung tới +48 giờ |
| GEFS, 81 tệp lấy mẫu | Giải nén giá trị | Không âm; lớn nhất một khung ở 100–120°Đ, 5–35°B là 265,6 mm; khung 3 giờ không vượt khung 6 giờ chứa nó quá 0,1 mm |
| GEFS, 81 tệp lấy mẫu | Mưa 24 giờ trung bình hộp 8–24°B, 102–110°Đ so với IMERG cùng ngày | Trung bình 11,5 và 10,7 mm; tương quan 0,93. Chỉ để kiểm đúng ngày, đúng vùng, **không** phải đánh giá khả năng dự báo theo tỉnh |
| ERA5 trên cao, 4 tệp đã xong | Mã với `manifest.csv`; đủ ngày, giờ; lưới 121 × 81; hai mức; ô thiếu | Đạt. `q` 850 hPa tối đa 0,021 kg/kg; gió trong khoảng −35 đến 28 m/s |

### Cần biết trước khi dùng

- Khí áp mực biển trên 1035 hPa xuất hiện ở 145 ngày, giá trị lớn nhất nằm trên cao nguyên phía tây bắc vùng (khoảng 32°B, 101°Đ). Ở núi cao, khí áp quy về mực biển là số ngoại suy, không nên dùng làm biến.
- ERA5 vùng rộng chỉ có ngày chứa `t` và `t − 12` giờ: 137 trong 2.069 thời điểm không có ngày `t − 24` giờ. Biến biến đổi theo thời gian chỉ nên dùng khoảng 12 giờ.
- Một tệp GEFS (ngày 2013-11-09) có 5 bản tin lặp, giá trị giống hệt.
- Tệp `.idx` của GEFS không ghi vào `manifest.csv`.
- `.venv` **chưa có thư viện đọc NetCDF và GRIB2**. Lần kiểm này đọc NetCDF bằng thư viện có sẵn trong máy và giải nén GRIB2 bằng đoạn mã tạm; muốn xử lý chính thức phải cài thư viện.
- Khi tải theo năm, tệp `*_gop.nc` chứa **dư ngày** (CDS lấy mọi tổ hợp tháng và ngày), nên tải nhiều hơn khoảng 4 lần. Mã xử lý phải đọc được cả hai kiểu tệp và chỉ lấy đúng `t`, `t − 12` giờ.
- CDS cho độ ẩm riêng `q`, còn mã vòng 3 (`UpperAtmosphere`, nhóm M7) đang chờ độ ẩm tương đối: phải sửa trước khi làm hướng 4.
- GEFS reforecast: kiểm ngày 2026-12-05 với tệp ngày 14/9, có ở 2000 và 2019, không có ở 1999 và 2020. Thiếu mùa 1998–1999; mùa test dùng GEFS vận hành thay thế (10 ngày phát trước 2020-09-23 là GEFSv11, lưới 1°).
- Ngày phát GEFS chọn là bản 00 UTC mới nhất đã có tại thời điểm dự báo, giả định phát hành trễ 6 giờ (giả định của dự án, chưa kiểm).
- Không dùng ERA5 sau thời điểm dự báo thay cho dự báo: đó là rò rỉ.
- Dữ liệu gốc mùa 2020–2025 chỉ tải khi dùng `--mua-test`; không xử lý hay xem trước cổng test.
- `fetch_era5_upper.py` cũ lấy trên cao từ Earth Engine, nguồn đó không đủ ngày; thay bằng bản CDS.
- Điều khoản sử dụng của CDS đã được người thực hiện chấp nhận trên trang CDS; yêu cầu trích dẫn của CDS và GEFS **chưa đọc**.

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
| 2026-12-05 | Tải ERA5 vùng rộng (771 ngày) và GEFS (626 ngày phát), kiểm tra sau tải | Xong |
| 2026-12-05 | CDS: lần chạy 01:15 giờ Việt Nam lỗi 403 do chưa chấp nhận điều khoản; chạy lại từ 01:17 theo tháng, sau đó đổi cách gửi yêu cầu (theo năm, rồi nhiều yêu cầu cùng lúc) | Xong lúc 02:30 |
| 2026-12-05 | GEFS vận hành mùa test (206 ngày phát, 0,43 GB, 0 lỗi); giải mã trùng tuyệt đối bộ giải đã kiểm | Xong |

## Lịch sử phiên bản

**Phiên bản hiện tại: 3.6.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 3.6 | 2026-12-05 | GEFS vận hành cho mùa test đã tải; GEFS dùng trong mô hình chính; CDS tải xong nhưng không dùng |
| 3.5 | 2026-12-05 | ERA5 vùng rộng đã đưa vào bảng v3 |
| 3.4 | 2026-12-05 | Dữ liệu bổ sung: ERA5 vùng rộng và GEFS đã tải, đã kiểm; CDS đang tải; ghi giới hạn khi dùng |
| 3.3 | 2026-12-05 | Thêm mục dữ liệu bổ sung cho vòng cải thiện (script đã viết, chưa tải) |
| 3.2 | 2026-12-04 | Bỏ đảo xa phía nam khỏi phép đo (số mẫu mới) và đưa địa hình, ERA5, độ ẩm đất vào bảng mẫu |
| 3.1 | 2026-12-04 | Đổi đường dẫn script sang `scripts/cao_du_lieu/` và `scripts/xu_ly/` |
| 3.0 | 2026-12-04 | Theo vùng 500 km và các quyết định vòng 0 |
| 2.1 | 2026-12-04 | Ghi nhật ký tải xong toàn bộ và kiểm tra sau tải |
| 2.0 | 2026-12-04 | Chốt thời điểm dự báo theo vùng 200 km, bỏ mục còn mở về `t0` |
| 1.1 | 2026-12-04 | Chuyển phần vai trò từng tệp sang `vai_tro_tep.md` |
| 1.0 | 2026-12-04 | Bản đầu tiên: vai trò từng tệp, chi tiết nguồn, phạm vi tải, nhật ký tải |
