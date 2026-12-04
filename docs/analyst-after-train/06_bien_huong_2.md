# Biến cho hướng 2: gió và độ ẩm phía ngoài tỉnh

Lập ngày 2026-12-05. Trạng thái: **đã viết mã và tạo bảng v3** ([notebook](../../notebooks/data_process/05_xu_ly_du_lieu_bo_sung.ipynb)); **chưa huấn luyện**, giảng viên chưa xem. Chỉ dùng mùa 1998–2019. Ích lợi của các biến là **giả thuyết, chưa kiểm chứng**.

Kế hoạch chung và luật nhận: [kế hoạch cải thiện tiếp theo](04_ke_hoach_cai_thien_tiep.md). Dữ liệu: [ERA5 vùng rộng](../02_du_lieu/nguon_du_lieu.md#dữ-liệu-bổ-sung-cho-vòng-cải-thiện).

## 1. Ý tưởng

Mô hình hiện chỉ thấy gió và điểm sương **ngay tại tỉnh**. Hướng 2 cho mô hình thấy hơi ẩm **xung quanh** tỉnh: có bao nhiêu, đang đi vào hay đi ra, có dồn lại hay không, có bị đẩy lên núi hay không.

## 2. Danh sách biến (9 biến)

Mã: `src/forecasting/bao/huong2.py`; các mốc khoảng cách và cung nằm ở mục `huong2` của `configs/bao.yaml`. Bản đối chứng có tiền tố `h2c_`.

| Biến | Câu hỏi nó trả lời | Cách tính | Đơn vị |
|---|---|---|---|
| `h2_am_300` | Quanh tỉnh ẩm đến đâu | Trung bình `q` các ô cách tâm tỉnh không quá 300 km, tại `t` | g/kg |
| `h2_am_300_d12` | Đang ẩm lên hay khô đi | `h2_am_300` tại `t` trừ tại `t − 12` giờ | g/kg |
| `h2_vao_dong` | Hơi ẩm từ phía đông đang vào tỉnh không | Dòng ẩm hướng vào tỉnh, vành 100–600 km, phương vị 45–135° | g/kg · m/s |
| `h2_vao_nam` | Như trên, phía nam | Phương vị 135–225° | g/kg · m/s |
| `h2_vao_tay` | Như trên, phía tây (gió mùa tây nam) | Phương vị 225–315° | g/kg · m/s |
| `h2_vao_d12` | Luồng vào đang mạnh lên không | Dòng ẩm vào của cả cung 45–315°, tại `t` trừ tại `t − 12` giờ | g/kg · m/s |
| `h2_hoi_tu_300` | Hơi ẩm có đang dồn lại không | Trừ độ phân kỳ của (`q·u`, `q·v`), trung bình trong 300 km, tại `t` | g/kg mỗi ngày |
| `h2_hoi_tu_300_d12` | Sự dồn lại đang tăng không | Tại `t` trừ tại `t − 12` giờ | g/kg mỗi ngày |
| `h2_leo_nui` | Gió ẩm có thổi lên sườn núi của tỉnh không | Trung bình trên các ô của tỉnh: `q · (u·∂h/∂x + v·∂h/∂y)`, `h` là độ cao DEM gộp về lưới 0,25° | g/kg · m/s |

Không thêm biến khí áp: ở núi cao, khí áp mực biển của ERA5 là số ngoại suy.

## 3. Công thức

| Đại lượng | Công thức |
|---|---|
| Áp suất hơi nước `e` (hPa) | `6,112 · exp(17,67 · Td / (Td + 243,5))`, `Td` là điểm sương, °C |
| Độ ẩm riêng `q` (g/kg) | `1000 · 0,622 · e / (p − 0,378 · e)`, `p` là khí áp, hPa |
| Dòng ẩm hướng vào tỉnh tại một ô | `q · (u · nx + v · ny)`, `(nx, ny)` là vectơ đơn vị từ ô đó chỉ về tâm tỉnh. Dương là đi vào, âm là đi ra |
| Giá trị của một vành, một cung | Trung bình các ô, trọng số theo cos vĩ độ |

Lưới tải về chỉ có khí áp mực biển nên `q` trên đất cao bị thấp hơn thực (khoảng 20% ở độ cao 2 km). Phía đông và nam chủ yếu là biển nên ít bị ảnh hưởng.

Các mốc 300 km, 100–600 km và các cung được chọn **trước** khi xem kết quả, không dò.

## 4. Kiểm rò rỉ

| Nguy cơ | Cách chặn |
|---|---|
| Dùng giờ sau `t` | Chỉ đọc đúng `t` và `t − 12` giờ. Một tệp ngày chứa cả giờ sau `t`, nên kiểm thử theo **giờ**: làm hỏng mọi trường sau `t` thì biến không đổi |
| Dùng mùa test | Giữ chốt chặn đọc theo ngày; bảng chỉ gồm mùa học |
| Học tham số từ toàn bộ dữ liệu | Biến chỉ tính từ trường tại hai mốc giờ và hình học cố định |
| Chọn biến theo kết quả | Danh sách ghi vào sổ thí nghiệm trước khi chạy; một lần thử |
| ERA5 tại `t` được dựng lại có dùng quan trắc sau `t` | Không chặn được nếu dùng ERA5 tại `t`. Chạy thêm một **bản đối chứng** chỉ dùng trường tại `t − 12` giờ (bỏ ba biến `_d12`), chỉ để báo cáo, không dùng để chọn |

Về dòng cuối: theo cách ERA5 đồng hóa số liệu theo cửa sổ 12 giờ (09–21 và 21–09 UTC), trường lúc 00 và 12 UTC có thể chứa quan trắc đến khoảng 9 giờ sau, lúc 06 và 18 UTC đến khoảng 3 giờ sau. Cần đối chiếu lại tài liệu ECMWF trước khi viết vào báo cáo. Biến khí quyển M3 đang dùng cũng có giới hạn này.

## 5. Cách chạy và nhận

| Mục | Nội dung |
|---|---|
| Bảng | Bản mới `bang_mau_1998_2019_v3.csv.gz`, giữ nguyên cột cũ |
| Mô hình | `LGB3` = LGB2 thêm 9 biến; song song logistic `M8` = M6 thêm 9 biến |
| Lưới tham số, cách gán phần | Như vòng 2 và 3 |
| Nhận `LGB3` | BSS so với LGB2 tăng trung bình và tăng ở ít nhất 4/5 cách chia |
| Báo kèm, mốc cảnh báo 0,2 | Tỷ lệ bắt ở tỉnh cách tâm trên 500 km; khi mưa 24 giờ trước dưới 5 mm; tỷ lệ cảnh báo đúng |

## 6. Giới hạn của kỳ vọng

- Gió và độ ẩm sát mặt đất chỉ phản ánh một phần dòng ẩm; phần lớn hơi ẩm đi ở trên cao (hướng 4).
- Chưa có cơ sở để nói riêng hướng 2 sẽ đạt các mức tạm chấp nhận.
- Công thức viết sao cho dùng lại được cho 850 hPa ở hướng 4.
