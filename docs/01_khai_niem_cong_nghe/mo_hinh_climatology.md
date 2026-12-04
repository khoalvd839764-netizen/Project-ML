# Mô hình: climatology theo tỉnh

**Chưa cài đặt trong mã.** Vai trò trong dự án: **baseline**.

Khái niệm chung: xem [hoc_may_co_ban.md](hoc_may_co_ban.md).

## 1. Là gì

Dự báo bằng tần suất lịch sử: tỉnh nào trước đây hay mưa vượt ngưỡng trong bão thì được gán xác suất cao. Mô hình **không nhìn vào cơn bão hiện tại**.

## 2. Công thức

Với mỗi tỉnh, mỗi ngưỡng mưa, mỗi mốc thời gian, tính trên phần train:

`p = số mẫu vượt ngưỡng của tỉnh / tổng số mẫu của tỉnh`

Theo đề xuất xét mọi tỉnh tại mọi `t` ([input và output](../04_bai_toan_va_mo_hinh/input_output.md#3-thời-điểm-dự-báo-và-cơn-bão-được-xét)), các tỉnh có cùng số mẫu `n`, nhưng tỉnh có rất ít mẫu vượt ngưỡng dễ ra 0 hoặc một giá trị kém tin cậy. **Đề xuất** kéo về tỷ lệ chung của mọi tỉnh (`p0`):

`p = (k + m × p0) / (n + m)`

trong đó `k` là số mẫu vượt ngưỡng, `n` là tổng số mẫu của tỉnh, `m` là độ mạnh của việc kéo về (**chưa chốt**).

## 3. Ví dụ (số liệu giả)

Tỉnh X có `n` = 800, `k` = 60; `p0` = 0,05; `m` = 100.

- Không kéo: 60 / 800 = 0,075.
- Có kéo: (60 + 5) / 900 ≈ 0,072.

Mọi cơn bão trong phần đánh giá đều nhận cùng xác suất này cho tỉnh X.

## 4. Điểm mạnh, điểm yếu

| Điểm mạnh | Điểm yếu |
|---|---|
| Rất đơn giản, không cần chỉnh nhiều | Mọi cơn bão cho cùng một bảng xếp hạng tỉnh |
| Là mốc tối thiểu để tính Brier skill score | Dễ vượt qua, nên không đủ làm baseline duy nhất |
| | Số mẫu vượt ngưỡng của một tỉnh có thể chỉ đến từ vài cơn bão |

## 5. Quy tắc khi viết mã (đề xuất)

- Tính `p` và `p0` **chỉ trên train** của từng lần chia.
- Một cơn bão có nhiều thời điểm dự báo sẽ nặng ký hơn khi đếm theo dòng. Cách đếm theo dòng hay theo cơn bão: **chưa chốt**.
- Tính riêng cho từng ngưỡng và từng mốc 24, 48, 72 giờ.
- Tỉnh không có mẫu vượt ngưỡng nào trong train (`k` = 0) vẫn dùng công thức kéo về, nên không nhận xác suất 0.

## Lịch sử phiên bản

**Phiên bản hiện tại: 1.1.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 1.1 | 2026-12-04 | Đồng bộ với cách sinh mẫu mới: tỉnh ít mẫu vượt ngưỡng thay cho tỉnh ít mẫu |
| 1.0 | 2026-12-04 | Chuyển thành bản chính thức |
| 0.1 | 2026-12-04 | Bản nháp đầu tiên |
