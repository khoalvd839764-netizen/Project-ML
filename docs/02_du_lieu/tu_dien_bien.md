# Từ điển biến

Giải thích các biến trong tệp dữ liệu thô. Nguồn và vai trò: [nguon_du_lieu.md](nguon_du_lieu.md). Dòng mẫu: [du_lieu_mau.md](du_lieu_mau.md). Khái niệm thời tiết: [thư mục 00](../00_khai_niem_thoi_tiet/README.md).

## 1. Quy ước đọc tệp

- Giờ là **UTC**; giờ Việt Nam = UTC + 7.
- IBTrACS: dòng thứ hai là dòng đơn vị, phải bỏ. Ô trống ghi bằng một dấu cách. Mã lưu vực `NA` (Bắc Đại Tây Dương) bị pandas hiểu thành giá trị thiếu nếu không đặt `keep_default_na=False`.
- Tệp lưới `.npz`: đọc bằng `numpy.load`. Ô thiếu là `-9999`, phải loại trước khi tính. `lat` xếp từ bắc xuống nam.
- Đơn vị trong tệp thô là đơn vị gốc. Quy đổi: [don_vi_va_nguong.md](../00_khai_niem_thoi_tiet/don_vi_va_nguong.md#1-đơn-vị-và-quy-đổi).

## 2. IBTrACS (`raw/ibtracs/*.csv`)

Tệp có 174 cột; dưới đây chỉ là cột dự án xem xét. Cột "Có số liệu": tỷ lệ dòng không trống, tính trên 7.538 điểm trong khung 8–23,5°B, 102–118°Đ của 267 cơn bão đã chọn.

| Cột | Đơn vị | Ý nghĩa | Có số liệu | Dự kiến dùng |
|---|---|---|---|---|
| `SID` | | Mã duy nhất của cơn bão | | Khóa ghép, khóa chia tập |
| `SEASON` | năm | Mùa bão | | Chia tập |
| `NAME` | | Tên quốc tế | | Hiển thị |
| `BASIN` | | Lưu vực | | Không |
| `TRACK_TYPE` | | `main` là quỹ đạo chính, `spur-*` là nhánh phụ, `PROVISIONAL` là tạm | | Bỏ nhánh phụ |
| `ISO_TIME` | UTC | Thời điểm của điểm quỹ đạo | | Khóa thời gian |
| `NATURE` | | Loại hệ thống (ví dụ nhiệt đới, ngoại nhiệt đới) | 100% | Lọc |
| `LAT`, `LON` | độ | Vị trí tâm | 100% | Khoảng cách tới tỉnh |
| `CMA_LAT`, `CMA_LON` | độ | Vị trí tâm theo CMA (Trung Quốc) | 87% | Phương án thay thế |
| `CMA_WIND` | kt | Gió mạnh nhất gần tâm, trung bình 2 phút | 87% | Đặc trưng, **đề xuất** làm nguồn gió |
| `CMA_PRES` | mb | Khí áp tâm theo CMA | 87% | Đặc trưng |
| `CMA_CAT` | mã | Cấp bão theo CMA | 87% | Mô tả |
| `USA_WIND` | kt | Gió trung bình 1 phút (cơ quan Mỹ) | 86% | Đối chiếu |
| `TOKYO_WIND` | kt | Gió trung bình 10 phút (Tokyo) | 47% | Đối chiếu |
| `WMO_WIND`, `WMO_PRES` | kt, mb | Theo cơ quan WMO phụ trách, không quy đổi cùng khoảng trung bình | 23%, 36% | Không |
| `USA_RMW` | hải lý | Bán kính gió cực đại | 67% | Chưa quyết, còn thiếu nhiều |
| `STORM_SPEED` | kt | Tốc độ di chuyển | 100% | Đối chiếu, xem ghi chú dưới bảng |
| `STORM_DIR` | độ | Hướng di chuyển, theo chiều kim đồng hồ từ bắc | 100% | Đối chiếu, xem ghi chú dưới bảng |
| `DIST2LAND` | km | Khoảng cách tới đất liền (mọi nước); 0 là trên đất | 100% | Mô tả. Vùng 500 km đo tới đất liền Việt Nam, không dùng cột này |
| `LANDFALL` | km | Khoảng cách tới đất liền nhỏ nhất đến điểm kế tiếp | 98% | **Không dùng làm đặc trưng**: chứa thông tin sau `t` |

Chưa kiểm tra `STORM_SPEED`, `STORM_DIR` có dùng điểm sau `t` hay không. **Đề xuất** tự tính hướng và tốc độ từ vị trí tại `t` − 6 giờ và `t`, hướng đổi thành sin và cos.

## 3. Danh sách bão (`interim/danh_sach_bao.csv`)

| Cột | Ý nghĩa |
|---|---|
| `SID`, `NAME`, `SEASON` | Như IBTrACS |
| `vao`, `ra` | Điểm đầu và cuối nằm trong bán kính 500 km (UTC). Dùng thông tin cả quỹ đạo, không làm đặc trưng |
| `km_gan_nhat` | Khoảng cách gần nhất từ tâm bão tới đất liền Việt Nam (km). Dùng để lọc mẫu, không làm đặc trưng |
| `tu_ngay`, `den_ngay` | Khoảng ngày tải dữ liệu lưới |

## 4. Ranh giới tỉnh (`raw/ranh_gioi/*.geojson`)

| Thuộc tính | Bản | Ý nghĩa |
|---|---|---|
| `GAUL1_CODE`, `GAUL1_NAME` | 2025 | Mã và tên tỉnh |
| `ISO3_CODE` | 2025 | Mã nước (`VNM`) |
| `ADM1_CODE`, `ADM1_NAME` | 2015 | Mã và tên tỉnh (không dấu) |
| `ADM0_NAME` | 2015 | Tên nước |
| `geometry` | cả hai | Đa giác ranh giới, tọa độ (kinh độ, vĩ độ) |

## 5. Địa hình (`raw/dem_90m/*.npz`)

| Mảng | Đơn vị | Ý nghĩa |
|---|---|---|
| `lat`, `lon` | độ | Tâm ô |
| `do_cao_tb_m` | m | Trung bình các điểm 30 m trong ô khoảng 90 m |
| `do_cao_max_m` | m | Điểm 30 m cao nhất trong ô |

## 6. Mưa (`raw/imerg_luoi/**.npz`)

| Mảng | Kích thước | Đơn vị | Ý nghĩa |
|---|---|---|---|
| `mua_mm` | (24, 170, 95) | mm | Mưa trong giờ; chỉ số `h` là khoảng từ `h` đến `h+1` giờ |
| `so_anh` | (24,) | ảnh | Số ảnh 30 phút đã cộng; đủ là 2. Nếu là 1 thì mưa giờ đó bị thiếu một nửa |
| `so_anh_ban_cuoi` | (24,) | ảnh | Số ảnh thuộc bản cuối; nhỏ hơn `so_anh` là có bản tạm |
| `lat`, `lon` | (170,), (95,) | độ | Tâm ô |

## 7. Khí quyển và gió (`raw/era5_luoi/**.npz`)

`gia_tri` cỡ (24 giờ, 6 biến, 69, 39); `bien` ghi tên biến, `gio_utc` ghi giờ.

| Biến | Đơn vị gốc | Ý nghĩa | Dùng làm |
|---|---|---|---|
| `u_component_of_wind_10m` | m/s | Thành phần gió 10 m hướng đông (dương là thổi về đông) | Đặc trưng |
| `v_component_of_wind_10m` | m/s | Thành phần gió 10 m hướng bắc | Đặc trưng; tốc độ = căn(u² + v²) |
| `instantaneous_10m_wind_gust` | m/s | Gió giật tại đúng thời điểm | So sánh khi chọn biến nhãn |
| `wind_gust_since_previous_post_processing_10m` | m/s | Gió giật lớn nhất trong giờ **trước đó** | Nhãn phụ (đề xuất) |
| `dewpoint_temperature_2m` | K | Điểm sương ở 2 m, phản ánh độ ẩm không khí | Đặc trưng |
| `mean_sea_level_pressure` | Pa | Khí áp quy về mực biển | Đặc trưng |

Định nghĩa gió giật của ERA5 (khoảng lấy trung bình) **chưa đối chiếu** với mốc 2 giây của Việt Nam.

## 8. Độ ẩm đất (`raw/era5land_luoi/**.npz`)

`gia_tri` cỡ (4 mốc giờ, 4 lớp, 171, 96); `gio_utc` = 0, 6, 12, 18.

| Biến | Độ sâu (theo mô hình ERA5-Land) | Đơn vị | Ý nghĩa |
|---|---|---|---|
| `volumetric_soil_water_layer_1` | 0–7 cm | m³/m³ | Phần thể tích đất là nước |
| `volumetric_soil_water_layer_2` | 7–28 cm | m³/m³ | |
| `volumetric_soil_water_layer_3` | 28–100 cm | m³/m³ | |
| `volumetric_soil_water_layer_4` | 100–289 cm | m³/m³ | |

## 9. Trạm mưa (`raw/ghcn_daily/`)

Tệp `<mã trạm>.csv.gz` không có tiêu đề, thứ tự cột:

| Cột | Ý nghĩa |
|---|---|
| Mã trạm | Khớp `ghcnd-stations.txt` (vĩ độ, kinh độ, độ cao, tên) |
| Ngày | `YYYYMMDD`, ngày theo lịch của trạm |
| Yếu tố | `PRCP` mưa (0,1 mm); `TMAX`, `TMIN`, `TAVG` nhiệt độ (0,1 °C) |
| Giá trị | Theo đơn vị của yếu tố |
| Cờ đo, cờ chất lượng, cờ nguồn | Cờ chất lượng khác trống nghĩa là giá trị không qua kiểm tra, nên loại |
| Giờ quan trắc | Thường trống |

## 10. Trạm gió (`raw/isd/`)

`isd-history.csv`: `USAF`, `WBAN` (mã trạm), `STATION NAME`, `CTRY`, `LAT`, `LON`, `ELEV(M)`, `BEGIN`, `END`.

Tệp quan trắc là văn bản cột cố định (vị trí tính từ 1):

| Vị trí | Trường | Đơn vị | Giá trị thiếu |
|---|---|---|---|
| 16–23 | Ngày | `YYYYMMDD` | |
| 24–27 | Giờ UTC | `HHMM` | |
| 61–63 | Hướng gió | độ | 999 |
| 66–69 | Tốc độ gió | 0,1 m/s | 9999 |
| 88–92 | Nhiệt độ | 0,1 °C | +9999 |
| 100–104 | Khí áp mực biển | 0,1 hPa | 99999 |

Mỗi trường có cờ chất lượng đi kèm; cần đọc tài liệu ISD trước khi dùng. Tệp đuôi `.404` nghĩa là máy chủ không có tệp đó.

## 11. CSV mẫu Kajiki

| Cột | Đơn vị | Ý nghĩa |
|---|---|---|
| `bao`, `t0_utc` | | Cơn bão, thời điểm đổ bộ dùng khi tạo mẫu |
| `moc_gio` | giờ | Cửa sổ sau `t0` |
| `tinh` | | Tỉnh (GAUL 2015) |
| `so_anh_imerg` | ảnh | Số ảnh 30 phút đã cộng |
| `mua_tb_mm`, `mua_max_mm` | mm | Mưa tích lũy trung bình và lớn nhất trong tỉnh |
| `cua_so_utc` | | Cửa sổ thời gian (tệp gió) |
| `gio_10m_max_kmh` | km/h | Gió 10 m lớn nhất |
| `giat_tuc_thoi_max_kmh`, `giat_tich_luy_max_kmh` | km/h | Lớn nhất của hai biến gió giật |

## 12. Danh mục tệp (`raw/manifest.csv`)

`tep` (đường dẫn), `nguon`, `luc_tai_utc`, `byte`, `sha256` (mã kiểm tra tệp không bị đổi).

## 13. Biến sẽ tính ra (**đề xuất**; đợt 1 đã tạo)

Bão, quan hệ bão và tỉnh, địa hình, khí quyển, đất, mưa và nhãn mưa đã có trong bảng mẫu; tên cột thật và ví dụ: [xu_ly_du_lieu.md](xu_ly_du_lieu.md#33-sau-xử-lý). Nhãn gió **chưa tạo**. Mỗi dòng bảng mẫu là (cơn bão, thời điểm dự báo `t`, tỉnh).

**Đã chốt (2026-12-04):** `t` là các mốc 6 giờ (00, 06, 12, 18 giờ UTC) mà tâm bão cách đất liền Việt Nam dưới 500 km, bảng 34 tỉnh (GAUL 2025). Định nghĩa chuẩn: [input_output.md](../04_bai_toan_va_mo_hinh/input_output.md#3-thời-điểm-dự-báo-và-cơn-bão-được-xét). Danh sách và tên cột dưới đây **chưa chốt**.

| Nhóm | Biến | Tính từ | Thời gian được phép dùng |
|---|---|---|---|
| Khóa | `sid`, `t`, `tinh` | | |
| Bão | Vị trí tâm, `CMA_WIND`, `CMA_PRES` (thiếu thì đánh dấu thiếu), hướng và tốc độ di chuyển | IBTrACS | Tại và trước `t` |
| Diễn biến bão | Gió thay đổi so với 6 giờ trước; số giờ kể từ lần đầu vào vùng 500 km | IBTrACS | Tại và trước `t` |
| Bão và đất liền, tỉnh | Khoảng cách tâm bão tới đất liền Việt Nam; tới tỉnh (mép hay tâm tỉnh **chưa chốt**); hướng tương đối | IBTrACS, GAUL | Tại `t` |
| Địa hình | Độ cao trung bình, tối đa, độ dốc, khoảng cách tới bờ | DEM, GAUL | Cố định |
| Khí quyển | Điểm sương, khí áp, gió 10 m tại tỉnh | ERA5 | Tại `t` |
| Đất | Độ ẩm đất | ERA5-Land | Mốc gần nhất **trước** `t` |
| Mưa đã rơi | Mưa của tỉnh trong 24 giờ trước `t` | IMERG | Các giờ `h` từ `t` − 24 đến `t` − 1 |
| Lịch | Tháng | | |
| Nhãn mưa | Mưa từ `t` đến `t` + 24, 48, 72 giờ: trung bình tỉnh (chính) và phân vị 90 các ô (phụ); vượt `R*` hay không | IMERG | Giờ `h` từ `t` đến hết cửa sổ |
| Nhãn gió | Gió giật lớn nhất trong cùng cửa sổ; vượt `G*` hay không | ERA5 | Giờ `t` + 1 đến hết cửa sổ |

Không dùng khoảng cách tới điểm đổ bộ hay số giờ từ lúc đổ bộ: trước khi bão vào bờ chưa biết hai giá trị này.

## Lịch sử phiên bản

**Phiên bản hiện tại: 3.2.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 3.2 | 2026-12-04 | Bỏ đảo xa phía nam khỏi phép đo (số mẫu mới) và đưa địa hình, ERA5, độ ẩm đất vào bảng mẫu |
| 3.1 | 2026-12-04 | Ghi đợt 1 đã tạo, dẫn sang `xu_ly_du_lieu.md` |
| 3.0 | 2026-12-04 | Theo vùng 500 km, 34 tỉnh; nhãn trung bình và phân vị 90 |
| 2.0 | 2026-12-04 | Thời điểm dự báo theo vùng 200 km thay cho `t0`: sửa biến sẽ tính, mưa đã rơi, mốc độ ẩm đất |
| 1.0 | 2026-12-04 | Bản đầu tiên: biến của mọi tệp thô và biến dự kiến |
