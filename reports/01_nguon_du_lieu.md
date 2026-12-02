# Nguồn dữ liệu dự định sử dụng

Đề tài: mức nguy hiểm do bão theo tỉnh ở Việt Nam, xác suất mưa cực đoan 24–72 giờ sau đổ bộ. Xem [00_tong_quan.md](00_tong_quan.md).

Trạng thái: **mới tải mẫu thử vào `data/raw/`** (IBTrACS 3 năm gần nhất, IMERG cho 1 cơn bão). Mọi liên kết và tên tập dữ liệu cần kiểm tra lại trên trang chính thức trước khi tải. Khi tải xong, ghi vào bảng nhật ký tải ở cuối file.

Quy ước: dữ liệu gốc lưu ở `data/raw/<nguồn>/`, không sửa tay. Tài khoản Earth Engine đã xác thực (2026-12-02), project `gen-lang-client-0832930909`, phi thương mại.

## Bảng tổng hợp: dữ liệu dự kiến và kết quả xác thực

Ngày xác thực: 2026-12-02. Mỗi mục đã được kiểm tra bằng cách truy cập nguồn thật (gọi Earth Engine, tải tệp, đọc nội dung), không phải ghi theo trí nhớ. Cột "Có không?": **Có**; **Có, nhưng hạn chế**; **Không có sẵn** (phải tự tính); **Chưa xác thực được**.

