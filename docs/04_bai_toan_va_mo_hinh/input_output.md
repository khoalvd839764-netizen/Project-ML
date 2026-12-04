# Mô tả Input và Output của mô hình

Trạng thái: **đã chốt** vùng 500 km, ranh giới 34 tỉnh, cách lấy mưa của tỉnh, ngưỡng tạm 100 mm (mục 3 và 5) và cách trình bày hai nhãn mức nguy cơ (mục 5); mục ghi **đề xuất** thì chưa chốt. Giảng viên chưa xem. Chưa có bảng huấn luyện, chưa huấn luyện mô hình.

Ví dụ bằng bảng: [vi_du_bang.md](vi_du_bang.md). Mô hình và đánh giá: [mo_hinh_va_danh_gia.md](mo_hinh_va_danh_gia.md).

## 1. Câu hỏi dự báo

Khi một cơn bão đang ở gần Việt Nam, **tỉnh nào sắp mưa rất to?** Tại mỗi thời điểm dự báo, mô hình ước lượng cho từng tỉnh xác suất mưa cực đoan trong 24 giờ tới (chính), thêm 48 và 72 giờ, rồi xếp hạng các tỉnh. Gió giật mạnh là đầu ra phụ.

Chữ "bão" bao gồm cả áp thấp nhiệt đới: [bao_va_ap_thap.md](../00_khai_niem_thoi_tiet/bao_va_ap_thap.md#7-trong-dự-án).

## 2. Một mẫu

Một mẫu là bộ ba **(cơn bão, thời điểm dự báo `t`, tỉnh)**.

## 3. Thời điểm dự báo và cơn bão được xét

**Đã chốt (2026-12-04):** `t` là các mốc 6 giờ (00, 06, 12, 18 giờ UTC, tức 07, 13, 19, 01 giờ Việt Nam) mà tại đó tâm bão **cách đất liền Việt Nam dưới 500 km**. Quyết định này thay cho vùng 200 km đã chọn trước đó trong cùng ngày.

- Điều kiện này biết được ngay tại `t`, nên dùng được cả cho bão không đổ bộ.
- Có dự báo trước khi bão vào bờ, nếu tâm đã vào vùng 500 km.
- Cách này thay cho mốc `t0` (lúc đổ bộ hoặc lúc gần bờ nhất). Với bão không đổ bộ, "lúc gần bờ nhất" chỉ biết sau khi đã xảy ra.
- **Giữ mọi cường độ** tại `t` (đã chốt); gió bão đưa vào làm biến, báo thêm kết quả riêng cho mốc từ cấp áp thấp nhiệt đới.
- **Cách đo khoảng cách (đã chốt):** từ tâm bão tới đỉnh ranh giới GAUL 2025 đã lấy thưa (mỗi 5 đỉnh lấy 1), bỏ đảo xa bờ: các đỉnh phía đông 110,5°Đ, và các đỉnh đảo xa phía nam (vĩ độ dưới 8,35°B và kinh độ trên 108°Đ). Đảo gần bờ vẫn được tính. Phần đảo xa phía nam bỏ thêm ngày 2026-12-04, trước đó vẫn bị tính nhầm là đất liền.

| Mục | Đã chốt |
|---|---|
| Tỉnh được xét | Mọi tỉnh tại mọi `t` |
| Ranh giới | **34 tỉnh** (FAO GAUL 2025) |

Đánh đổi đã biết khi chọn 34 tỉnh: nhiều tỉnh sau sáp nhập gộp cả ven biển lẫn cao nguyên, nên mưa trung bình tỉnh làm mờ mưa lớn cục bộ. Phần đảo xa nằm ngoài khung lưới (Đà Nẵng, Khánh Hòa) không vào mưa của tỉnh; địa hình của hai tỉnh này chỉ tính trên phần có ô địa hình.

### Số đếm sơ bộ

Đếm ngày 2026-12-04, theo cách đo ở trên, mùa 1998–2025, bỏ nhánh quỹ đạo phụ. Mã: `scripts/xu_ly/process_data.py`.

| Giai đoạn | Số cơn | Số thời điểm dự báo | Thời điểm thiếu `CMA_WIND` | Cơn thiếu `CMA_WIND` ở mọi thời điểm trong vùng |
|---|---|---|---|---|
| 1998–2019 | 203 | 2.081 | 373 (khoảng 18%) | 27 |
| 2020–2025 | 62 | 642 | 59 (khoảng 9%) | 3 |

Trung vị mỗi cơn có 9 thời điểm; cơn nhiều nhất trong 1998–2019 có 57. Ở 1998–2019, khoảng 52% thời điểm có số gió là dưới 34 kt. Với 34 tỉnh, bảng mẫu khoảng 92.600 dòng (1998–2019: 70.754), nhưng số dòng nhiều **không** làm tăng số cơn bão độc lập. Gộp bão chồng thời gian và chia tập: [chia_tap.md](../02_du_lieu/chia_tap.md).

## 4. Input

Chỉ dùng thông tin **có tại hoặc trước `t`**. Danh sách dưới đây là **đề xuất**, mục tiêu khoảng 15–25 biến, chốt sau khi khảo sát dữ liệu (EDA).

| Nhóm | Biến | Nguồn |
|---|---|---|
| Bão | Vĩ độ, kinh độ tâm; gió mạnh nhất; khí áp tâm; hướng và tốc độ di chuyển | IBTrACS |
| Diễn biến bão | Gió thay đổi so với 6 giờ trước; số giờ kể từ lần đầu vào vùng 500 km | IBTrACS |
| Bão và đất liền, tỉnh | Khoảng cách tâm bão tới đất liền Việt Nam; khoảng cách tâm bão tới tỉnh; hướng tương đối | IBTrACS, ranh giới |
| Địa hình tỉnh | Độ cao trung bình, tối đa, độ dốc, khoảng cách tới bờ | Copernicus DEM, ranh giới |
| Khí quyển tại `t` | Điểm sương, khí áp mực biển, gió 10 m | ERA5 |
| Đất | Độ ẩm đất tại mốc gần nhất trước `t` | ERA5-Land |
| Mưa đã rơi | Mưa của tỉnh trong **24 giờ trước `t`** | IMERG |
| Lịch | Tháng | |

- **Không dùng** khoảng cách tới điểm đổ bộ hay số giờ từ lúc đổ bộ: trước khi bão vào bờ chưa biết hai giá trị này.
- **Gió bão:** dùng `CMA_WIND` (trung bình 2 phút, xem [don_vi_va_nguong.md](../00_khai_niem_thoi_tiet/don_vi_va_nguong.md#3-cùng-một-cơn-gió-mỗi-cơ-quan-một-con-số)). Thời điểm thiếu vẫn giữ, đánh dấu là thiếu, không lấy số của cơ quan khác bù vào. Khí áp lấy `CMA_PRES`.
- **Hướng và tốc độ di chuyển:** nên tự tính từ vị trí tại `t − 6 giờ` và `t`. Chưa kiểm tra cột `STORM_SPEED`, `STORM_DIR` của IBTrACS có dùng điểm sau `t` hay không.

Ý nghĩa từng cột gốc và giờ nào được phép dùng: [tu_dien_bien.md](../02_du_lieu/tu_dien_bien.md#13-biến-sẽ-tính-ra-đề-xuất-đợt-1-đã-tạo). Chỗ khác nhau thì theo tệp này.

## 5. Nhãn và output

### Nhãn

| Nhãn | Định nghĩa | Vai trò |
|---|---|---|
| Mưa | **Trung bình tỉnh** của mưa tích lũy từ `t` đến `t` + 24 giờ (IMERG) vượt `R*` | **Chính** (đã chốt) |
| Mưa phân vị 90 | Phân vị 90 của các ô trong tỉnh, cùng cửa sổ, vượt `R*` | Phụ (đã chốt); cắt được nếu trễ |
| Mưa 48, 72 giờ | Như trên với cửa sổ dài hơn | Phụ |
| Gió giật | Gió giật lớn nhất trong tỉnh trong cửa sổ (ERA5) vượt `G*` | Phụ, làm sau khi mưa đã chạy thông |

- **Mưa của tỉnh (đã chốt):** trung bình làm nhãn chính, phân vị 90 các ô làm nhãn phụ; bảng mẫu giữ thêm ô lưới lớn nhất. Phân vị 90 vượt ngưỡng nghĩa là khoảng 10% số ô trở lên vượt.
- **`R*`:** ngưỡng **tạm 100 mm** trong 24 giờ (đã chốt, [mốc của dự án](../00_khai_niem_thoi_tiet/don_vi_va_nguong.md#6-mốc-của-dự-án)). `R*` chính thức chốt sau EDA trên 1998–2019. Mốc 200 mm theo số đếm dưới đây nằm sát ngưỡng chỉ mô tả. Mốc cho 48 và 72 giờ chưa bàn.
- **`G*`:** mốc đang đề xuất ở thư mục 00 là 62 km/h; xem lại sau EDA.
- Bảng mẫu lưu **giá trị liên tục** (mm, km/h) bên cạnh nhãn 0/1, để đổi ngưỡng không phải tính lại.

**Số đếm, mùa 1998–2019** (`scripts/xu_ly/process_data.py`, 70.754 dòng; cách đọc: [mức đủ sự kiện](../06_quy_trinh/tieu_chi_chay.md#7-e-đủ-sự-kiện-để-kết-luận)). Mưa 2020–2025 chưa đếm.

| Nhãn 24 giờ | Dòng có sự kiện | Nhóm bão có sự kiện | Được làm gì |
|---|---|---|---|
| Trung bình tỉnh trên 100 mm | 1.076 | 90 | Kết luận bình thường |
| Trung bình tỉnh trên 200 mm | 100 | 24 | Kèm cảnh báo, sát ngưỡng chỉ mô tả |
| Phân vị 90 trên 100 mm | 2.603 | 110 | Kết luận bình thường |

### Output

Cho mỗi (cơn bão, `t`, tỉnh):

1. Xác suất mưa vượt `R*` trong 24 giờ tới; thêm 48 và 72 giờ.
2. Xác suất gió giật vượt `G*` trong cùng các cửa sổ.
3. Hai nhãn mức nguy cơ cho cửa sổ 24 giờ, một cho mưa và một cho gió giật.
4. Bảng xếp hạng tỉnh, mặc định theo xác suất mưa 24 giờ, có thể xếp theo gió giật. Bản đồ tách thành hai lớp mưa và gió.

Cửa sổ 24 giờ nằm trong 48 giờ, 48 nằm trong 72, nên xác suất không được giảm khi cửa sổ dài ra. Nếu học mô hình riêng cho từng mốc, đề xuất lấy giá trị lớn nhất cộng dồn: p48 = max(p24, p48), p72 = max(p48, p72), rồi đánh giá trên giá trị đã sửa.

### Nhãn mức nguy cơ

**Đã chốt (2026-12-04).** Đây là nhãn hiển thị cho người đọc, khác với nhãn 0/1 dùng để học ở trên. Mô hình vẫn dự báo xác suất.

| Tên nhãn | Dựa trên | Ví dụ hiển thị |
|---|---|---|
| Nguy cơ mưa rất to | Xác suất mưa 24 giờ vượt `R*` | Cao (0,45) |
| Nguy cơ gió giật mạnh | Xác suất gió giật 24 giờ vượt `G*` | Trung bình (0,31) |

| Mức | Xác suất (**mốc tạm**) |
|---|---|
| Thấp | dưới 0,20 |
| Trung bình | từ 0,20 đến dưới 0,40 |
| Cao | từ 0,40 đến dưới 0,60 |
| Rất cao | từ 0,60 trở lên |

- Hai nhãn đứng cạnh nhau, **luôn kèm xác suất**. Không có nhãn tổng, không lấy mức cao hơn của hai loại: `R*` và `G*` không tương đương về mức nguy hiểm.
- Hai loại dùng cùng bốn tên mức, nhưng mốc chốt **riêng cho mưa và gió** trên dữ liệu kiểm chứng ([cách chọn](mo_hinh_va_danh_gia.md#6-chọn-mốc-cho-nhãn-mức-nguy-cơ)). Cùng tên mức không có nghĩa là cùng độ nguy hiểm.
- Mức xét trên xác suất chưa làm tròn.
- Đây **không phải cấp độ rủi ro thiên tai**.
- Tên nhãn mưa gắn với ngưỡng: `R*` = 100 mm khớp "mưa rất to" (trên 100 mm); "mưa to" theo Quyết định 18/2021/QĐ-TTg là trên 50 đến 100 mm ([quy định](../00_khai_niem_thoi_tiet/don_vi_va_nguong.md#5-mưa-quy-định-của-việt-nam)). Nếu `R*` đổi thì phải đổi tên nhãn.
- Nhãn gió dựa trên ERA5, chưa đối chiếu trạm, **kém chắc hơn nhãn mưa**; khi hiển thị phải ghi chú điều này.
- Làm mưa trước, gió sau. Nếu mô hình gió không hơn baseline thì hiện xác suất kèm cảnh báo, hoặc bỏ nhãn gió.

## 6. Phạm vi và hạn chế

- Dự báo **mức nguy hiểm**, không phải thiệt hại, lũ hay sạt lở.
- Không tự dự báo đường đi và cường độ bão. Mốc 48 và 72 giờ nhiều khả năng yếu hơn 24 giờ.
- Chưa dự báo khi tâm còn cách đất liền từ 500 km trở lên.
- Ở xa bờ, mưa do bão có thể đến sau cửa sổ 24 giờ, và mưa lớn trong cửa sổ có thể không do bão. Chưa kiểm tra mức độ.
- Đây là đánh giá trên số liệu hồi cứu. IBTrACS là quỹ đạo đã được phân tích lại; IMERG và ERA5 bản cuối có độ trễ, nên chạy thời gian thực sẽ kém chính xác hơn.
- Nhãn mưa là ước lượng vệ tinh, sai số ở vùng núi. Gió giật ERA5 là tái phân tích, chưa có số đo trạm để đối chiếu.
- Mưa trong cửa sổ không chỉ do bão (không khí lạnh, gió mùa).
- Số cơn bão ít, nên khoảng tin cậy sẽ rộng.

## 7. Chưa chốt

| Điểm | Đề xuất hiện tại |
|---|---|
| Khoảng cách tâm bão tới tỉnh | Tới mép tỉnh hay tới tâm tỉnh |
| `R*` chính thức, `G*` | `R*` tạm 100 mm; `G*` sau EDA |
| Nguồn gió bão | `CMA_WIND` |
| Danh sách biến | Mục 4, chốt sau EDA |
| Mốc của bốn mức nguy cơ | Mốc tạm ở mục 5, chốt riêng cho mưa và gió |
| Mô hình gió không hơn baseline | Chọn giữa hiện kèm cảnh báo và bỏ nhãn gió |

## Lịch sử phiên bản

**Phiên bản hiện tại: 2.4.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 2.4 | 2026-12-04 | Bỏ đảo xa phía nam khỏi phép đo (số mẫu mới) và đưa địa hình, ERA5, độ ẩm đất vào bảng mẫu |
| 2.3 | 2026-12-04 | Sửa liên kết tới `tu_dien_bien.md` mục 13 |
| 2.2 | 2026-12-04 | Đổi đường dẫn script sang `scripts/cao_du_lieu/` và `scripts/xu_ly/` |
| 2.1 | 2026-12-04 | Số đếm sự kiện lấy từ mã trong dự án |
| 2.0 | 2026-12-04 | Chốt vùng 500 km (thay 200 km), 34 tỉnh, trung bình chính và phân vị 90 phụ, ngưỡng tạm 100 mm, giữ mọi cường độ; số đếm mới |
| 1.1 | 2026-12-04 | Thêm hai nhãn mức nguy cơ riêng cho mưa và gió giật (đã chốt, mốc còn tạm) |
| 1.0 | 2026-12-04 | Bản đầu tiên: thời điểm dự báo theo vùng 200 km (đã chốt), input, nhãn, output |
