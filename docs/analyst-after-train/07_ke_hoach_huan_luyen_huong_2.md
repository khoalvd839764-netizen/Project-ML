# Kế hoạch huấn luyện hướng 2

Lập ngày 2026-12-05. Trạng thái: **đã lập, chưa viết mã huấn luyện, chưa chạy**; giảng viên chưa xem. Chỉ dùng mùa 1998–2019.

Liên quan: [biến hướng 2](06_bien_huong_2.md), [kế hoạch cải thiện tiếp theo](04_ke_hoach_cai_thien_tiep.md), [báo cáo vòng 3](../../reports/05_bao_cao_vong3_2026-12-04.md).

## 1. Câu hỏi

Thêm biến độ ẩm và gió xung quanh tỉnh có làm mô hình tốt hơn không, nhất là ở tỉnh cách tâm bão trên 500 km và khi tỉnh đang tạnh?

## 2. Mô hình

| Tên | Gồm | So với | Vai trò |
|---|---|---|---|
| `LGB2` | Như vòng 3, chạy lại trên bảng v3 | Dự báo vòng 3 | Kiểm tra: phải khớp |
| `LGB3` | `LGB2` thêm 9 biến `h2_*` | `LGB2` | **Bản chính** |
| `M8` | `M6` thêm 9 biến `h2_*` | `M6` | Logistic có hưởng lợi không |
| `LGB3c` | `LGB2` thêm 6 biến `h2c_*` (tại `t − 12` giờ) | `LGB2` | Đối chứng, **không** dùng để chọn |

Bảng: `data/processed/bang_mau_1998_2019_v3.csv.gz`. Lưới tham số, cách xử lý tần suất tỉnh, tệp gán phần và baseline chính (`khoang_cach`) giữ như vòng 3.

## 3. Luật quyết định (chốt trước khi chạy)

### 3.1 Nhận `LGB3`

Hiệu BSS (`LGB3` trừ `LGB2`) trung bình dương **và** dương ở ít nhất 4/5 cách gán phần. Báo thêm hiệu Brier và khoảng tin cậy 95% (lấy lại theo nhóm bão).

### 3.2 Mức tạm chấp nhận

Người thực hiện chọn giữ ba mức (2026-12-05). Do dự án tự đề xuất, không lấy từ chuẩn nào.

| Chỉ số | `LGB2` hiện nay | Cần đạt |
|---|---|---|
| Bắt sự kiện, tỉnh cách tâm trên 500 km (189 sự kiện) | 23,8% | từ 35% |
| Bắt sự kiện khi mưa 24 giờ trước dưới 5 mm (171 sự kiện) | 11,1% | từ 20% |
| Cảnh báo đúng trên toàn bộ | 36,8% | không dưới 35% |

**Cách đo chính:** một mốc cảnh báo 0,2 chung cho mọi tỉnh, trên cách chia chính `phan_1`; báo thêm dao động ở bốn cách chia còn lại.

### 3.3 Phương án phụ: mốc riêng theo nhóm

Hai mốc (tỉnh xa, đang tạnh) chọn **bên trong phần học** của từng lượt vòng ngoài: mốc lớn nhất đạt mức bắt tương ứng trên dự báo ngoài phần học của vòng trong. Dòng thuộc cả hai nhóm lấy mốc thấp hơn; dòng khác giữ 0,2. Chỉ báo thêm, ghi rõ là phụ.

### 3.4 Đi tiếp

| Kết quả | Làm tiếp |
|---|---|
| Nhận `LGB3` và đạt cả ba mức | Dừng cải thiện, chuẩn bị chạy test |
| Nhận `LGB3`, chưa đạt ba mức | Giữ `LGB3`, sang hướng 3 |
| Không nhận | Giữ `LGB2`, ghi lại, sang hướng 3 |

## 4. Các bước

| Bước | Việc | Tệp | Xong khi |
|---|---|---|---|
| 1 | Thêm cấu hình vòng huấn luyện hướng 2 | `configs/bao.yaml` | Có mục `huan_luyen_huong2` |
| 2 | Viết script, dùng lại `cv.py`, `vong3.py`, `scores.py` | `scripts/huan_luyen/train_huong2.py` | Chạy được `--thu` |
| 3 | Kiểm thử: đổi nhãn phần đang chấm thì dự báo và mốc phần đó không đổi; danh sách biến đúng | `tests/test_huong2_huan_luyen.py` | Toàn bộ kiểm thử đạt |
| 4 | Chạy thử | `experiments/thu_huong2_*` | Không lỗi |
| 5 | Commit mã và cấu hình (cần người thực hiện đồng ý) | | Cây mã sạch |
| 6 | Chạy chính thức; điều kiện tự ghi vào sổ **trước** khi tính | `experiments/huong2_*`, `experiments/so_thi_nghiem.md` | Có dự báo kiểm chứng |
| 7 | Báo cáo và notebook | `reports/06_bao_cao_huong2_<ngày>.md`, `notebooks/training_report/06_ket_qua_huong2.ipynb` | Người thực hiện xem được kết quả và quyết định |

## 5. Phải báo cáo

| Mục | Nội dung |
|---|---|
| Chỉ số chính | BSS, Brier, PR-AUC của bốn mô hình; hiệu theo 5 cách chia |
| Ba mức | Số sự kiện bắt được, số báo nhầm |
| Theo khoảng cách | Dưới 200, 200–300, 300–500, 500–800, trên 800 km |
| Theo tỉnh | Tổng xác suất chia số sự kiện |
| Chênh học và kiểm chứng | Cờ như các vòng trước |
| Học mùa đến 2013, chấm mùa sau | Như vòng trước |
| Đóng góp biến | Biến mới đứng ở đâu |
| Đối chứng | Mức tăng của `LGB3c` so với `LGB3` |

## 6. Cấm

- Đọc, xử lý hay xem dữ liệu mùa test 2020–2025.
- Đổi danh sách biến, lưới tham số, ngưỡng 100 mm, mốc 0,2 hay ba mức sau khi thấy kết quả.
- Ghi đè bảng hoặc kết quả các vòng trước.

## 7. Giới hạn phải nêu

- Biến được nghĩ ra sau khi đã xem lỗi trên dữ liệu kiểm chứng; AUC từng biến cũng đã được xem trước khi huấn luyện. Điểm kiểm chứng có thể lạc quan.
- ERA5 tại `t` được dựng lại có dùng quan trắc quanh `t`; bản đối chứng chỉ giúp ước lượng ảnh hưởng.
- Gió và độ ẩm chỉ ở sát mặt đất.