| # | Dữ liệu dự kiến | Nguồn | Có không? | Bằng chứng xác thực và hạn chế |
|---|---|---|---|---|
| 1 | Quỹ đạo, cường độ bão (vị trí, gió, khí áp) | IBTrACS (NOAA NCEI) | **Có** | Tệp lưu vực Tây Bắc Thái Bình Dương đầy đủ (từ 1945) dài khoảng 115 MB, truy cập được; bản 3 năm (2023–2025) đã tải |
| 2 | Kích thước bão (bán kính gió 34/50/64 kt, bán kính gió cực đại) | IBTrACS | **Có, nhưng hạn chế** | Trong 410 điểm bão gần Việt Nam (bản 3 năm): bán kính gió 34 kt có ở 30% điểm, 50 kt ở 6%, 64 kt ở 4%; bán kính gió cực đại 65%. **Thưa, khó dùng làm đặc trưng chính** |
| 3 | Tốc độ và hướng di chuyển của bão | IBTrACS | **Có** | Có ở 100% và 98% điểm |
| 4 | Danh sách cơn bão đổ bộ hoặc ảnh hưởng Việt Nam, thời điểm `t0` | Tính từ (1) và ranh giới tỉnh | **Có** (đã đếm sơ bộ) | Từ tệp IBTrACS đầy đủ (4.175 cơn bão, không tính nhánh phụ) và ranh giới Việt Nam: giai đoạn 1998–2025 có **134** cơn bão có tâm đi vào đất liền Việt Nam, trong đó **115** có gió từ 34 kt trở lên (bão nhiệt đới); nếu tính cả tâm bão trong 200 km từ bờ thì 204 (170 từ bão nhiệt đới). Giai đoạn 1980–2025: 255 (210). Số năm có bão vào đất liền: 1998–2025 gần như năm nào cũng có, ít nhất 1 cơn (năm 2002 không có), nhiều nhất 9 cơn (2020, 2025). **Cách đếm còn thô:** chỉ kiểm tra tâm bão có nằm trong đa giác đất liền (đã đơn giản hóa 1,5 km), chưa phân biệt bão vào đất liền khi còn mạnh hay đã yếu, chưa loại bão hình thành trên đất liền |
| 5 | Mưa tích lũy sau `t0` theo tỉnh (nhãn chính) | IMERG V07 (Earth Engine) | **Có** | Phủ từ **1998-01-01** đến 2026-11-30; đã chạy thử bão Kajiki 2025 cho 7 tỉnh |
| 6 | Gió giật theo tỉnh (nhãn phụ) | ERA5 (Earth Engine) | **Có, nhưng hạn chế** | Có băng tần gió giật; phủ 1943 đến 2026-11. Là tái phân tích: gió 10 m chỉ khoảng 40% gió tâm bão ở Kajiki; chưa biết gió giật sai bao nhiêu |
| 7 | Khí quyển tại `t0` (điểm sương, khí áp mực biển, gió 10 m) | ERA5 (Earth Engine) | **Có** | Đã xác nhận các băng tần `dewpoint_temperature_2m`, `mean_sea_level_pressure`, gió 10 m |
| 8 | Độ ẩm đất trước bão | ERA5-Land (Earth Engine) | **Có** | 4 lớp độ sâu; phủ 1950 đến 2026-11 |
| 9 | Địa hình (độ cao, độ dốc) | Copernicus DEM GLO-30 (Earth Engine) | **Có** | 26.076 ô ảnh; chưa tính theo tỉnh |
| 10 | Ranh giới tỉnh | FAO GAUL (Earth Engine) | **Có, hai bản** | Bản 2015: 64 tỉnh cũ (còn "Ha Tay"). Bản **2025: 34 tỉnh, theo sáp nhập 2025** (An Giang, Huế, Hà Nội...). Cần quyết định dùng bản nào |
| 11 | Khoảng cách từ tỉnh tới bờ biển | Đường bờ biển | **Không có sẵn** | Bộ `USGS/GSHHS/GSHHS_h_L1` **không có** trên Earth Engine. Phải tự tính từ ranh giới quốc gia GAUL hoặc mặt nạ nước của WorldCover |
| 12 | Lớp phủ đất | ESA WorldCover v200 (Earth Engine) | **Có** | Truy cập được (1 ảnh toàn cầu); đặc trưng tùy chọn |
| 13 | Số đo mưa tại trạm (đối chiếu IMERG) | NOAA GHCN-Daily | **Có, nhưng hạn chế** | 56 trạm Việt Nam, 50 trạm có mưa ngày; **13 trạm có ít nhất 15 năm (2000–2025) với từ 200 ngày số liệu mỗi năm** (ví dụ Vinh 1978–2025). Hạn chế: mưa theo ngày lịch (không khớp cửa sổ 24/48/72 giờ từ `t0`), thưa (13 trạm so với 34–64 tỉnh) |
| 14 | Số đo gió tại trạm (đối chiếu gió ERA5) | NOAA ISD (kho `pub/data/noaa`) | **Có, nhưng hạn chế** | 101 trạm Việt Nam trong danh sách, 34 trạm hoạt động liên tục 2005–2025 (Vinh, Hà Tĩnh, Đồng Hới, Phú Bài, Đà Nẵng, Nội Bài...). Quan trắc 3 giờ một lần, **gió trung bình, không có gió giật** (cột gió giật trống ở Vinh và Hà Tĩnh). Thử bão Yagi 2024: Bạch Long Vĩ 126 km/h, Nội Bài 55, Phù Liên 47, Nam Định 40. **Dữ liệu 2025 chỉ đến 2025-08-24**, nên không đối chiếu được bão Kajiki. Cách tải qua `global-hourly/.../*.csv` không hoạt động; dùng `pub/data/noaa/<năm>/<mã>-99999-<năm>.gz` |
| 15 | Thiệt hại do bão theo tỉnh | DesInventar Việt Nam | **Có, nhưng mỏng** | Gói xuất `DI_export_vnm.zip` (3,1 MB) tải công khai được (có yêu cầu trích dẫn). Có 4.745 bản ghi mọi thiên tai, trong đó **185 bản ghi "Bão"**, 52 tỉnh, **chỉ các năm 1989 đến 2010** (phần trùng với IMERG là 2001–2010, khoảng 36 ngày khác nhau). Người chết có ở 47% bản ghi, nhà bị phá hủy ở 51%, **diện tích hoa màu không có, tọa độ không có**. Nguồn ghi là CCFSC. Ghi chú dạng "Bão số 5 năm 2001" giúp ghép với cơn bão |
| 16 | Tiêu chuẩn ngưỡng mưa cực đoan, gió giật mạnh | Cơ quan khí tượng | **Chưa xác thực được** | Tìm không thấy bảng ngưỡng chính thức. Bản tin dự báo chỉ nêu cách diễn đạt như "lượng mưa phổ biến 30–100 mm, cục bộ trên 200 mm". Cần tra văn bản quy định hoặc hỏi giảng viên. **Không dùng con số nào cho đến khi có nguồn** |
| 17 | Dự báo quỹ đạo chính thức (cho hướng phát triển) | JTWC, cơ quan khí tượng | **Chưa xác thực được** | Kho ATCF của NHC công khai nhưng chỉ xác nhận cho Đại Tây Dương và Đông Thái Bình Dương; chưa xác nhận JTWC cho Tây Bắc Thái Bình Dương. Không chặn việc hiện tại |

