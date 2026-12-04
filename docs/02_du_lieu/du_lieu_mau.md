# Các tệp dữ liệu dùng trong dự án và dòng mẫu

Mỗi mục cho biết tệp chứa gì và vài dòng thật lấy từ tệp đã tải (khoảng 5 dòng). Giờ theo UTC. Nguồn: [nguon_du_lieu.md](nguon_du_lieu.md); ý nghĩa cột: [tu_dien_bien.md](tu_dien_bien.md).

**Trạng thái ngày 2026-12-04:** đã tải đủ theo phạm vi ở [nguon_du_lieu.md](nguon_du_lieu.md#3-phạm-vi-tải); số tệp từng thư mục: [cay_thu_muc.md](cay_thu_muc.md). Các tệp `.npz` là mảng lưới, bảng bên dưới là vài ô được trải ra cho dễ đọc. Ô thiếu ghi `-9999`.

## 1. Quỹ đạo và cường độ bão (IBTrACS)

**Tệp:** `data/raw/ibtracs/ibtracs.WP.list.v04r01.csv`

CSV, 249,317 dòng, 174 cột, mùa bão 1884–2026. Dòng thứ hai của tệp là dòng đơn vị. Mẫu: 5 dòng của bão Kajiki 2025, 10 cột chọn lọc. Đơn vị: gió và tốc độ di chuyển kt, khí áp mb, khoảng cách tới đất liền km. Cùng thư mục có `ibtracs.last3years.list.v04r01.csv` (bản 3 năm gần nhất, cùng cấu trúc).

| SID | NAME | ISO_TIME | LAT | LON | CMA_WIND | CMA_PRES | STORM_SPEED | STORM_DIR | DIST2LAND |
|---|---|---|---|---|---|---|---|---|---|
| 2025233N15126 | KAJIKI | 2025-08-25 00:00:00 | 18.3 | 107.3 | 87.0 | 950.0 | 10.0 | 280.0 | 95 |
| 2025233N15126 | KAJIKI | 2025-08-25 03:00:00 | 18.4 | 106.7 | 87.0 | 950.0 | 10.0 | 280.0 | 46 |
| 2025233N15126 | KAJIKI | 2025-08-25 06:00:00 | 18.4 | 106.3 | 87.0 | 950.0 | 7.0 | 275.0 | 22 |
| 2025233N15126 | KAJIKI | 2025-08-25 09:00:00 | 18.4 | 106.0 | 76.0 | 963.0 | 5.0 | 275.0 | 0 |
| 2025233N15126 | KAJIKI | 2025-08-25 12:00:00 | 18.5 | 105.7 | 64.0 | 975.0 | 6.0 | 280.0 | 0 |

## 2. Danh sách bão cần tải

**Tệp:** `data/interim/danh_sach_bao.csv`

Tạo từ IBTrACS: bão 1998–2025 có tâm cách đất liền Việt Nam dưới 500 km. `vao`, `ra`: lúc đầu và cuối trong bán kính; `tu_ngay`, `den_ngay`: khoảng ngày tải (đệm 3 ngày). Mẫu: 5 dòng đầu.

| SID | NAME | SEASON | vao | ra | km_gan_nhat | tu_ngay | den_ngay |
|---|---|---|---|---|---|---|---|
| 1998217N10130 | PENNY | 1998 | 1998-08-10 12:00:00 | 1998-08-12 00:00:00 | 105.0 | 1998-08-07 | 1998-08-15 |
| 1998233N18115 | UNNAMED | 1998 | 1998-08-22 03:00:00 | 1998-08-23 06:00:00 | 32.0 | 1998-08-19 | 1998-08-26 |
| 1998254N20116 | UNNAMED | 1998 | 1998-09-13 00:00:00 | 1998-09-14 18:00:00 | 1.0 | 1998-09-10 | 1998-09-17 |
| 1998260N16110 | UNNAMED | 1998 | 1998-09-16 18:00:00 | 1998-09-19 18:00:00 | 4.0 | 1998-09-13 | 1998-09-22 |
| 1998275N12113 | UNNAMED | 1998 | 1998-10-02 00:00:00 | 1998-10-06 00:00:00 | 7.0 | 1998-09-29 | 1998-10-09 |

## 3. Ranh giới tỉnh (FAO GAUL)

**Tệp:** `data/raw/ranh_gioi/gaul2025_vietnam_tinh.geojson` và `gaul2015_vietnam_tinh.geojson`

GeoJSON, mỗi đối tượng là một tỉnh gồm thuộc tính và đa giác ranh giới. Mẫu: 5 tỉnh đầu của mỗi bản (không in tọa độ).

Bản 2025: 34 tỉnh.

| GAUL1_CODE | GAUL1_NAME | ISO3_CODE | kiểu hình học |
|---|---|---|---|
| 4210 | An Giang | VNM | MultiPolygon |
| 4217 | Đồng Tháp | VNM | Polygon |
| 4230 | TP. Hồ Chí Minh | VNM | MultiPolygon |
| 4229 | Thái Nguyên | VNM | Polygon |
| 3245 | Nghệ An | VNM | MultiPolygon |

Bản 2015: 64 tỉnh.

| ADM1_CODE | ADM1_NAME | ADM0_NAME | kiểu hình học |
|---|---|---|---|
| 3333 | Binh Dinh | Viet Nam | Polygon |
| 3338 | Cao Bang | Viet Nam | Polygon |
| 3355 | Khanh Hoa | Viet Nam | Polygon |
| 3360 | Lang Son | Viet Nam | Polygon |
| 3370 | Phu Yen | Viet Nam | Polygon |

## 4. Địa hình (Copernicus DEM, ô khoảng 90 m)

**Tệp:** `data/raw/dem_90m/dem_N<vĩ độ>E<kinh độ>.npz`

Mỗi tệp phủ 1° × 1°, tên là góc tây nam. Mảng `do_cao_tb_m`, `do_cao_max_m` cỡ 1200 × 1200, kèm `lat`, `lon`. Mẫu: 5 ô liền nhau trong `dem_N18E105.npz`.

| lat | lon | do_cao_tb_m | do_cao_max_m |
|---|---|---|---|
| 18.35042 | 105.49958 | 85.6 | 107.5 |
| 18.35042 | 105.50042 | 64.9 | 83.4 |
| 18.35042 | 105.50125 | 62.0 | 77.4 |
| 18.35042 | 105.50208 | 64.8 | 77.4 |
| 18.35042 | 105.50292 | 52.9 | 77.5 |

## 5. Mưa theo giờ (IMERG V07, lưới 0,1°)

**Tệp:** `data/raw/imerg_luoi/<năm>/imerg_YYYYMMDD.npz`

Mỗi tệp 1 ngày. `mua_mm` cỡ 24 giờ × 170 × 95; `so_anh` là số ảnh 30 phút đã cộng mỗi giờ (đủ là 2); `so_anh_ban_cuoi` là số ảnh thuộc bản cuối. Mẫu: ô gần Hà Tĩnh, ngày 25/8/2025, từ 09 giờ UTC.

| gio_utc | lat | lon | mua_mm | so_anh | so_anh_ban_cuoi |
|---|---|---|---|---|---|
| 9 | 18.35 | 105.85 | 8.67 | 2 | 2 |
| 10 | 18.35 | 105.85 | 13.76 | 2 | 2 |
| 11 | 18.35 | 105.85 | 18.8 | 2 | 2 |
| 12 | 18.35 | 105.85 | 23.33 | 2 | 2 |
| 13 | 18.35 | 105.85 | 11.3 | 2 | 2 |

## 6. Gió, điểm sương, khí áp (ERA5, lưới 0,25°)

**Tệp:** `data/raw/era5_luoi/<năm>/era5_YYYYMMDD.npz`

`gia_tri` cỡ 24 giờ × 6 biến × 69 × 39; tên biến ở `bien`. Đơn vị gốc: gió m/s, điểm sương K, khí áp Pa. Mẫu: một ô gần Hà Tĩnh, ngày 25/8/2025.

| gio_utc | u10 | v10 | giat_tuc_thoi | giat_tich_luy | diem_suong | khi_ap_bien |
|---|---|---|---|---|---|---|
| 9 | 11.36 | 3.61 | 22.72 | 23.47 | 296.09 | 98956.06 |
| 10 | 9.23 | 6.51 | 20.48 | 22.72 | 296.07 | 99076.06 |
| 11 | 6.11 | 8.37 | 18.73 | 20.91 | 296.05 | 99161.69 |
| 12 | 2.73 | 8.97 | 17.2 | 18.73 | 296.09 | 99355.44 |
| 13 | -0.35 | 9.64 | 17.9 | 18.24 | 296.16 | 99573.12 |

Tên đầy đủ: `u10` = `u_component_of_wind_10m`, `v10` = `v_component_of_wind_10m`, `giat_tuc_thoi` = `instantaneous_10m_wind_gust`, `giat_tich_luy` = `wind_gust_since_previous_post_processing_10m`, `diem_suong` = `dewpoint_temperature_2m`, `khi_ap_bien` = `mean_sea_level_pressure`.

## 7. Độ ẩm đất (ERA5-Land, lưới 0,1°)

**Tệp:** `data/raw/era5land_luoi/<năm>/era5land_YYYYMMDD.npz`

`gia_tri` cỡ 4 mốc giờ × 4 lớp đất × 171 × 96. Đơn vị m³/m³. Ô trên biển là `-9999`. Mẫu: một ô trên đất liền, đủ 4 mốc trong ngày 25/8/2025.

| gio_utc | lop_1 | lop_2 | lop_3 | lop_4 |
|---|---|---|---|---|
| 0 | 0.43 | 0.43 | 0.413 | 0.394 |
| 6 | 0.43 | 0.43 | 0.423 | 0.395 |
| 12 | 0.427 | 0.429 | 0.428 | 0.395 |
| 18 | 0.428 | 0.429 | 0.429 | 0.397 |

## 8. Mưa ngày tại trạm (NOAA GHCN-Daily)

**Tệp:** `data/raw/ghcn_daily/ghcnd-stations.txt`

Danh sách trạm toàn cầu, cột cố định; Việt Nam có 56 trạm (mã bắt đầu `VM`). Mẫu: 5 trạm Việt Nam đầu.

| ma_tram | lat | lon | do_cao_m | ten |
|---|---|---|---|---|
| VM000048900 | 10.8200 | 106.6700 | 5.0 | TAN SON HOA |
| VMM00048806 | 21.3330 | 103.9000 | 676.0 | SON LA |
| VMM00048808 | 22.6670 | 106.2500 | 243.0 | CAO BANG |
| VMM00048820 | 21.2210 | 105.8070 | 11.9 | NOIBAI INTL |
| VMM00048825 | 20.9670 | 105.7670 | 7.9 | HA DONG |

**Tệp:** `data/raw/ghcn_daily/<mã trạm>.csv.gz`

Không có dòng tiêu đề. `PRCP` (mưa) ghi bằng 0,1 mm; `TMAX`, `TMIN`, `TAVG` bằng 0,1 °C. Mẫu: 5 dòng mưa đầu tiên của `VM000048900` (Tân Sơn Hòa).

| ma_tram | ngay | yeu_to | gia_tri | co_do | co_chat_luong | co_nguon | gio_do |
|---|---|---|---|---|---|---|---|
| VM000048900 | 19510727 | PRCP | 10 |  |  | I |  |
| VM000048900 | 19510731 | PRCP | 71 |  |  | I |  |
| VM000048900 | 19510801 | PRCP | 30 |  |  | I |  |
| VM000048900 | 19510804 | PRCP | 10 |  |  | I |  |
| VM000048900 | 19510809 | PRCP | 30 |  |  | I |  |

## 9. Quan trắc gió tại trạm (NOAA ISD)

**Tệp:** `data/raw/isd/isd-history.csv`

Danh sách trạm toàn cầu; Việt Nam có 101 dòng trạm. Mẫu: 5 dòng đầu của Việt Nam.

| USAF | WBAN | STATION NAME | LAT | LON | BEGIN | END |
|---|---|---|---|---|---|---|
| 488020 | 99999 | SA PA | +22.350 | +103.817 | 19590502 | 20250824 |
| 488030 | 99999 | LAO CAI | +22.500 | +103.967 | 19490502 | 20250824 |
| 488060 | 99999 | SON LA | +21.333 | +103.900 | 19970301 | 20250824 |
| 488080 | 99999 | CAO BANG | +22.667 | +106.250 | 19490502 | 20250824 |
| 488100 | 99999 | BAC CAN | +22.150 | +105.833 | 19590501 | 20250824 |

**Tệp:** `data/raw/isd/<năm>/<USAF>-<WBAN>-<năm>.gz`

Văn bản cột cố định, mỗi dòng một lần quan trắc. Mẫu: 5 dòng đầu của `489200-99999-2025.gz`, đã tách vài trường (gió m/s, nhiệt độ °C, khí áp hPa; để trống nếu thiếu).

| ngay | gio_utc | huong_gio_do | toc_do_gio | nhiet_do | khi_ap_bien |
|---|---|---|---|---|---|
| 20250101 | 0000 | 070 | 3.0 | 26.5 | 1008.1 |
| 20250101 | 0300 | 050 | 3.0 | 27.5 | 1008.9 |
| 20250101 | 0600 | 020 | 3.0 | 28.3 | 1007.9 |
| 20250101 | 0900 | 020 | 4.0 | 27.7 | 1006.6 |
| 20250101 | 1200 | 090 | 3.0 | 27.5 | 1006.8 |

## 10. CSV mẫu Kajiki theo tỉnh (dùng để đối chiếu)

**Tệp:** `data/raw/imerg/kajiki_2025_imerg_tinh.csv`

Mưa tích lũy sau lúc đổ bộ, theo tỉnh (GAUL 2015). Mẫu: 5 dòng đầu.

| bao | t0_utc | moc_gio | tinh | so_anh_imerg | mua_tb_mm | mua_max_mm |
|---|---|---|---|---|---|---|
| KAJIKI_2025 | 2025-08-25 09:00:00 | 24 | Quang Binh | 48 | 78.0 | 166.3 |
| KAJIKI_2025 | 2025-08-25 09:00:00 | 24 | Quang Tri | 48 | 5.9 | 18.7 |
| KAJIKI_2025 | 2025-08-25 09:00:00 | 24 | Ha Noi City | 48 | 83.2 | 101.3 |
| KAJIKI_2025 | 2025-08-25 09:00:00 | 24 | Ha Tinh | 48 | 137.8 | 196.1 |
| KAJIKI_2025 | 2025-08-25 09:00:00 | 24 | Nghe An | 48 | 85.1 | 172.8 |

**Tệp:** `data/raw/era5/kajiki_2025_gio_era5_tinh.csv`

Gió lớn nhất theo tỉnh trong cửa sổ quanh lúc đổ bộ, km/h. Mẫu: 5 dòng đầu.

| bao | cua_so_utc | tinh | gio_10m_max_kmh | giat_tuc_thoi_max_kmh | giat_tich_luy_max_kmh |
|---|---|---|---|---|---|
| KAJIKI_2025 | 2025-08-25T03:00:00 -> 2025-08-26T09:00:00 | Nghe An | 65 | 120 | 120 |
| KAJIKI_2025 | 2025-08-25T03:00:00 -> 2025-08-26T09:00:00 | Ha Tinh | 66 | 115 | 118 |
| KAJIKI_2025 | 2025-08-25T03:00:00 -> 2025-08-26T09:00:00 | Quang Binh | 53 | 98 | 98 |
| KAJIKI_2025 | 2025-08-25T03:00:00 -> 2025-08-26T09:00:00 | Thanh Hoa | 50 | 97 | 96 |
| KAJIKI_2025 | 2025-08-25T03:00:00 -> 2025-08-26T09:00:00 | Quang Tri | 39 | 74 | 76 |

## 11. Danh mục tệp đã tải

**Tệp:** `data/raw/manifest.csv`

Mỗi tệp tải về một dòng. Mẫu: 5 dòng đầu, mã `sha256` rút gọn. Tiến độ tải nằm ở `data/raw/progress.json`.

| tep | nguon | luc_tai_utc | byte | sha256 |
|---|---|---|---|---|
| data/raw/ibtracs/ibtracs.WP.list.v04r01.csv | IBTrACS v04r01 WP (tải 2026-12-02) | 2026-12-04 04:28:44 | 114737486 | 83bf4b39a266… |
| data/raw/ranh_gioi/gaul2025_vietnam_tinh.geojson | FAO/GAUL/2025/level1 | 2026-12-04 04:30:13 | 31431575 | 1843a76c0942… |
| data/raw/ranh_gioi/gaul2015_vietnam_tinh.geojson | FAO/GAUL/2015/level1 | 2026-12-04 04:31:45 | 6491680 | cecab829a3b3… |
| data/raw/imerg_luoi/2025/imerg_20250825.npz | NASA/GPM_L3/IMERG_V07 precipitation | 2026-12-04 04:33:34 | 460635 | 211d9a7bfa6a… |
| data/raw/imerg_luoi/2025/imerg_20250828.npz | NASA/GPM_L3/IMERG_V07 precipitation | 2026-12-04 04:33:37 | 315416 | 40241375bedf… |

## Lịch sử phiên bản

**Phiên bản hiện tại: 1.1.**

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 1.1 | 2026-12-04 | Cập nhật trạng thái: đã tải đủ |
| 1.0 | 2026-12-04 | Bản đầu tiên: danh sách tệp dữ liệu và dòng mẫu |
