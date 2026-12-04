# Xử lý dữ liệu: làm gì, vì sao, ví dụ trước và sau

Tệp này mô tả `scripts/xu_ly/process_data.py`: biến dữ liệu gốc thành bảng mẫu để huấn luyện. Cấu hình: `configs/bao.yaml`. Mã: `src/forecasting/bao/`. Định nghĩa bài toán: [input_output.md](../04_bai_toan_va_mo_hinh/input_output.md). Thư mục chứa gì: [cay_thu_muc.md](cay_thu_muc.md). Cột của tệp gốc: [tu_dien_bien.md](tu_dien_bien.md).

## 1. Vì sao phải xử lý

Dữ liệu gốc **không đưa thẳng vào mô hình được**:

| Dữ liệu gốc | Vấn đề | Xử lý |
|---|---|---|
| IBTrACS là danh sách điểm của mọi cơn bão trong vùng biển | Không biết lúc nào cần dự báo | Lọc ra các thời điểm dự báo |
| Mưa IMERG là lưới ô 0,1°, mỗi tệp một ngày | Bài toán hỏi theo **tỉnh** và theo **cửa sổ 24 giờ tính từ `t`** | Cộng theo giờ, rồi gộp theo tỉnh |
| Ranh giới tỉnh là đa giác | Không biết ô mưa nào thuộc tỉnh nào | Gán ô lưới cho tỉnh |
| Chưa có đáp án | Mô hình cần biết đúng sai để học | Tạo nhãn từ mưa **sau** `t` |

Kết quả là một bảng: **mỗi dòng là một (cơn bão, thời điểm dự báo `t`, tỉnh)**, gồm những gì biết tại `t` và điều xảy ra sau đó.

## 2. Các bước

```mermaid
flowchart TD
    I["IBTrACS<br/>điểm quỹ đạo"] --> B["2. Sinh thời điểm t,<br/>gộp nhóm bão"]
    G["Ranh giới 34 tỉnh"] --> B
    M["IMERG<br/>mưa theo giờ"] --> K["1. Đối chiếu Kajiki"]
    B --> T["3. Tạo bảng mẫu<br/>đặc trưng và nhãn"]
    G --> T
    M --> T
    T --> S["4. Đối chiếu trạm mưa"]
    S --> Q["5. Kiểm tra chất lượng, EDA"]
```

| Bước | Làm gì | Vì sao | Ghi ra |
|---|---|---|---|
| 1. Đối chiếu Kajiki | Tính lại mưa 24 giờ của 7 tỉnh (ranh giới cũ) và so với bảng mẫu đã có. Lệch quá max(5 mm, 15%) thì dừng | Bắt lỗi gộp lưới (lệch giờ, đảo trục) trước khi chạy dài | Không ghi tệp |
| 2. Sinh thời điểm dự báo | Giữ các mốc 00, 06, 12, 18 giờ UTC mà tâm bão cách đất liền Việt Nam dưới 500 km (không tính đảo xa phía đông và phía nam) | Điều kiện biết được ngay tại `t`; mốc 6 giờ là mốc quỹ đạo chính | `data/interim/moc_du_bao.csv`, `tinh.csv` |
| 2. Gộp nhóm bão | Hai cơn có thời điểm dự báo cách nhau không quá 96 giờ thì chung một mã nhóm | Chúng dùng chung đoạn mưa; nếu tách ra hai phần học và kiểm tra thì bị rò rỉ | Cột `nhom` |
| 3. Địa hình | Từ DEM 90 m: độ cao trung bình, tối đa, độ dốc, tỷ lệ diện tích trên 500 m; khoảng cách tới bờ từ mặt nạ biển ERA5-Land | Địa hình quyết định mưa dồn ở đâu; cố định theo tỉnh | `data/interim/dia_hinh_tinh.csv` |
| 3. Khí quyển, đất | ERA5 tại `t`: điểm sương, khí áp, gió 10 m. ERA5-Land ở mốc 6 giờ **trước** `t`: độ ẩm bốn lớp đất | Không khí ẩm và đất no nước ảnh hưởng mưa và hậu quả | Bảng mẫu |
| 3. Đặc trưng bão | Vị trí, gió, khí áp tại `t`; hướng, tốc độ tính từ `t` − 6 giờ và `t` | Chỉ dùng cái đã quan sát được | Bảng mẫu |
| 3. Quan hệ bão và tỉnh | Khoảng cách, hướng từ tâm bão tới từng tỉnh | Tỉnh gần, nằm đúng phía thì nguy cơ khác | Bảng mẫu |
| 3. Mưa đã rơi | Cộng mưa các giờ từ `t` − 24 đến `t` − 1, rồi gộp theo tỉnh | Đang mưa to thì khả năng còn mưa | Bảng mẫu |
| 3. Nhãn | Cộng mưa từ `t` trong 24, 48, 72 giờ; gộp theo tỉnh; so với 100 mm | Đáp án để học và chấm | Bảng mẫu |
| 4. Đối chiếu trạm mưa | So IMERG với trạm GHCN-Daily trên 1998–2019 | Biết nhãn vệ tinh đáng tin đến đâu. Không sửa dữ liệu | Báo cáo |
| 5. Chia phần | Gán 165 nhóm bão vào 5 phần, cả nhóm đi cùng nhau; thêm bốn cách gán khác | Cố định cách chia cho mọi mô hình | `configs/gan_phan.csv` |
| 5. Kiểm tra và EDA | Lược đồ và khoảng hợp lệ, khóa trùng, thiếu tỉnh, giá trị âm, tỷ lệ thiếu, số sự kiện | Chặn bảng hỏng; đủ sự kiện để kết luận không | `results/tables/du_lieu_1998_2019/` |

