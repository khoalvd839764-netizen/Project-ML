# Cây thư mục `data/`

Tệp này định nghĩa mỗi thư mục trong `data/` chứa gì và các đuôi tệp (mục 6). Số tệp và dung lượng đếm ngày 2026-12-04, sau khi tải xong; ba thư mục dữ liệu bổ sung đếm ngày 2026-12-05. Tệp nào phục vụ việc gì: [vai_tro_tep.md](vai_tro_tep.md). Dòng mẫu: [du_lieu_mau.md](du_lieu_mau.md). Ý nghĩa biến: [tu_dien_bien.md](tu_dien_bien.md). Nguồn và hạn chế: [nguon_du_lieu.md](nguon_du_lieu.md).

## 1. Bốn thư mục cấp một

| Thư mục | Định nghĩa | Hiện có |
|---|---|---|
| `raw/` | Dữ liệu gốc tải từ nguồn, giữ nguyên giá trị và đơn vị gốc | Khoảng 9 GB |
| `interim/` | Kết quả trung gian do mã tạo ra từ `raw/`, chưa phải bảng huấn luyện | Danh sách bão, thời điểm dự báo, tỉnh |
| `processed/` | Bảng mẫu (cơn bão, thời điểm dự báo `t`, tỉnh) dùng để huấn luyện và đánh giá | Có sau khi chạy `scripts/xu_ly/process_data.py` |
| `external/` | Chỗ dành cho dữ liệu ngoài các nguồn đã kê. **Chưa định nghĩa cách dùng** | **Trống** |

## 2. Cây đầy đủ

Ký hiệu: `<...>` là phần thay đổi trong tên tệp.

```text
data/
├── raw/                                   dữ liệu gốc
│   ├── manifest.csv                       danh mục tệp đã tải
│   ├── progress.json                      tiến độ của lượt tải gần nhất
│   ├── ibtracs/                           quỹ đạo và cường độ bão
│   │   ├── ibtracs.WP.list.v04r01.csv
│   │   └── ibtracs.last3years.list.v04r01.csv    bản tải thử, không dùng
│   ├── ranh_gioi/                         ranh giới tỉnh
│   │   ├── gaul2015_vietnam_tinh.geojson          64 tỉnh (bản cũ, để đối chiếu)
│   │   └── gaul2025_vietnam_tinh.geojson          34 tỉnh (bản chính)
│   ├── dem_90m/                           địa hình
│   │   └── dem_N<vĩ độ>E<kinh độ>.npz             128 ô 1° × 1°
│   ├── imerg_luoi/                        mưa theo giờ
│   │   └── <năm 1998–2025>/imerg_<YYYYMMDD>.npz
│   ├── era5_luoi/                         khí quyển và gió theo giờ
│   │   └── <năm 1998–2025>/era5_<YYYYMMDD>.npz
│   ├── era5land_luoi/                     độ ẩm đất
│   │   └── <năm 1998–2025>/era5land_<YYYYMMDD>.npz
│   ├── era5rong_luoi/                     khí quyển mặt đất vùng rộng
│   │   └── <năm 1998–2019>/era5rong_<YYYYMMDD>.npz
│   ├── era5_tren_cao_cds/                 độ ẩm, gió 850 và 700 hPa (đang tải)
│   │   └── <năm>/era5_tren_cao_<YYYYMM>.nc hoặc <YYYY>_<các tháng>_gop.nc
│   ├── gefs_du_bao/                       mưa dự báo GEFS
│   │   └── <năm 2000–2019>/apcp_sfc_<YYYYMMDD>00_c00.grib2 (kèm .idx)
│   ├── ghcn_daily/                        mưa ngày tại trạm
│   │   ├── ghcnd-stations.txt                     danh sách trạm
│   │   └── <mã trạm>.csv.gz
│   ├── isd/                               quan trắc tại trạm (gió, nhiệt độ, khí áp)
│   │   ├── isd-history.csv                        danh sách trạm
│   │   └── <năm 1998–2025>/<USAF>-<WBAN>-<năm>.gz
│   │       (đuôi .404: máy chủ không có tệp đó)
│   ├── imerg/                             mẫu mưa Kajiki theo tỉnh
│   │   └── kajiki_2025_imerg_tinh.csv
│   └── era5/                              mẫu gió Kajiki theo tỉnh
│       └── kajiki_2025_gio_era5_tinh.csv
├── interim/
│   ├── danh_sach_bao.csv                  267 cơn bão và khoảng ngày cần tải
│   ├── moc_du_bao.csv                     2.723 thời điểm dự báo, mã nhóm bão
│   ├── tinh.csv                           34 tỉnh: số ô lưới, tâm
│   ├── dia_hinh_tinh.csv                  34 tỉnh: độ cao, độ dốc, khoảng cách tới bờ
│   └── tien_do_xu_ly.json                 tiến độ lượt xử lý gần nhất
├── processed/
│   ├── bang_mau_1998_2019.csv.gz          bảng mẫu mùa học (thêm bang_mau_thu khi chạy thử)
│   ├── bang_mau_1998_2019_v2.csv.gz       thêm mưa 6 giờ trước t (kèm .json)
│   ├── bang_mau_1998_2019_v3.csv.gz       thêm biến hướng 2 (kèm .json)
│   └── bang_mau_1998_2019.json            số dòng, cấu hình, mã băm, kết quả kiểm tra
└── external/                              trống
```