**Đã sửa nhận định cũ:**
- Trước đây ghi "số đo trạm Việt Nam không công khai". **Sai một phần**: số đo gió (NOAA ISD) và mưa ngày (NOAA GHCN-Daily) tại một số trạm có công khai. Dữ liệu quốc gia của cơ quan khí tượng vẫn không công khai.
- Trước đây ghi IMERG chỉ từ 2000. Thực tế trên Earth Engine là từ 1998.
- Trước đây ghi chưa biết bản GAUL 2025. Đã kiểm tra: có, 34 tỉnh.

## 1. Quỹ đạo và cường độ bão

| Nguồn | Lấy gì | Phục vụ gì | Cách lấy | Liên kết | Ghi chú |
|---|---|---|---|---|---|
| IBTrACS v04, lưu vực Tây Bắc Thái Bình Dương (WP) | Vị trí, gió cực đại, khí áp, 6 giờ một điểm, từ 1945 | Đặc trưng bão, dò điểm đổ bộ, xác định cơn bão ảnh hưởng | Tải một file CSV, không cần tài khoản | https://www.ncei.noaa.gov/products/international-best-track-archive | Dự án cũ dùng `.../v04r01/access/csv/ibtracs.WP.list.v04r01.csv`, cần kiểm tra lại đường dẫn. Chỉ cần từ 2000 vì IMERG bắt đầu từ 2000. Gió: các cơ quan ghi khác nhau, cần chọn một nguồn |

## 2. Mưa (nhãn)

| Nguồn | Lấy gì | Phục vụ gì | Cách lấy | Liên kết | Ghi chú |
|---|---|---|---|---|---|
| GPM IMERG V07 | Mưa 30 phút, 0,1°, từ 1998 (theo Earth Engine) | Nhãn: mưa tích lũy 24, 48, 72 giờ từ `t0`, theo tỉnh | Earth Engine `NASA/GPM_L3/IMERG_V07` (đã kiểm tra truy cập) | https://gpm.nasa.gov/data/imerg | Ước lượng vệ tinh, sai số ở vùng núi; cần xem band hiệu chỉnh bằng mưa trạm |
| ERA5 mưa (tùy chọn) | Mưa tái phân tích | Đối chiếu nhãn | Earth Engine | https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels | ERA5 làm phẳng mưa lớn, không dùng làm nhãn chính |

## 3. Khí quyển và đất (đặc trưng)

| Nguồn | Lấy gì | Phục vụ gì | Cách lấy | Liên kết | Ghi chú |
|---|---|---|---|---|---|
| ERA5 hằng giờ | Điểm sương, khí áp mực biển, gió 10 m | Đặc trưng khí quyển tại `t0` | Earth Engine `ECMWF/ERA5/HOURLY` | https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels | Cần kiểm tra danh sách band trên Earth Engine, có thể thiếu một số biến (ví dụ hơi nước tổng cột) |
| ERA5-Land hằng giờ | Độ ẩm đất, nhiệt độ | Độ ẩm đất trước bão | Earth Engine `ECMWF/ERA5_LAND/HOURLY` (đã kiểm tra truy cập) | https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land | |

## 4. Địa hình và ranh giới