**Gộp theo tỉnh:** lấy các ô lưới có **tâm nằm trong đa giác tỉnh** (bỏ ô phía đông 110,5°Đ), rồi tính trung bình (nhãn chính), phân vị 90 (nhãn phụ) và ô lớn nhất (giữ để so). Cộng theo thời gian trên từng ô **trước**, gộp theo tỉnh **sau**.

## 3. Ví dụ: một dòng, từ dữ liệu gốc đến bảng mẫu

Số thật. Bão **Doksuri** (2017, thuộc phần học), `t` = 2017-09-14 18:00 UTC (01 giờ ngày 15/9 giờ Việt Nam), tỉnh **Hà Tĩnh**.

### 3.1 Trước xử lý

**Quỹ đạo** (`raw/ibtracs/`, mỗi dòng một điểm, 174 cột, trích vài cột):

| SID | NAME | ISO_TIME | LAT | LON | CMA_WIND | CMA_PRES |
|---|---|---|---|---|---|---|
| 2017253N14130 | DOKSURI | 2017-09-14 12:00:00 | 17.0 | 109.9 | 73 | 965 |
| 2017253N14130 | DOKSURI | 2017-09-14 15:00:00 | 17.2 | 109.3 | 75 | 963 |
| 2017253N14130 | DOKSURI | 2017-09-14 18:00:00 | 17.4 | 108.8 | 77 | 960 |
| 2017253N14130 | DOKSURI | 2017-09-14 21:00:00 | 17.6 | 108.1 | 79 | 958 |

Dòng 21:00 nằm **sau** `t`, không được dùng làm đặc trưng.

**Mưa** (`raw/imerg_luoi/2017/imerg_20170914.npz`): mảng 24 giờ × 170 × 95 ô, không có tên tỉnh. Trích một ô (17,95°B; 106,05°Đ):

| Giờ UTC | Mưa trong giờ (mm) | Số ảnh |
|---|---|---|
| 18 | 10,14 | 2 |
| 19 | 21,97 | 2 |
| 20 | 2,78 | 2 |
| 21 | 6,04 | 2 |

**Ranh giới** (`raw/ranh_gioi/gaul2025_vietnam_tinh.geojson`): đa giác tọa độ của từng tỉnh.

### 3.2 Bước trung gian

Một dòng của `interim/moc_du_bao.csv` (chưa có tỉnh):

| SID | NAME | SEASON | nhom | t | LAT | LON | CMA_WIND | km_ranh_gioi |
|---|---|---|---|---|---|---|---|---|
| 2017253N14130 | DOKSURI | 2017 | 146 | 2017-09-14 18:00:00 | 17.4 | 108.8 | 77 | 143,6 |

Doksuri có 11 thời điểm dự báo, bắt đầu từ 2017-09-13 18:00.

