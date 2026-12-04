# Mô hình: khoảng cách tới tâm bão

**Chưa cài đặt trong mã.** Vai trò trong dự án: **baseline**.

Khái niệm chung: xem [hoc_may_co_ban.md](hoc_may_co_ban.md).

## 1. Là gì

Dự báo chỉ dựa vào một thông tin: tỉnh đang cách tâm bão bao xa tại `t`. Thường càng gần thì xác suất mưa lớn càng cao.

Khoảng cách này là từ tâm bão tới **từng tỉnh**. Nó khác điều kiện 500 km từ tâm bão tới **đất liền Việt Nam** dùng để chọn thời điểm `t` ([định nghĩa chuẩn](../04_bai_toan_va_mo_hinh/input_output.md#3-thời-điểm-dự-báo-và-cơn-bão-được-xét)).

## 2. Hai cách cài đặt

| Cách | Mô tả | Nhận xét |
|---|---|---|
| **Logistic regression một biến** (đề xuất) | Học đường xác suất theo khoảng cách trên train | Trơn, ít tham số |
| Bảng theo khoảng | Chia khoảng cách thành các khoảng, lấy tần suất vượt ngưỡng của mỗi khoảng trên train | Dễ giải thích, nhưng phải chọn ranh giới khoảng |

Cách chọn **chưa chốt**. Cách đo khoảng cách (tới mép tỉnh hay tới tâm tỉnh) cũng **chưa chốt**.

## 3. Ví dụ bảng theo khoảng (số liệu giả)

| Khoảng cách tâm bão tới tỉnh | Tần suất vượt ngưỡng trên train |
|---|---|
| Dưới 100 km | 0,40 |
| 100 đến 300 km | 0,18 |
| Trên 300 km | 0,03 |

## 4. Điểm mạnh, điểm yếu

| Điểm mạnh | Điểm yếu |
|---|---|
| Dùng thông tin của chính cơn bão, nên khó vượt qua hơn climatology | Bỏ qua địa hình, khí quyển, độ ẩm đất |
| Dễ hiểu | Coi mọi hướng như nhau, trong khi mưa thường không đối xứng quanh tâm |
| | Bỏ qua cường độ và tốc độ di chuyển của bão |

## 5. Quy tắc khi viết mã (đề xuất)

- Chỉ dùng vị trí tâm bão **tại thời điểm dự báo `t`**. Dùng đường đi thực tế sau `t` là rò rỉ.
- Học riêng cho từng ngưỡng và từng mốc thời gian, chỉ trên train.
- Dùng cùng cách chia dữ liệu và cùng tập đánh giá với các mô hình khác.

## Lịch sử phiên bản

**Phiên bản hiện tại: 1.2.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 1.2 | 2026-12-04 | Điều kiện chọn thời điểm dự báo là 500 km |
| 1.1 | 2026-12-04 | Phân biệt khoảng cách tới tỉnh với điều kiện 200 km chọn thời điểm dự báo |
| 1.0 | 2026-12-04 | Chuyển thành bản chính thức |
| 0.1 | 2026-12-04 | Bản nháp đầu tiên |