Mỗi thư mục cấp một còn có tệp rỗng `.gitkeep` (trong `raw/`, `interim/`, `processed/`, `external/`) để git giữ được thư mục.

## 3. Nội dung từng thư mục trong `raw/`

| Thư mục | Chứa gì | Nguồn | Một tệp là | Số tệp | Dung lượng |
|---|---|---|---|---|---|
| `ibtracs/` | Vị trí, gió, khí áp của bão | IBTrACS v04r01 | Cả lưu vực Tây Bắc Thái Bình Dương (bản dùng) | 2 | 119 MB |
| `ranh_gioi/` | Đa giác ranh giới tỉnh | FAO GAUL cấp 1 | Một phiên bản ranh giới | 2 | 37 MB |
| `dem_90m/` | Độ cao trung bình và lớn nhất, ô khoảng 90 m | Copernicus DEM GLO-30 | Một ô 1° × 1°, vùng 8–24°B, 102–110°Đ | 128 | 787 MB |
| `imerg_luoi/` | Mưa trong từng giờ, số ảnh đã cộng; lưới 0,1° | GPM IMERG V07 | Một ngày (UTC) | 2.238 | 556 MB |
| `era5_luoi/` | Gió 10 m, gió giật, điểm sương, khí áp; 24 giờ; lưới 0,25° | ERA5 | Một ngày (UTC) | 2.238 | 2,6 GB |
| `era5land_luoi/` | Độ ẩm đất 4 lớp tại 0, 6, 12, 18 giờ; lưới 0,1° | ERA5-Land | Một ngày (UTC) | 2.238 | 830 MB |
| `era5rong_luoi/` | Gió 10 m, điểm sương, nhiệt độ, khí áp; 4 mốc giờ; lưới 0,25°, 100–120°Đ, 5–35°B | ERA5 | Một ngày (UTC) | 771 | 421 MB |
| `era5_tren_cao_cds/` (đang tải) | Độ ẩm riêng, gió ở 850 và 700 hPa; 4 mốc giờ | ERA5 qua CDS | Một tháng, hoặc nhiều tháng của một năm (`*_gop.nc`, có dư ngày) | 20/136 tháng lúc 01:37 ngày 2026-12-05 | Chưa tổng kết |
| `gefs_du_bao/` | Mưa dự báo tới +48 giờ, bản phát 00 UTC, toàn cầu | NOAA GEFSv12 reforecast | Một ngày phát, 2000–2019 | 626 `.grib2` và 626 `.idx` | 3,4 GB |
| `ghcn_daily/` | Mưa và nhiệt độ theo ngày | NOAA GHCN-Daily | Một trạm Việt Nam | 56 trạm, 1 danh sách | 15 MB |
| `isd/` | Quan trắc theo giờ | NOAA ISD | Một trạm trong một năm | 941 tệp số liệu, 69 tệp `.404`, 1 danh sách | 129 MB |
| `imerg/` | Mưa theo tỉnh của bão Kajiki 2025 | Tạo thử từ IMERG | Một bảng mẫu | 1 | Dưới 10 kB |
| `era5/` | Gió theo tỉnh của bão Kajiki 2025 | Tạo thử từ ERA5 | Một bảng mẫu | 1 | Dưới 10 kB |