Hà Tĩnh có 53 ô lưới. Mưa cộng 24 giờ từ `t` trên các ô đó:

| Ô (vĩ độ; kinh độ) | Mưa 24 giờ sau `t` (mm) |
|---|---|
| 17,95; 106,05 | 164,0 |
| 18,25; 105,75 | 127,9 |
| 18,45; 105,25 | 116,1 |
| 18,75; 105,75 | 68,9 |
| … (53 ô, trong đó 45 ô trên 100 mm) | |

Gộp lại: trung bình **118,4**, phân vị 90 **142,8**, lớn nhất **164,0** mm.

### 3.3 Sau xử lý

Một dòng của `processed/bang_mau_1998_2019.csv.gz`, 54 cột, viết dọc cho dễ đọc:

| Nhóm | Cột | Giá trị | Ý nghĩa |
|---|---|---|---|
| Khóa | `sid` | 2017253N14130 | Mã cơn bão |
| Khóa | `ten` | DOKSURI | Tên bão |
| Khóa | `mua_bao` | 2017 | Mùa bão |
| Khóa | `nhom` | 146 | Mã nhóm bão, dùng khi chia dữ liệu |
| Khóa | `t` | 2017-09-14 18:00 | Thời điểm dự báo (UTC) |
| Khóa | `tinh` | Hà Tĩnh | Tỉnh |
| Bão | `bao_lat`, `bao_lon` | 17,4; 108,8 | Vị trí tâm (độ) |
| Bão | `cma_gio_kt` | 77 | Gió mạnh nhất theo CMA (kt) |
| Bão | `cma_khi_ap_mb` | 960 | Khí áp tâm (mb) |
| Bão | `thieu_cma` | 0 | 1 nếu thiếu số gió CMA |
| Bão | `toc_do_kmh` | 20,8 | Tốc độ di chuyển, từ `t` − 6 giờ đến `t` |
| Bão | `huong_do` | 291 | Hướng di chuyển, theo chiều kim đồng hồ từ bắc |
| Bão | `huong_sin`, `huong_cos` | −0,93; 0,36 | Hướng đổi thành sin, cos (để 359° và 1° gần nhau) |
| Diễn biến | `gio_doi_6h_kt` | +4 | Gió thay đổi so với 6 giờ trước (77 − 73) |
| Diễn biến | `gio_trong_vung` | 24 | Số giờ từ thời điểm đầu tiên trong vùng 500 km |
| Bão và đất liền | `kc_dat_lien_km` | 143,6 | Tâm bão tới đất liền Việt Nam; 0 nếu đã trên đất liền |
| Lịch | `thang` | 9 | Tháng của `t` (UTC) |
| Bão và tỉnh | `kc_tinh_gan_km` | 256,4 | Tâm bão tới ô gần nhất của tỉnh |
| Bão và tỉnh | `kc_tam_tinh_km` | 338,6 | Tâm bão tới tâm tỉnh |
| Bão và tỉnh | `tinh_phuong_vi_sin`, `_cos` | −0,95; 0,30 | Phương vị từ tâm bão tới tỉnh |
| Bão và tỉnh | `tinh_so_huong_di_sin`, `_cos` | −0,06; 1,00 | Góc giữa phương vị đó và hướng bão đi; cos gần 1 là bão đang đi thẳng về phía tỉnh |
| Khí quyển tại `t` | `kq_diem_suong_c` | 23,5 | Điểm sương trung bình tỉnh (°C) |
| Khí quyển tại `t` | `kq_khi_ap_hpa` | 1003,4 | Khí áp mực biển (hPa) |
| Khí quyển tại `t` | `kq_gio_u_ms`, `_v_ms`, `kq_gio_tb_kmh` | 4,2; −4,5; 22,3 | Thành phần gió đông, bắc (m/s); tốc độ trung bình (km/h) |
| Đất trước `t` | `dat_am_lop1` … `lop4` | 0,46; 0,40; 0,39; 0,46 | Độ ẩm đất bốn lớp (m³/m³), mốc 6 giờ trước `t` |
| Địa hình (cố định) | `dh_cao_tb_m`, `dh_cao_max_m` | 174; 2286 | Độ cao trung bình, cao nhất (m) |
| Địa hình (cố định) | `dh_do_doc_tb_do`, `dh_ty_le_tren_500m` | 9,1; 0,09 | Độ dốc trung bình (độ); tỷ lệ diện tích trên 500 m |
| Địa hình (cố định) | `kc_bo_tb_km`, `kc_bo_min_km` | 34; 8 | Khoảng cách tới bờ trung bình, gần nhất (km), xấp xỉ ở lưới 0,1° |
| **Mưa đã rơi** | `mua_truoc24_tb`, `_p90`, `_max` | 56,7; 84,4; 99,0 | mm, 24 giờ **trước** `t` |
| **Nhãn** | `mua_24h_tb`, `_p90`, `_max` | 118,4; 142,8; 164,0 | mm, 24 giờ **sau** `t` |
| Nhãn | `mua_48h_tb`, `_p90`, `_max` | 138,9; 161,9; 185,7 | mm, 48 giờ sau `t` |
| Nhãn | `mua_72h_tb`, `_p90`, `_max` | 141,2; 163,3; 191,9 | mm, 72 giờ sau `t` |
| **Nhãn 0/1** | `nhan_tb_24h` | 1 | Trung bình tỉnh 24 giờ trên 100 mm |
| Nhãn 0/1 | `nhan_p90_24h` | 1 | Phân vị 90 trong 24 giờ trên 100 mm |

