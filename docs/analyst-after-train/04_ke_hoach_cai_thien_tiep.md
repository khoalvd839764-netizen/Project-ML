# Kế hoạch cải thiện tiếp theo (đi từng bước)

Trạng thái: **đề xuất, chưa chốt**; giảng viên chưa xem. Lập ngày 2026-12-05. Hướng 2: [đã tạo biến](06_bien_huong_2.md), chưa huấn luyện. Dữ liệu bổ sung: [trạng thái tải và kiểm tra](../02_du_lieu/nguon_du_lieu.md#dữ-liệu-bổ-sung-cho-vòng-cải-thiện). Chỉ dùng mùa 1998–2019.

Gợi ý gốc: [gợi ý khắc phục](03_goi_y_khac_phuc.md). Kết quả vòng 3: [báo cáo](../../reports/05_bao_cao_vong3_2026-12-04.md). Mô hình đang chọn: **LGB2**.

## 1. Cách đi

Làm **từng hướng một**, theo thứ tự. Mỗi hướng một lần thử, xong mới quyết định có đi tiếp.

```mermaid
flowchart TD
    A["Hướng 2: gió, độ ẩm phía ngoài biển"] --> B{"Đạt mức chấp nhận?"}
    B -->|"có"| S["Dừng, đóng băng"]
    B -->|"chưa"| C["Hướng 3: gió mùa, không khí lạnh"]
    C --> D{"Đạt?"}
    D -->|"có"| S
    D -->|"chưa"| E["Hướng 4: khí quyển trên cao"]
    E --> F{"Đạt?"}
    F -->|"có"| S
    F -->|"chưa"| G["Hướng 5: chỉ khảo sát kho dự báo"]
    G --> S
```

## 2. Các hướng

| Hướng | Ý tưởng | Cần | Việc kiểm trước | Rủi ro |
|---|---|---|---|---|
| 2 | Gió, độ ẩm phía ngoài biển, hướng không khí thổi vào tỉnh | ERA5 mặt đất đã tải | Lưới đã tải có phủ đủ phía biển không | Thấp |
| 3 | Chỉ số gió mùa đông bắc, không khí lạnh | Như trên | Cách định nghĩa chỉ số, có nguồn | Thấp; thử sơ bộ trước đây bằng chứng yếu |
| 4 | Độ ẩm, gió ở 850 và 700 hPa | Copernicus CDS, người thực hiện tự đăng ký | Dung lượng và thời gian chờ thật | Chờ tải |
| 5 | Dự báo mô hình số trị cho 24 giờ tới | Kho dự báo lưu trữ | Phủ những năm nào, cả mùa học lẫn mùa test | Cao; đổi phạm vi đề tài, hỏi giảng viên trước |

**Cấm:** dùng ERA5 sau thời điểm dự báo thay cho dự báo. Đó là rò rỉ.

## 3. Luật nhận một bản mới

- Thêm nhóm biến của hướng đó vào bản đang chọn, đặt tên mới, không ghi đè.
- Nhận khi Brier skill score tăng trung bình **và** tăng ở ít nhất 4/5 cách gán phần.
- Lưới tham số giữ như vòng 2 và 3. Báo song song logistic M6.
- Điều kiện ghi vào sổ thí nghiệm **trước** khi chạy. Ghi cả lần thất bại.

## 4. Mức tạm chấp nhận (đề xuất, cần người thực hiện và giảng viên chốt)

| Chỉ số, mốc cảnh báo 0,2 | LGB2 hiện nay | Tạm chấp nhận |
|---|---|---|
| Bắt sự kiện ở tỉnh cách tâm trên 500 km (189 sự kiện) | khoảng 24% | từ 35% |
| Bắt sự kiện khi mưa 24 giờ trước dưới 5 mm (171 sự kiện) | khoảng 11% | từ 20% |
| Cảnh báo đúng trên toàn bộ | 37% | không thấp hơn 35% |

Các mức này do dự án đề xuất, không lấy từ chuẩn nào.

## 5. Điểm dừng

| Khi | Làm |
|---|---|
| Đạt cả ba mức ở mục 4 | Dừng cải thiện |
| Hết bốn hướng mà chưa đạt | Dừng, nêu giới hạn trong báo cáo |
| Hướng 4 chưa có dữ liệu, hướng 5 thiếu năm | Bỏ hướng đó, ghi lý do |

Sau khi dừng: viết mã bảng mùa test theo danh sách biến cuối, đóng băng, chạy test một lần.

## 6. Giới hạn phải nêu

- Mỗi lần thử trên cùng dữ liệu làm điểm kiểm chứng lạc quan hơn.
- Tỉnh xa tâm: không xác định được mưa có do bão hay không; vẫn giữ trong dữ liệu và báo riêng theo khoảng cách.

## 7. Trước khi bắt đầu hướng 2

- [ ] Commit phần đang có.
- [ ] Chốt mức ở mục 4, hỏi giảng viên nếu được.
- [x] Kiểm lưới ERA5 đã tải: bản vùng rộng đủ 771 ngày, phủ phía biển (kiểm ngày 2026-12-05).

## 8. Dữ liệu cần kéo và script

Dung lượng là **ước tính** lập trước khi tải; số thật xem ở [nguồn dữ liệu](../02_du_lieu/nguon_du_lieu.md#dữ-liệu-bổ-sung-cho-vòng-cải-thiện). Vùng của hướng 2–4: 100–120°Đ, 5–35°B.

| Hướng | Script (trong `scripts/cao_du_lieu/`) | Mùa học | Mùa test | Cần trước |
|---|---|---|---|---|
| 2, 3 | `fetch_era5_rong.py` | khoảng 0,45 GB (771 ngày) | thêm khoảng 0,14 GB | Tài khoản Earth Engine đã xác thực |
| 4 | `fetch_cds_tren_cao.py` | khoảng 0,4–0,7 GB (136 tháng) | thêm khoảng 0,1–0,2 GB | Đăng ký CDS, `~/.cdsapirc`, cài `cdsapi` |
| 5 | `fetch_gefs_du_bao.py` (mưa dự báo) | khoảng 3,4 GB, **chỉ 2000–2019** | **Không có trong kho này** | |
| Tổng | | khoảng 4,3–4,6 GB | thêm khoảng 0,3 GB (chưa gồm hướng 5) | |

- Hướng 5 đã kiểm trên kho GEFSv12 reforecast: tệp ngày 14/9 có ở 2000 và 2019, không có ở 1999 và 2020. Muốn dùng trong mô hình phải tìm nguồn dự báo tương thích cho mùa test, và quyết định xử lý 1998–1999.
- Mỗi script có `--uoc-tinh` (không tải dữ liệu lưới) và `--thu` (tải thử).
- `fetch_era5_upper.py` cũ lấy từ Earth Engine, nguồn đó không đủ ngày; dùng bản CDS.