- Ba thư mục `*_luoi/` chỉ có các ngày quanh bão (2.238 ngày trong khoảng 7/8/1998 – 6/12/2025), **không** phải chuỗi ngày liên tục.
- `imerg/` và `era5/` khác `imerg_luoi/` và `era5_luoi/`: hai thư mục đầu là bảng mẫu theo tỉnh để đối chiếu, **không** dùng để học.
- Tên `era5/`, `imerg/` đã dùng cho mẫu, nên dữ liệu lưới mới đặt tên có đuôi `_luoi`.

## 4. Mảng trong tệp `.npz`

| Thư mục | Mảng | Kích thước |
|---|---|---|
| `dem_90m/` | `lat`, `lon`, `do_cao_tb_m`, `do_cao_max_m` | Lưới 1200 × 1200 |
| `imerg_luoi/` | `lat`, `lon`, `mua_mm`, `so_anh`, `so_anh_ban_cuoi` | `mua_mm`: (24, 170, 95) |
| `era5_luoi/` | `lat`, `lon`, `gia_tri`, `bien`, `gio_utc` | `gia_tri`: (24, 6, 69, 39) |
| `era5land_luoi/` | `lat`, `lon`, `gia_tri`, `bien`, `gio_utc` | `gia_tri`: (4, 4, 171, 96) |
| `era5rong_luoi/` | `lat`, `lon`, `gia_tri`, `bien`, `gio_utc` | `gia_tri`: (4, 5, 121, 81) |

Ý nghĩa và đơn vị: [tu_dien_bien.md](tu_dien_bien.md), mục 5–8.

## 5. Ai tạo, được sửa không

| Đường dẫn | Tạo bởi | Quy tắc |
|---|---|---|
| `raw/` (trừ các tệp dưới) | `scripts/cao_du_lieu/fetch_raw.py` | Không sửa tay. Chạy lại lệnh thì bỏ qua tệp đã có |
| `raw/era5rong_luoi/`, `raw/era5_tren_cao_cds/`, `raw/gefs_du_bao/` | `fetch_era5_rong.py`, `fetch_cds_tren_cao.py`, `fetch_gefs_du_bao.py` trong `scripts/cao_du_lieu/` | Không sửa tay. Chạy lại lệnh thì bỏ qua tệp đã có |
| `raw/ibtracs/` | Tải sẵn trước khi chạy `fetch_raw.py` | Không sửa tay. Mất tệp `ibtracs.WP...` thì `fetch_raw.py` dừng |
| `raw/imerg/`, `raw/era5/` | `scripts/cao_du_lieu/fetch_imerg_sample.py`, `scripts/cao_du_lieu/fetch_era5_wind_sample.py` | Giữ làm mốc đối chiếu |
| `raw/manifest.csv`, `raw/progress.json` | `scripts/cao_du_lieu/fetch_raw.py` | Tự ghi |
| `interim/danh_sach_bao.csv` | `scripts/cao_du_lieu/fetch_raw.py` | Đã có thì dùng lại; đổi bán kính, giai đoạn hoặc số ngày đệm thì xóa để tạo lại |
| `processed/`, `interim/moc_du_bao.csv`, `interim/tinh.csv` | `scripts/xu_ly/process_data.py` | Tạo lại được từ `raw/`, không sửa tay |

Toàn bộ nội dung `data/` (trừ `.gitkeep`) **không đưa lên git** (xem `.gitignore`). Máy mới phải tải lại hoặc chép từ bản sao lưu.

Bước nào đọc và ghi thư mục nào: [luong_du_lieu.md](../03_kien_truc/luong_du_lieu.md).

## 6. Các đuôi tệp

Đếm ngày 2026-12-04: 7.923 tệp trong `data/`, **chưa gồm** dữ liệu bổ sung (thêm các đuôi `.nc`, `.grib2`, `.idx`).