**Khi huấn luyện:** không cột nào bắt đầu bằng `mua_24h`, `mua_48h`, `mua_72h`, `nhan_` được làm đầu vào, vì chúng là tương lai. `sid`, `ten`, `mua_bao`, `nhom`, `t` dùng để chia và truy vết, không làm đầu vào. `tinh` chỉ dùng cho baseline tần suất theo tỉnh, hoặc làm đầu vào nếu quyết định như vậy (**chưa chốt**).

### 3.4 Cùng thời điểm, các tỉnh khác nhau

Cùng cơn bão, cùng `t`, chỉ khác dòng tỉnh:

| Tỉnh | Tâm bão tới tỉnh (km) | Mưa 24 giờ trước (mm) | Mưa 24 giờ sau, trung bình (mm) | Phân vị 90 (mm) | `nhan_tb_24h` | `nhan_p90_24h` |
|---|---|---|---|---|---|---|
| Quảng Trị | 170 | 65,6 | 168,9 | 186,0 | 1 | 1 |
| Hà Tĩnh | 256 | 56,7 | 118,4 | 142,8 | 1 | 1 |
| Huế | 151 | 77,4 | 106,7 | 135,1 | 1 | 1 |
| Nghệ An | 361 | 14,6 | 80,1 | 107,2 | 0 | 1 |
| Thanh Hóa | 388 | 17,0 | 69,3 | 98,5 | 0 | 0 |
| Hà Nội | 478 | 0,3 | 43,1 | 51,7 | 0 | 0 |
| An Giang | 828 | 4,8 | 10,1 | 15,1 | 0 | 0 |

Nghệ An cho thấy nhãn chính và nhãn phụ khác nhau: trung bình chưa tới 100 mm nhưng một phần tỉnh đã vượt.

### 3.5 Cùng tỉnh, qua các lần cập nhật

| `t` (UTC) | Tâm tới đất liền (km) | Mưa 24 giờ **trước** (mm) | Mưa 24 giờ **sau** (mm) | `nhan_tb_24h` |
|---|---|---|---|---|
| 09-13 18:00 | 469 | 0,6 | 56,7 | 0 |
| 09-14 06:00 | 247 | 26,0 | 116,3 | 1 |
| 09-14 18:00 | 144 | 56,7 | 118,4 | 1 |
| 09-15 06:00 | 0 | 116,3 | 40,8 | 0 |
| 09-15 18:00 | 159 | 118,4 | 20,6 | 0 |

"Mưa trước" lúc 09-14 18:00 (56,7) đúng bằng "mưa sau" lúc 09-13 18:00: cùng một đoạn mưa, nhìn từ hai thời điểm.

## 4. Những gì bước này **không** làm