| Nguồn | Lấy gì | Phục vụ gì | Cách lấy | Liên kết | Ghi chú |
|---|---|---|---|---|---|
| Copernicus DEM GLO-30 | Độ cao 30 m | Độ cao, độ dốc, khoảng cách tới bờ theo tỉnh | Earth Engine `COPERNICUS/DEM/GLO30` (đã kiểm tra truy cập) | https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_DEM_GLO30 | Tính thống kê theo tỉnh trong Earth Engine để không phải tải ảnh về |
| FAO GAUL 2015 cấp 1 | Ranh giới 64 tỉnh | Gộp theo tỉnh | Earth Engine `FAO/GAUL/2015/level1` (đã kiểm tra: 64 tỉnh Việt Nam) | https://developers.google.com/earth-engine/datasets/catalog/FAO_GAUL_2015_level1 | Rất cũ, còn "Ha Tay" (hợp nhất vào Hà Nội năm 2008) và chưa theo sáp nhập 2025. **Đã kiểm tra bản `FAO/GAUL/2025/level1`: 34 tỉnh Việt Nam theo sáp nhập 2025** (tên có dấu, ví dụ "Huế", "TP. Hồ Chí Minh"). Cần quyết định dùng bản nào |

## 5. Thiệt hại (chỉ cho hướng mở rộng, chưa dùng)

| Nguồn | Lấy gì | Phục vụ gì | Cách lấy | Liên kết | Ghi chú |
|---|---|---|---|---|---|
| DesInventar Việt Nam | Bản ghi thiệt hại | Nhãn thiệt hại thật nếu mở rộng sang thiệt hại | Gói xuất https://www.desinventar.net/DesInventar/download/DI_export_vnm.zip (3,1 MB, đã tải thử) | https://www.desinventar.net/DesInventar/profiletab.jsp?countrycode=vnm | **Đã kiểm tra nội dung:** 185 bản ghi bão, 52 tỉnh, chỉ 1989–2010; xem dòng 15 của bảng tổng hợp. Yêu cầu trích dẫn khi dùng |
| EM-DAT | Thiệt hại cấp quốc gia | Bối cảnh | Cần đăng ký | https://www.emdat.be/ | Mức độ chi tiết thấp, chưa kiểm tra |

## 6. Tài liệu nền (không phải dữ liệu để huấn luyện)

| Nguồn | Dùng để |
|---|---|
| Bản tin của cơ quan khí tượng về các cơn bão điển hình | Phân tích trường hợp, kiểm tra tính hợp lý của kết quả |
| Tài liệu về ảnh hưởng của dãy Trường Sơn tới mưa miền Trung | Giải thích kết quả SHAP |

## Việc cần làm trước khi tải

1. Đã xong: tài khoản Earth Engine.
2. Đọc điều khoản sử dụng của IBTrACS, IMERG, DesInventar.
3. Chọn nguồn gió và định nghĩa điểm đổ bộ.
4. Chọn giai đoạn: IBTrACS và nhãn từ 2000 đến 2025.
5. Với mỗi lần tải ghi: ngày tải, phiên bản, vùng, biến.

## Nhật ký tải

| Nguồn | Ngày tải | Phiên bản | Vùng và biến | Đường dẫn lưu |
|---|---|---|---|---|
| IBTrACS WP, bản `last3years` (mẫu thử) | 2026-12-02 | v04r01 | Toàn lưu vực WP, 2023–2025, 87 cơn bão, 19.988 dòng (mọi lưu vực), 9,5 MB | `data/raw/ibtracs/ibtracs.last3years.list.v04r01.csv` |
| IMERG V07 qua Earth Engine (mẫu thử) | 2026-12-02 | `NASA/GPM_L3/IMERG_V07`, band `precipitation` | Bão Kajiki 2025, `t0` = 2025-08-25 09:00 UTC, mưa tích lũy 24/48/72 giờ, 7 tỉnh (GAUL 2015) | `data/raw/imerg/kajiki_2025_imerg_tinh.csv` (21 dòng) |
| ERA5 hằng giờ qua Earth Engine (mẫu thử gió) | 2026-12-02 | `ECMWF/ERA5/HOURLY` | Bão Kajiki 2025, cửa sổ `t0` − 6 giờ đến `t0` + 24 giờ, gió 10 m và gió giật lớn nhất, 6 tỉnh (GAUL 2015) | `data/raw/era5/kajiki_2025_gio_era5_tinh.csv` (6 dòng) |