| Đuôi | Số tệp | Là gì | Ví dụ | Mở bằng |
|---|---|---|---|---|
| `.npz` | 6.842 | Gói nén của NumPy, chứa nhiều mảng số có tên (bên trong là các tệp `.npy`). Dùng cho dữ liệu lưới | `imerg_19980807.npz` | `numpy.load` |
| `.gz` (trạm ISD) | 941 | Văn bản **cột cố định** nén gzip. Không phải CSV: mỗi trường nằm ở vị trí ký tự cố định | `489200-99999-2025.gz` | `zcat`, `gzip.open` |
| `.csv.gz` (trạm GHCN) | 56 | CSV nén gzip, **không có dòng tiêu đề** | `VM000048900.csv.gz` | `zcat`, `pandas.read_csv(..., header=None)` |
| `.404` | 69 | Tệp đánh dấu: máy chủ trả lỗi 404 (không có tệp cần tải). Nội dung chỉ là địa chỉ đã thử, **không có số liệu**. Nhờ nó mà lượt tải sau không thử lại | `489170-99999-2014.gz.404` | `cat` |
| `.csv` | 7 | Bảng văn bản, các cột cách nhau bằng dấu phẩy | `manifest.csv` | `pandas.read_csv`, phần mềm bảng tính |
| `.geojson` | 2 | Văn bản JSON mô tả hình trên bản đồ: mỗi tỉnh một đa giác kèm thuộc tính | `gaul2015_vietnam_tinh.geojson` | `json.load`, phần mềm GIS như QGIS |
| `.json` | 1 | Văn bản dạng khóa và giá trị | `progress.json` | `cat`, `json.load` |
| `.txt` | 1 | Văn bản cột cố định: danh sách trạm | `ghcnd-stations.txt` | Trình soạn thảo văn bản |
| `.nc` | Đang tải | NetCDF, mảng nhiều chiều (ERA5 trên cao) | `era5_tren_cao_199808.nc` | Cần thư viện đọc NetCDF, `.venv` chưa có |
| `.grib2` | 626 | Định dạng lưới khí tượng nhị phân (mưa dự báo GEFS) | `apcp_sfc_2000052900_c00.grib2` | Cần thư viện đọc GRIB2, `.venv` chưa có |
| `.idx` | 626 | Văn bản mục lục các bản tin trong tệp `.grib2` | `apcp_sfc_2000052900_c00.grib2.idx` | `cat` |
| `.gitkeep` | 4 | Tệp rỗng để git giữ thư mục. Không phải dữ liệu | `data/raw/.gitkeep` | |

Đuôi có thể gặp khi đang tải: `.part` là tệp đang ghi dở, `scripts/cao_du_lieu/fetch_raw.py` đổi sang tên thật khi ghi xong. Có thể thấy khi lượt tải CDS đang chạy.

Lưu ý khi đọc:

- `.404` không phải dữ liệu: mã đọc `isd/` chỉ nên lấy tệp có đuôi đúng là `.gz`.
- Tệp `.csv.gz` và `.gz` không cần giải nén ra đĩa; giữ nguyên để mã kiểm tra trong `manifest.csv` còn khớp.
- Cách đọc từng cột: [tu_dien_bien.md](tu_dien_bien.md), mục 1 và 9–10.

Ví dụ xem trong một tệp `.npz`, chạy từ thư mục gốc:

```bash
.venv/bin/python -c "import numpy as np; z = np.load('data/raw/imerg_luoi/1998/imerg_19980807.npz'); print({k: z[k].shape for k in z.files})"
```

## Lịch sử phiên bản

**Phiên bản hiện tại: 1.8.**

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 1.8 | 2026-12-05 | Thêm bảng v2 và v3 trong processed/ |
| 1.7 | 2026-12-05 | Ba thư mục dữ liệu bổ sung: số tệp thật, trạng thái tải, đuôi tệp mới |
| 1.6 | 2026-12-05 | Thêm ba thư mục dữ liệu bổ sung (chưa tải) |
| 1.5 | 2026-12-04 | Bỏ đảo xa phía nam khỏi phép đo (số mẫu mới) và đưa địa hình, ERA5, độ ẩm đất vào bảng mẫu |
| 1.4 | 2026-12-04 | Đổi đường dẫn script sang `scripts/cao_du_lieu/` và `scripts/xu_ly/` |
| 1.3 | 2026-12-04 | Thêm tệp do scripts/process_data.py tạo ra |
| 1.2 | 2026-12-04 | Ghi bản ranh giới chính là 34 tỉnh |
| 1.1 | 2026-12-04 | Thêm mục các đuôi tệp |
| 1.0 | 2026-12-04 | Bản đầu tiên: định nghĩa cây thư mục `data/` |