| Không làm | Lý do |
|---|---|
| Không điền giá trị thiếu | Phải điền bằng số tính trên phần học của từng lần chia, nên làm trong pipeline huấn luyện |
| Không chuẩn hóa, không tính tần suất theo tỉnh | Cùng lý do, tránh rò rỉ |
| Không chia vòng trong của kiểm chứng lồng nhau | Làm lúc huấn luyện |
| Không tạo nhãn gió giật | `G*` chưa chốt; là phần cắt được nếu trễ |
| Không tạo bảng cho mùa 2020–2025 | Tập test. Mã chặn đọc mưa từ 2020-01-04; ba ngày đầu 2020 chỉ được đọc cho nhãn của cơn cuối 2019. Mẫu test sớm nhất ở tháng 6/2020 |
| Không sửa `data/raw/` | Mọi bảng phải tạo lại được |

Giá trị thiếu để trống trong CSV. `cma_gio_kt`, `cma_khi_ap_mb` thiếu khoảng 18% số dòng; tốc độ, hướng thiếu khoảng 2% (không có điểm quỹ đạo 6 giờ trước, hoặc bão đứng yên).

**Giới hạn của biến mới:** ERA5 là tái phân tích, giá trị tại `t` được dựng lại sau và có dùng quan trắc quanh `t`, nên khi chạy thời gian thực sẽ kém hơn. Khoảng cách tới bờ lấy ở lưới 0,1° nên tỉnh ven biển có giá trị nhỏ nhất khoảng 8 km. Tên cột địa hình `kc_bo_*` tính trung bình trên các ô của tỉnh.

## 5. Kiểm tra tự động

| Kiểm tra | Ở đâu |
|---|---|
| Khóa không trùng, mỗi thời điểm đủ 34 tỉnh, mưa không âm, cửa sổ dài không ít mưa hơn cửa sổ ngắn, chỉ có mùa học | `process_data.py`, in cuối lượt chạy |
| Đổi dữ liệu sau `t` thì đặc trưng không đổi; cửa sổ đúng giờ; gộp nhóm; số cơn, mốc, nhóm | `tests/test_bao.py` |

Mã theo [tiêu chí chạy](../06_quy_trinh/tieu_chi_chay.md#4-b-dữ-liệu).

## 6. Chạy

```bash
.venv/bin/python scripts/xu_ly/process_data.py
```

Chạy thử 20 cơn thêm `--thu`; xem tiến độ từ terminal khác thêm `--theo-doi`.

Xem dữ liệu gốc và bảng mẫu bằng bảng, bản đồ: [01_xem_du_lieu.ipynb](../../notebooks/data_process/01_xem_du_lieu.ipynb).

## Biến bổ sung (bảng v3)

Chạy sau khi đã có bảng v2 và dữ liệu `data/raw/era5rong_luoi/`:

```bash
.venv/bin/python scripts/xu_ly/them_bien_huong2.py
```

| Mục | Giá trị |
|---|---|
| Bảng ra | `data/processed/bang_mau_1998_2019_v3.csv.gz` (kèm `.json`); không ghi đè bảng cũ |
| Cỡ | 70.754 dòng như v2; 56 → 71 cột; biến mới không có ô thiếu |
| Thêm | 9 biến `h2_*` và 6 biến đối chứng `h2c_*` ([định nghĩa](../analyst-after-train/06_bien_huong_2.md)) |
| Chạy lại | Nội dung giải nén giống hệt; mã băm tệp nén trùng khi giữ cùng tên tệp ra |
| Kiểm thử | `tests/test_bien_huong2.py`: chỉ đọc `t` và `t − 12` giờ, đúng dấu, chặn mùa test |
| Xem bằng hình | [05_xu_ly_du_lieu_bo_sung.ipynb](../../notebooks/data_process/05_xu_ly_du_lieu_bo_sung.ipynb) |

Chưa huấn luyện mô hình nào trên bảng v3. Dữ liệu CDS và GEFS chưa được xử lý.

## Lịch sử phiên bản

**Phiên bản hiện tại: 1.3.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 1.3 | 2026-12-05 | Thêm bước tạo biến bổ sung (bảng v3), đổi đường dẫn notebook |
| 1.2 | 2026-12-04 | Bỏ đảo xa phía nam khỏi phép đo (số mẫu mới) và đưa địa hình, ERA5, độ ẩm đất vào bảng mẫu |
| 1.1 | 2026-12-04 | Dẫn tới notebook xem dữ liệu |
| 1.0 | 2026-12-04 | Bản đầu tiên: các bước xử lý, lý do, ví dụ trước và sau |
