# Tiêu chí chạy

Trạng thái: **đã chốt** ngưỡng số sự kiện (mục E), ba mức kết quả test (mục F2) và chỉ số chính, do người thực hiện đồng ý ngày 2026-12-04, chưa hỏi giảng viên. Các mục còn lại là **đề xuất**. Chưa tiêu chí nào được kiểm bằng mã.

Tệp này trả lời bốn câu: khi nào **được chạy**, khi nào một lượt chạy **hợp lệ**, khi nào kết quả **đạt**, và khi nào phải **dừng**. Thứ tự các vòng: [quytrinhduan.md](quytrinhduan.md).

## 1. Đã có gì, còn thiếu gì

| Đã có | Ở đâu | Còn thiếu |
|---|---|---|
| Tiêu chí thành công | [mo_hinh_va_danh_gia.md, mục 5](../04_bai_toan_va_mo_hinh/mo_hinh_va_danh_gia.md#5-đánh-giá) | Mức trung gian, điều kiện đủ sự kiện |
| Điều kiện trước khi chạy test | [kiem_thu.md, mục 2](../03_kien_truc/kiem_thu.md#2-điều-kiện-trước-khi-chạy) | Điều kiện cho các lượt chạy thường |
| Cách kết luận | [danh_gia.md, mục 4](../03_kien_truc/danh_gia.md#4-cách-kết-luận-đề-xuất) | Ngưỡng "quá ít sự kiện" |
| Danh sách rò rỉ | [kiem-tra-ro-ri](../../skills/kiem-tra-ro-ri/SKILL.md) | Cách kiểm tự động |
| Chưa có | | Tiêu chí chất lượng dữ liệu, chạy lại được, dừng |

## 2. Nguồn và cách đọc bảng

| Mã | Nguồn | Lấy gì | Giới hạn khi áp dụng |
|---|---|---|---|
| T1 | Breck và cộng sự, [The ML Test Score](https://research.google/pubs/the-ml-test-score-a-rubric-for-ml-production-readiness-and-technical-debt-reduction/), IEEE Big Data 2017 | 28 phép thử cho dữ liệu, mô hình, hạ tầng, theo dõi | Viết cho hệ thống chạy thật; phần theo dõi và phục vụ không áp dụng |
| T2 | Studer và cộng sự, [CRISP-ML(Q)](https://arxiv.org/pdf/2003.05155) | Tiêu chí thành công đo được, đặt từ đầu; yêu cầu dữ liệu; điều kiện quay lại hoặc dừng | Khung chung cho công nghiệp |
| T3 | Google, [Rules of Machine Learning](https://developers.google.com/machine-learning/guides/rules-of-ml) | Kiểm thử luồng riêng; soi mô hình trước khi xuất; để ý lỗi im lặng | Viết cho sản phẩm |
| T4 | scikit-learn, [Common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html) và [Nested CV](https://scikit-learn.org/stable/auto_examples/model_selection/plot_nested_cross_validation_iris.html) | Chống rò rỉ; chấm điểm không lạc quan giả | |
| T5 | Collins, Ogundimu, Altman, [cỡ mẫu khi kiểm định ngoài](https://pmc.ncbi.nlm.nih.gov/articles/PMC4738418), Stat Med 2016 | Tối thiểu 100 sự kiện, tốt nhất từ 200 | Mô hình y khoa dạng thời gian sống, dữ liệu không theo cụm. Chỉ là **mức sàn tham khảo** |
| T6 | Collins và cộng sự, [TRIPOD+AI](https://pmc.ncbi.nlm.nih.gov/articles/PMC11019967), BMJ 2024 | Giải thích cỡ mẫu; báo chỉ số kèm khoảng tin cậy, theo nhóm con | Hướng dẫn báo cáo mô hình dự đoán y khoa |
| T7 | Kapoor và cộng sự, [REFORMS](https://pmc.ncbi.nlm.nih.gov/articles/PMC11092361), 2024 | Mục cần báo cáo | |
| T8 | WWRP/WGNE, [Forecast verification](https://jwgfvr.github.io/forecastverification) | Brier skill score kém ổn định khi ít mẫu; sự kiện hiếm cần khoảng sai số | |

Cột **Gốc**: mã nguồn là ý lấy từ nguồn; **DA** là con số hoặc quy tắc do dự án đề xuất, không nguồn nào quy định. Cột **Mức**: **chặn** là không đạt thì không đi tiếp; **cờ** là phải xem và ghi giải thích.

## 3. A. Được phép chạy một lượt

| Mã | Tiêu chí | Mức | Gốc |
|---|---|---|---|
| A1 | Mục tiêu lượt chạy và điều kiện nhận đã ghi vào sổ thí nghiệm **trước** khi chạy | chặn | T2, DA |
| A2 | Cấu hình, seed nằm trong tệp; không viết cứng ngưỡng trong mã | chặn | T1, DA |
| A3 | Mã đã commit; ghi mã commit và mã băm bảng mẫu vào `experiments/` | chặn | T1, T2 |
| A4 | Mục B và C đạt trên đúng phiên bản bảng sẽ dùng | chặn | T1 |
| A5 | Chỉ chỉ định mùa 1998–2019, trừ lượt test | chặn | T4 |

## 4. B. Dữ liệu

| Mã | Tiêu chí | Ngưỡng | Mức | Gốc |
|---|---|---|---|---|
| B1 | Có lược đồ dữ liệu: tên cột, kiểu, đơn vị, khoảng hợp lệ | Mọi cột | chặn | T1, T2 |
| B2 | Khóa (`SID`, `t`, tỉnh) không trùng; không thiếu khóa | 0 dòng lỗi | chặn | DA |
| B3 | Mỗi (`SID`, `t`) có đủ số tỉnh của bản ranh giới | 100% | chặn | DA |
| B4 | Mưa không âm; khoảng cách không âm | 0 dòng lỗi | chặn | DA |
| B5 | Mưa trung bình tỉnh trong 24 giờ lớn hơn 1.000 mm | Xem tay từng dòng | cờ | DA |
| B6 | Cửa sổ nhãn đủ ảnh IMERG 30 phút (24 giờ là 48 ảnh) | Thiếu thì bỏ nhãn đó và đếm số dòng bỏ | chặn | DA |
| B7 | Tỷ lệ thiếu của từng đặc trưng | Báo bảng; trên 20% thì giải thích hoặc bỏ cột | cờ | T2, DA |
| B8 | Số cơn, số mốc `t` khớp [số đếm](../02_du_lieu/chia_tap.md) (1998–2019: 203 cơn, 2.081 mốc), hoặc giải thích được chỗ lệch | | chặn | DA |
| B9 | Số lưới tải về khớp mẫu Kajiki theo tỉnh | Lệch mưa không quá max(5 mm, 15%), như đang đặt trong `scripts/cao_du_lieu/fetch_raw.py` | chặn | DA |
| B10 | Đối chiếu mưa IMERG với trạm GHCN-Daily trên 1998–2019 | Chỉ báo sai lệch, chưa đặt ngưỡng | cờ | DA |
| B11 | Mã tạo đặc trưng và nhãn có kiểm thử | Mỗi đặc trưng thời gian có ít nhất một ca thử | chặn | T1 |

## 5. C. Rò rỉ và đánh giá đúng cách

Tất cả đều **chặn**, không có mức cho phép sai.

| Mã | Tiêu chí | Cách kiểm | Gốc |
|---|---|---|---|
| C1 | Không đặc trưng nào dùng dữ liệu sau `t` | Kiểm thử: đổi dữ liệu sau `t` thì đặc trưng không đổi | T4, DA |
| C2 | Một nhóm bão chỉ nằm ở một phần | Kiểm thử trên tệp gán phần, khóa là mã nhóm | T4 |
| C3 | Chuẩn hóa, điền thiếu, tần suất tỉnh chỉ học trên phần học | Nằm trong pipeline, học lại mỗi lượt | T4 |
| C4 | Dò tham số ở vòng trong, chấm ở vòng ngoài | Đọc cấu hình lượt chạy | T4 |
| C5 | Không đọc mùa 2020–2025 | Hàm nạp dữ liệu từ chối, trừ khi bật cờ test | DA |

## 6. D. Lượt chạy hợp lệ

| Mã | Tiêu chí | Ngưỡng | Mức | Gốc |
|---|---|---|---|---|
| D1 | Chạy lại cùng cấu hình, seed ra cùng kết quả | Lệch chỉ số không quá 0,000001 | chặn | T1, DA |
| D2 | Có một kiểm thử đi hết luồng trên tập con nhỏ | Đạt | chặn | T1, T3 |
| D3 | Mọi mô hình chấm trên **cùng tập dòng** | Số dòng bằng nhau | chặn | DA |
| D4 | Xác suất nằm trong [0; 1], không rỗng | 0 dòng lỗi | chặn | DA |
| D5 | Mô hình hơn baseline tần suất tỉnh (Brier skill score > 0) | Không đạt thì coi là có lỗi, tìm lỗi trước khi so tiếp | chặn | T3, DA |
| D6 | Điểm cao bất thường: PR-AUC trên 0,95, hoặc Brier skill score so với baseline khoảng cách trên 0,6 | Kiểm tra lại mục C | cờ | DA |
| D7 | Brier skill score trên phần học cao hơn kiểm chứng quá 0,15 | Nghi quá khớp | cờ | DA |
| D8 | Dò một lượt nhỏ trên vài seed và vài cách gán phần | Báo độ dao động | cờ | T2 |

## 7. E. Đủ sự kiện để kết luận

**Đã chốt (2026-12-04).** Các dòng cùng nhóm bão phụ thuộc nhau, nên đếm dòng sẽ lạc quan. Đếm cả hai.

| Điều kiện trên tập đang đánh giá | Được làm gì | Gốc |
|---|---|---|
| Từ 200 dòng có sự kiện và từ 20 nhóm có sự kiện | Kết luận bình thường | T5 cho số dòng; số nhóm là DA |
| Từ 100 đến dưới 200 dòng, hoặc từ 10 đến dưới 20 nhóm | Kết luận kèm cảnh báo | T5, DA |
| Dưới 100 dòng hoặc dưới 10 nhóm | Chỉ mô tả, không nói mô hình nào hơn | T5, DA |

Áp dụng riêng cho từng nhãn, ngưỡng, mốc giờ và nhóm con. T5 còn đề cập số dòng **không** có sự kiện; ở dự án này số đó thường dư.

## 8. F. Kết quả đạt

Chỉ số chính (**đã chốt**): Brier skill score (BSS) so với baseline khoảng cách. Khoảng tin cậy 95%, bootstrap cặp theo nhóm bão, 2.000 lần lấy lại (DA).

### F1. Nhận thay đổi trong một vòng

| Thay đổi | Điều kiện | Gốc |
|---|---|---|
| Mô hình phức tạp hơn | Khoảng tin cậy của hiệu số nằm hoàn toàn về phía tốt hơn | [Đã đề xuất ở tệp mô hình](../04_bai_toan_va_mo_hinh/mo_hinh_va_danh_gia.md#3-chọn-mô-hình-chính) |
| Thêm nhóm biến | Hiệu số trung bình dương và dương ở ít nhất 4 trong 5 cách gán phần | T1 (mỗi biến phải có ích), ngưỡng DA |
| Sửa lỗi hoặc rò rỉ | Luôn nhận | DA |

### F2. Kết quả cuối trên test (mưa 24 giờ, `R*`)

**Đã chốt (2026-12-04):** ba mức dưới đây. Chỉ số dùng để xét hiệu số là BSS so với baseline khoảng cách (**đã chốt**).

| Mức | Điều kiện | Được viết |
|---|---|---|
| **Đạt** | Khoảng tin cậy của hiệu số so với baseline khoảng cách không chứa 0, về phía tốt hơn; và mục E cho phép kết luận | "Mô hình tốt hơn baseline trên tập này" |
| **Chưa đủ cơ sở** | Hiệu số dương nhưng khoảng còn chứa 0 | "Có xu hướng tốt hơn, chưa đủ cơ sở" |
| **Không đạt** | Hiệu số bằng hoặc dưới 0 | "Không hơn baseline" |

Chỉ mức **Đạt** là thành công theo [định nghĩa của dự án](../04_bai_toan_va_mo_hinh/mo_hinh_va_danh_gia.md#5-đánh-giá). Không đặt trước con số BSS tối thiểu vì chưa có dữ liệu.

### F3. Theo nhóm con

Báo chỉ số cho từng nhóm: trước và sau khi tâm vào đất liền; tỉnh dưới 500 km và tất cả; Bắc, Trung, Nam; dòng có và thiếu `CMA_WIND`. Nhóm đủ sự kiện mà BSS âm thì phải nêu trong báo cáo (T1, T6; cách chia nhóm là DA).

### F4. Đề tài hoàn thành

Tách khỏi chuyện mô hình có thắng hay không (T2, DA):

- [ ] Một chuỗi lệnh tạo lại được bảng, mô hình và bảng kết quả.
- [ ] Mọi mục chặn ở A đến D đạt.
- [ ] Test chạy đúng một lần, có ghi sổ.
- [ ] Báo cáo nêu: cỡ mẫu và cách có được; mọi chỉ số kèm lý do chọn; số mẫu và sự kiện mỗi phân tích; khoảng tin cậy; nhóm con; giới hạn (T6, T7).

## 9. G. Cổng test

Đạt hết mới chạy test:

- [ ] Mọi mục chặn ở A đến D đạt trên cấu hình cuối.
- [ ] [Điều kiện ở kiem_thu.md](../03_kien_truc/kiem_thu.md#2-điều-kiện-trước-khi-chạy) và [danh sách rò rỉ](../../skills/kiem-tra-ro-ri/SKILL.md) đạt; khóa nhóm là mã nhóm bão.
- [ ] Mô hình, tham số, biến, `R*`, mốc mức nguy cơ, chỉ số chính, bảng F2 đã ghi và không đổi nữa.
- [ ] Góp ý của giảng viên đã xử lý xong.
- [ ] Đã viết sẵn khung bảng kết quả.

## 10. H. Dừng, thu hẹp, quay lại

| Khi | Làm | Gốc |
|---|---|---|
| Một mục chặn không đạt | Dừng lượt chạy, sửa, chạy lại | T1 |
| Sau EDA, 1998–2019 dưới 100 dòng sự kiện hoặc dưới 20 nhóm ở `R*` | Hạ ngưỡng hoặc thu hẹp bài toán, báo giảng viên | T2, T5, DA |
| Hai vòng liên tiếp không nhận thay đổi nào | Dừng cải tiến, đi tới cổng test | DA |
| Hết tuần 6 | Đóng danh sách thí nghiệm | DA |
| Hết tuần 1 mà chưa tải được mưa cho phần lớn 1998–2019 | Lùi lịch hoặc giảm biến | DA |

## 11. Tự chấm theo ML Test Score

T1 cho nửa điểm khi chạy tay có ghi lại, một điểm khi chạy tự động, rồi lấy điểm **thấp nhất** trong bốn nhóm. Dự án không có nhóm theo dõi vận hành nên **không báo điểm tổng**; chỉ dùng làm danh sách việc.

| Phép thử của T1 | Ứng với | Ưu tiên |
|---|---|---|
| Kỳ vọng dữ liệu ghi thành lược đồ | B1 | Vòng 0–1 |
| Mã tạo đặc trưng được kiểm thử | B11, C1 | Vòng 0–1 |
| Mỗi đặc trưng đều có ích | F1 | Vòng 2–3 |
| Mô hình đơn giản không tốt hơn | Baseline, F1 | Vòng 1–3 |
| Tham số đã được dò | C4 | Vòng 1–3 |
| Đủ tốt trên các lát dữ liệu quan trọng | F3 | Vòng 3, test |
| Huấn luyện chạy lại được | D1 | Vòng 0 |
| Cả luồng có kiểm thử tích hợp | D2 | Vòng 0 |
| Chất lượng được kiểm trước khi đưa dùng | G | Trước test |

## 12. Chưa chốt

- Các ngưỡng ghi DA ngoài mục E. Nên chốt B và D ở vòng 0, F1 và F3 sau EDA, **trước** khi so mô hình.
- Giảng viên chưa xem mục E và F2.
- Chưa tìm được nguồn đặt ngưỡng số sự kiện cho dữ liệu theo cụm như bão. Bài về cỡ mẫu khi xây mô hình (Riley và cộng sự 2020) không đọc được do trang chặn.

## Lịch sử phiên bản

**Phiên bản hiện tại: 0.5.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 0.5 | 2026-12-04 | Bỏ đảo xa phía nam khỏi phép đo (số mẫu mới) và đưa địa hình, ERA5, độ ẩm đất vào bảng mẫu |
| 0.4 | 2026-12-04 | Đổi đường dẫn script sang `scripts/cao_du_lieu/` và `scripts/xu_ly/` |
| 0.3 | 2026-12-04 | Chốt chỉ số chính; số đếm theo vùng 500 km |
| 0.2 | 2026-12-04 | Chốt ngưỡng số sự kiện (mục E) và ba mức kết quả test (mục F2) |
| 0.1 | 2026-12-04 | Bản nháp đầu tiên |
