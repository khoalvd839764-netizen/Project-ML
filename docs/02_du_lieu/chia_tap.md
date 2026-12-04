# Chia dữ liệu train, validation, test

Trạng thái: **đề xuất, chưa chốt**. Khái niệm: [hoc_may_co_ban.md](../01_khai_niem_cong_nghe/hoc_may_co_ban.md#6-chia-dữ-liệu-và-rò-rỉ). Chỉ số: [chi_so_danh_gia.md](../01_khai_niem_cong_nghe/chi_so_danh_gia.md).

## 1. Đề xuất

Chia **theo cơn bão và theo năm**, không bao giờ chia theo dòng. Cơn bão được xét là cơn có ít nhất một thời điểm dự báo: mốc 6 giờ mà tâm cách đất liền Việt Nam dưới 500 km (đã chốt, [định nghĩa](../04_bai_toan_va_mo_hinh/input_output.md#3-thời-điểm-dự-báo-và-cơn-bão-được-xét)). Có 265 cơn với 2.723 thời điểm (1998–2019: 2.081; 2020–2025: 642). Cách chia dưới đây vẫn là đề xuất.

| Phần | Mùa bão | Số cơn | Tỷ lệ | Dùng để |
|---|---|---|---|---|
| Train và validation | 1998–2019 | 203 | 77% | Học; chọn biến, tham số, ngưỡng xác suất |
| Test | 2020–2025 | 62 | 23% | Đánh giá cuối, **chỉ chạy một lần** |

**Validation:** không tách riêng một khối. Dùng kiểm chứng chéo 5 phần trên 1998–2019, mỗi phần giữ trọn các nhóm bão (GroupKFold), **lồng nhau** (đã chốt): vòng trong chia tiếp phần học để dò tham số.

**Gộp bão chồng thời gian:** mỗi mẫu dùng mưa từ `t` − 24 giờ đến `t` + 72 giờ. Hai cơn có thời điểm dự báo cách nhau không quá 96 giờ vì thế dùng chung (hoặc sát) một đoạn mưa, nên phải ở cùng một phần. Sau khi gộp, 265 cơn thành 213 nhóm (165 nhóm trong 1998–2019, 48 nhóm trong 2020–2025). Khóa GroupKFold là mã nhóm, không phải `SID`. Không có nhóm nào nằm vắt qua ranh giới 2019 và 2020.

**Danh sách tải:** `danh_sach_bao.csv` có 267 cơn (lọc theo 500 km, còn tính đảo xa phía nam); 265 cơn có thời điểm dự báo, 2 cơn còn lại không tạo mẫu.

## 2. Vì sao chia như vậy

| Lựa chọn | Lý do |
|---|---|
| Test là các năm gần nhất | Giống cách dùng thật: học từ quá khứ, dự báo bão sau đó |
| Test 6 năm (62 cơn) | Test quá ngắn thì khoảng tin cậy rất rộng; quá dài thì train ít |
| Không chia ngẫu nhiên theo dòng | Các tỉnh và các lần cập nhật của cùng một cơn bão rất giống nhau |

Đánh đổi: nếu khí hậu hoặc chất lượng số liệu thay đổi theo thời gian, kết quả test có thể kém hơn validation. Nên báo cả hai.

Phương án khác đã cân nhắc: test 2023–2025 chỉ có 31 cơn, quá ít để kết luận.

## 3. Số cơn theo giai đoạn

| Giai đoạn | Dưới 500 km (tập mẫu) | Dưới 500 km và `CMA_WIND` từng đạt 34 kt | Có điểm quỹ đạo trong đất liền |
|---|---|---|---|
| 1998–2019 | 203 | 154 | 93 |
| 2020–2025 | 62 | 54 | 40 |
| 1998–2025 | 265 | 208 | 133 |

`CMA_WIND` cực đại tính trên cả quỹ đạo; cơn không có số CMA bị tính là không đạt.

## 4. Chống rò rỉ

- Đặc trưng chỉ dùng thông tin có **tại hoặc trước** thời điểm `t`; giờ nào được dùng xem [tu_dien_bien.md](tu_dien_bien.md), mục 13.
- Baseline tần suất theo tỉnh, chuẩn hóa, điền giá trị thiếu, ngưỡng bách phân vị: tính **chỉ trên phần học** của từng lần chia.
- Chọn `R*`, `G*`, danh sách biến và ngưỡng xác suất mà **không xem test**. Khám phá dữ liệu (EDA) cũng chỉ trên 1998–2019.
- Không dùng làm đặc trưng: `LANDFALL`, `ra`, `km_gan_nhat`, cường độ cực đại cả đời bão, điểm đổ bộ và số giờ từ lúc đổ bộ.

## 5. Lưu ý về chất lượng

| Phần dữ liệu | Vấn đề | Đề xuất |
|---|---|---|
| Sau 2025-09-30 (5 cơn có thời điểm dự báo, đều trong test; thêm cơn có cửa sổ nhãn chạm giai đoạn này thì là 6) | IMERG là bản tạm | Giữ lại, báo thêm kết quả khi bỏ 5 cơn này; thay bằng bản cuối khi có |
| Trước giữa năm 2000 (train) | IMERG dùng vệ tinh thế hệ trước | Giữ lại, thử bỏ để xem kết quả có đổi không |
| Gió giật ERA5 | Thấp hơn thực tế | Chỉ là đầu ra phụ |
| Dữ liệu đầu vào khi chạy thật | IMERG và ERA5 bản cuối có độ trễ nhiều ngày đến nhiều tháng | Nêu rõ là kết quả trên số liệu hồi cứu |

## 6. Chưa chốt và chưa biết

- **Số mẫu vượt ngưỡng:** mới đếm tạm trên 1998–2019 ([số đếm](../04_bai_toan_va_mo_hinh/input_output.md#nhãn)), chưa có mã trong dự án. Test chỉ đếm sau khi đã ghi `R*` (**đề xuất**, [quy trình, S10](../06_quy_trinh/quytrinhduan.md#3-chỗ-sửa-và-lý-do)); chỉ đếm số lượng, không chỉnh mô hình theo test.
- Tệp gán nhóm vào 5 phần đã tạo: `configs/gan_phan.csv` (cột `phan_1` là cách chính, thêm bốn cách để xem dao động). Các phần cân nhau về số nhóm có sự kiện và số dòng; số dòng sự kiện mỗi phần ở `phan_1` từ 159 đến 288.

## Lịch sử phiên bản

**Phiên bản hiện tại: 3.1.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 3.1 | 2026-12-04 | Bỏ đảo xa phía nam khỏi phép đo (số mẫu mới) và đưa địa hình, ERA5, độ ẩm đất vào bảng mẫu |
| 3.0 | 2026-12-04 | Theo vùng 500 km: 267 cơn, 214 nhóm; kiểm chứng lồng nhau |
| 2.1 | 2026-12-04 | Cập nhật mục còn mở: mưa đã tải đủ, số mẫu vượt ngưỡng chưa đếm chính thức |
| 2.0 | 2026-12-04 | Theo thời điểm dự báo vùng 200 km: sửa cách xác định cơn bão, quy tắc gộp nhóm (182 nhóm), mục còn mở |
| 1.0 | 2026-12-04 | Bản đầu tiên: đề xuất chia theo năm và theo cơn bão |
