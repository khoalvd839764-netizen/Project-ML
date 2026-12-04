# Quy trình dự án theo vòng

Trạng thái: **bản nháp để thảo luận**; các câu hỏi ở mục 13 **đã chốt** ngày 2026-12-04, phần còn lại là đề xuất. Chưa có bảng huấn luyện, chưa huấn luyện mô hình nào.

Tệp này ghi **thứ tự làm việc**: mỗi vòng làm gì, ra cái gì, đánh giá ra sao và sau đó đi đâu. Chi tiết từng bước nằm ở nơi khác và không chép lại: [luồng dữ liệu](../03_kien_truc/luong_du_lieu.md), [huấn luyện](../03_kien_truc/huan_luyen.md), [kiểm thử](../03_kien_truc/kiem_thu.md), [đánh giá](../03_kien_truc/danh_gia.md), [bài toán](../04_bai_toan_va_mo_hinh/input_output.md), [mô hình](../04_bai_toan_va_mo_hinh/mo_hinh_va_danh_gia.md), [chia tập](../02_du_lieu/chia_tap.md). Chỗ nào tệp này **sửa** các tệp trên thì ghi ở mục 3.

Điều kiện được chạy, đạt và dừng có mã số và ngưỡng ở [tieu_chi_chay.md](tieu_chi_chay.md).

Số trong ngoặc vuông, ví dụ [N1], là nguồn ở mục 14.

## 1. Quy trình chuẩn nói gì

| Nguồn | Ý chính áp dụng cho dự án |
|---|---|
| CRISP-ML(Q) [N1] | Sáu giai đoạn: hiểu bài toán và dữ liệu; chuẩn bị dữ liệu; mô hình hóa; đánh giá; triển khai; theo dõi và bảo trì. Mỗi giai đoạn có kiểm soát chất lượng. Đặt tiêu chí thành công đo được và xét khả thi từ đầu. Được quay lại giai đoạn trước, hoặc dừng, khi không đạt |
| Rules of ML của Google [N2] | Mô hình đầu tiên giữ đơn giản, làm cho luồng chạy đúng trước; kiểm thử luồng tách riêng khỏi mô hình; xem lỗi để nghĩ ra biến mới |
| Deep Learning Tuning Playbook [N3] | Cải tiến theo vòng bốn bước: đặt một mục tiêu hẹp; thiết kế và chạy thí nghiệm; rút ra điều học được; quyết định có nhận cấu hình mới không. Chỉ nhận khi bằng chứng đủ mạnh. Tài liệu viết cho học sâu, ở đây chỉ mượn khung vòng lặp |
| scikit-learn [N4] [N5] [N6] [N7] [N8] | Chia trước, tiền xử lý sau; mọi thống kê chỉ học trên phần học; dữ liệu theo nhóm thì chia theo nhóm; giữ riêng test; vừa dò tham số vừa chấm điểm trên cùng phần kiểm chứng cho điểm đẹp quá |
| REFORMS [N9], Kapoor và Narayanan [N10] | Danh sách 32 mục cần báo cáo; tám kiểu rò rỉ; phải kèm độ bất định |
| Nhóm kiểm định dự báo của WMO (JWGFVR) [N11] | Brier skill score kém ổn định khi ít dữ liệu; sự kiện hiếm cần nhiều mẫu và cần khoảng sai số; dùng biểu đồ độ tin cậy; tách nhóm nhưng nhóm phải đủ mẫu |
| Hướng dẫn học máy cho khí tượng nghiệp vụ [N12] | Chia theo thời gian vì mẫu gần nhau tương quan; test để riêng đến sau cùng; dùng nhiều hơn một chỉ số |

Hai giai đoạn **triển khai** và **theo dõi** không áp dụng: đây là nghiên cứu hồi cứu. Thay bằng đóng gói để chạy lại được và viết báo cáo.

## 2. Quy trình đang đề xuất đã đúng ở đâu

Giữ nguyên: chia theo nhóm bão và theo năm; test 2020–2025 chạy một lần; có baseline và làm baseline trước; mô hình từ đơn giản đến phức tạp; không dùng accuracy; thống kê tiền xử lý chỉ tính trên phần học; khoảng tin cậy lấy mẫu theo nhóm bão; lưu cấu hình và seed.

## 3. Chỗ sửa và lý do

| # | Đang đề xuất | Sửa thành | Vì sao | Nguồn |
|---|---|---|---|---|
| S1 | Tuần 1 lọc bão và thử IMERG, tuần 2–3 làm cả bảng, tuần 4 mới có mô hình | Tuần 1 chạy **hết luồng** trên vài cơn bão 1998–2019, đến tận con số đánh giá | Lỗi ghép bảng, lệch giờ, rò rỉ lộ ra ở tuần 1 thay vì tuần 4. [tong_quan.md, mục 5](../03_kien_truc/tong_quan.md) đã đề xuất, kế hoạch tuần chưa theo | [N2] |
| S2 | Kế hoạch theo tuần, một đường thẳng | Chia thành **vòng**, mỗi vòng một mục tiêu, có sổ thí nghiệm, quy tắc nhận thay đổi và điểm quay lại | Biết thay đổi nào tạo ra cải thiện; biết lúc nào dừng | [N1] [N3] |
| S3 | Chọn tham số và so mô hình trên cùng dự báo kiểm chứng | **Kiểm chứng chéo lồng nhau**: vòng ngoài để chấm, vòng trong để dò tham số và số cây | Mô hình được dò nhiều (LightGBM) sẽ được lợi giả khi so với logistic regression | [N7] |
| S4 | Một cách chia 5 phần | Cố định một tệp gán nhóm vào phần, dùng chung mọi mô hình. Thêm vài cách gán khác và vài seed để xem kết quả dao động bao nhiêu | Ít nhóm bão và sự kiện hiếm, một cách chia có thể may hoặc rủi | [N1] [N5] |
| S5 | Chỉ chia theo nhóm, các phần trộn năm | Giữ làm chính, thêm **một lượt kiểm tra theo thời gian**: học các năm trước, chấm các năm sau, trong 1998–2019 | Cách chia trộn năm cho mô hình học năm sau để đoán năm trước; test thật lại là các năm sau. Biết trước chênh lệch này | [N10] [N12] |
| S6 | Chỉ số chính chưa chốt, định chốt trước khi so mô hình | Chốt **ở vòng 0**. Đề xuất: Brier skill score so với baseline khoảng cách, kèm hiệu số Brier và PR-AUC | Chốt sau khi thấy số thì dễ chọn chỉ số có lợi. Brier skill score một mình kém ổn định khi ít mẫu | [N9] [N11] |
| S7 | Hai baseline | Thêm baseline thứ ba: logistic chỉ dùng **mưa 24 giờ trước `t`** | Mốc rẻ và có thể khó vượt. Tiêu chí thành công vẫn so với baseline khoảng cách | [N1] |
| S8 | Danh sách biến chốt sau EDA | Lập danh sách theo hiểu biết khí tượng **trước**, chia thành nhóm; thêm từng nhóm theo vòng và chấm bằng kiểm chứng | Chọn biến bằng cách nhìn tương quan với nhãn trên toàn bộ dữ liệu học cũng là một dạng rò rỉ | [N4] [N10] |
| S9 | Chưa có bước kiểm tra chất lượng dữ liệu và kiểm thử mã cho bảng | Thêm bước kiểm tra bảng và kiểm thử tự động (mục 6) | Lỗi dữ liệu làm hỏng mọi vòng sau | [N1] [N2] |
| S10 | Đếm sự kiện ở test để biết test đủ không | Vẫn đếm, nhưng **sau khi đã ghi `R*`** | Tránh vô tình chọn `R*` theo phân bố của test. Đây là cách làm thận trọng của dự án, không phải quy tắc trích từ nguồn | |
| S11 | Test ở tuần 7, giảng viên góp ý từ tuần 4 | Thêm **cổng đóng băng**: chỉ chạy test khi góp ý đã xử lý xong | Chạy test rồi mới sửa theo góp ý thì test mất khách quan. Lịch trượt thì lùi test, không mở sớm | [N5] [N1] |
| S12 | Báo cáo viết ở tuần 8–10 | Viết dần từ tuần 4; bản nháp đầy đủ xong trước 31/1 | Tết khoảng 6/2/2027 rơi vào tuần 9 | |
| S13 | Hiệu chỉnh xác suất chưa chốt | Chỉ xét sau khi chọn mô hình; học trên dự báo ngoài phần học; ưu tiên sigmoid; xem bằng biểu đồ độ tin cậy | Isotonic dễ quá khớp khi ít dữ liệu | [N6] |

## 4. Sơ đồ các vòng

```mermaid
flowchart TD
    V0["Vòng 0<br/>chốt tiêu chí, chạy thông luồng nhỏ"] --> V1["Vòng 1<br/>bảng đầy đủ 1998–2019,<br/>baseline và logistic"]
    V1 --> GV["Gửi giảng viên<br/>(chỉ kết quả kiểm chứng)"]
    GV --> V2["Vòng 2<br/>thêm biến khí quyển, đất"]
    V2 --> V3["Vòng 3<br/>LightGBM"]
    V3 --> G{"Cổng đóng băng<br/>đạt?"}
    G -->|"chưa"| V4["Vòng sửa<br/>theo lỗi và góp ý"]
    V4 --> G
    G -->|"đạt"| T["Test 2020–2025<br/>một lần"]
    T --> B["Đánh giá cuối, báo cáo"]
```

Mọi vòng trước cổng đóng băng **chỉ dùng mùa 1998–2019**.

## 5. Bên trong một vòng

| Bước | Việc | Ghi lại |
|---|---|---|
| 1. Mục tiêu | Một câu hỏi hẹp, ví dụ "biến độ ẩm đất có giúp không" | Câu hỏi và điều kiện nhận, **viết trước khi chạy** |
| 2. Dữ liệu | Cập nhật bảng, chạy kiểm tra dữ liệu và kiểm thử mã | Phiên bản bảng (mã băm, số dòng, số cơn) |
| 3. Huấn luyện | Kiểm chứng chéo lồng nhau trên cùng tệp gán phần | Cấu hình, seed vào `experiments/` |
| 4. Đánh giá | Chỉ số, khoảng tin cậy, so cặp với cấu hình tốt nhất hiện tại | Bảng chỉ số, tệp dự báo |
| 5. Phân tích lỗi | Cơn bão, tỉnh sai nhiều nhất; biểu đồ độ tin cậy; SHAP | Vài dòng nhận xét |
| 6. Quyết định | Nhận, bỏ, hoặc cần thêm bằng chứng; chọn mục tiêu vòng sau | Một dòng trong sổ thí nghiệm |

**Sổ thí nghiệm** (đề xuất đặt `experiments/so_thi_nghiem.md`): ngày, mã lần chạy, thay đổi so với lần trước, chỉ số chính kèm khoảng tin cậy, quyết định, lý do. Ghi cả lần thất bại. Mỗi vòng thử càng nhiều trên cùng dữ liệu thì điểm kiểm chứng càng dễ đẹp giả, nên giữ số lần thử nhỏ và báo cáo số lần đó.

**Quy tắc nhận thay đổi (đề xuất):**

| Loại thay đổi | Điều kiện nhận |
|---|---|
| Đổi sang mô hình phức tạp hơn | Khoảng tin cậy của hiệu số chỉ số chính nằm hoàn toàn về phía tốt hơn, như [mục 3 tệp mô hình](../04_bai_toan_va_mo_hinh/mo_hinh_va_danh_gia.md#3-chọn-mô-hình-chính) |
| Thêm một nhóm biến | Hiệu số trung bình tốt hơn và cùng chiều ở hầu hết các cách gán phần. Không đạt thì bỏ, giữ bản gọn |
| Sửa lỗi dữ liệu hoặc rò rỉ | Luôn nhận, kể cả khi điểm giảm; chạy lại các mô hình đã so |

## 6. Xử lý dữ liệu

Bước và nơi lưu: [luong_du_lieu.md](../03_kien_truc/luong_du_lieu.md). Thứ tự và điểm kiểm tra:

| Thứ tự | Việc | Phải đạt mới đi tiếp |
|---|---|---|
| 1 | Đưa các lựa chọn ở mục 13 vào cấu hình: vùng 500 km, cách đo, ranh giới, mưa của tỉnh | Ghi trong `configs/` |
| 2 | Tải dữ liệu gốc | Đủ tệp theo `manifest.csv`, không sửa tay |
| 3 | Lọc bão, sinh mốc `t`, gộp nhóm bão | Số cơn, số mốc, số nhóm khớp [chia_tap.md](../02_du_lieu/chia_tap.md) hoặc giải thích được chỗ lệch |
| 4 | Gộp lưới theo tỉnh | Đối chiếu lại mẫu Kajiki (chỉ đối chiếu số, không dùng để học) |
| 5 | Tạo đặc trưng và nhãn, giữ cả giá trị liên tục | Đạt các kiểm thử dưới đây |
| 6 | Kiểm tra chất lượng | Bảng tỷ lệ thiếu, khoảng giá trị, đối chiếu mưa IMERG với trạm GHCN-Daily trên 1998–2019 |
| 7 | EDA trên 1998–2019 | Bảng số cơn, số nhóm, số mẫu vượt từng ngưỡng; ghi `R*` |
| 8 | Ghi tệp gán nhóm bão vào phần | Cố định từ đây |

**Kiểm thử mã cần có cho bảng:**

- Khóa (`SID`, `t`, tỉnh) không trùng.
- Không đặc trưng nào dùng dữ liệu sau `t`; cửa sổ nhãn bắt đầu từ `t`. Cẩn thận quy ước giờ của IMERG và ERA5.
- Một nhóm bão không nằm ở hai phần.
- Nhãn 24 giờ vượt ngưỡng thì nhãn 48 và 72 giờ cùng ngưỡng cũng vượt (khi dùng chung ngưỡng).
- Mã học không đọc được dòng của mùa 2020–2025.

Giá trị thiếu: theo [mục 4 tệp mô hình](../04_bai_toan_va_mo_hinh/mo_hinh_va_danh_gia.md#4-thiếu-giá-trị-gió-bão). `CMA_WIND` thiếu khoảng 18% thời điểm ở phần học và 9% ở phần test ([số đếm](../04_bai_toan_va_mo_hinh/input_output.md#số-đếm-sơ-bộ)), nên báo thêm kết quả riêng cho dòng có và không có số này.

## 7. Huấn luyện

Các bước chung: [huan_luyen.md](../03_kien_truc/huan_luyen.md). Phần sửa (S3, S4, S5):

```mermaid
flowchart LR
    A["Bảng 1998–2019"] --> O["Vòng ngoài: 5 phần theo nhóm bão<br/>để chấm điểm"]
    O --> I["Vòng trong: chia tiếp 4 phần học<br/>để dò tham số, số cây"]
    I --> P["Học lại trên 4 phần,<br/>dự báo phần ngoài"]
    P --> S["Gom dự báo ngoài phần học<br/>rồi tính chỉ số"]
```

- Vòng trong cũng chia theo nhóm bão. Dừng sớm của LightGBM chỉ nhìn phần trong vòng trong.
- Chuẩn hóa, điền thiếu, tần suất theo tỉnh nằm trong cùng một pipeline, học lại ở mỗi lượt [N4].
- Phạm vi dò nhỏ: vài giá trị `C` cho logistic; vài tổ hợp số lá, số mẫu tối thiểu ở lá, số cây cho LightGBM.
- Chọn xong: chạy lại đúng thủ tục dò trên toàn bộ 1998–2019, học mô hình cuối, lưu.
- Mốc mức nguy cơ và ngưỡng cảnh báo chọn trên dự báo ngoài phần học, không chọn trên dữ liệu đã dùng để học [N8].
- Làm mưa 24 giờ, một ngưỡng, trước. Thứ tự mở rộng: ngưỡng thứ hai, 48 và 72 giờ, gió giật. Thiếu thời gian thì cắt từ cuối lên. Random forest cũng là phần cắt được.

## 8. Kiểm thử

Có ba việc khác nhau, đừng gộp:

| Loại | Trả lời câu hỏi | Khi nào | Được lặp lại |
|---|---|---|---|
| Kiểm thử mã (pytest) | Mã và bảng có đúng không | Mọi vòng | Có |
| Kiểm chứng chéo trên 1998–2019 | Cấu hình nào tốt hơn | Mọi vòng | Có, nhưng ghi sổ |
| Test trên 2020–2025 | Mô hình đã chọn tốt đến đâu | Sau cổng đóng băng | **Không** |

**Cổng đóng băng** phải đạt hết mới chạy test: [tieu_chi_chay.md, mục G](tieu_chi_chay.md#9-g-cổng-test).

Cách chạy và xử lý khi phát hiện lỗi sau khi chạy: [kiem_thu.md, mục 3 và 4](../03_kien_truc/kiem_thu.md#3-các-bước).

## 9. Đánh giá

Chỉ số và cách kết luận: [danh_gia.md](../03_kien_truc/danh_gia.md). Bổ sung:

- Mỗi bảng kết quả luôn kèm số cơn bão, số nhóm, số mẫu, **số nhóm có ít nhất một sự kiện** và tỷ lệ sự kiện.
- So mô hình bằng bootstrap **cặp** theo nhóm bão trên cùng các dòng.
- Ngưỡng 200 mm hoặc nhóm tách nhỏ có quá ít sự kiện thì chỉ báo số đếm.
- Test chỉ có 48 nhóm, nên khả năng khoảng tin cậy của hiệu số còn chứa 0 là đáng kể, kể cả khi mô hình thật sự tốt hơn. Phải nói trước điều này với giảng viên.
- Báo cáo theo các mục của REFORMS [N9]: nguồn dữ liệu, loại trừ mẫu, dữ liệu thiếu, cách chia, cách dò tham số, baseline, độ bất định, rò rỉ, giới hạn.

## 10. Đầu ra kỳ vọng của từng vòng

Không đặt con số kỳ vọng vì chưa có dữ liệu.

| Vòng | Đầu ra phải có | Xong khi |
|---|---|---|
| 0 | Quyết định ở mục 13; một lệnh đi từ dữ liệu gốc đến con số đánh giá trên vài cơn bão; kiểm thử mã đầu tiên | Chạy lại ra cùng kết quả. Con số **không dùng để kết luận** |
| 1 | Bảng mẫu 1998–2019; báo cáo chất lượng dữ liệu và EDA; kết quả ba baseline và logistic kèm khoảng tin cậy; bản đồ ví dụ một cơn bão thuộc phần học | Gửi được giảng viên 2–3 trang |
| 2 | Bảng có thêm biến khí quyển, đất; so từng nhóm biến | Biết nhóm biến nào giữ |
| 3 | Kết quả LightGBM so cặp với logistic; SHAP; quyết định mô hình chính | Có quyết định, kể cả quyết định chọn logistic |
| Test | Tệp dự báo, bảng chỉ số, bản chạy bỏ các cơn sau 30/9/2025 | Chạy đúng một lần, đã ghi sổ |
| Cuối | Báo cáo, bản đồ, mã và cấu hình chạy lại được, giới hạn | Nộp được |

## 11. Xong một vòng thì làm gì

| Thấy gì sau vòng | Nghi ngờ | Đi tiếp |
|---|---|---|
| Điểm cao bất thường | Rò rỉ | Dừng, kiểm tra rò rỉ và quy ước giờ trước khi làm gì khác |
| Không hơn baseline khoảng cách | Thiếu thông tin trong biến, hoặc nhãn nhiễu | Xem lỗi theo cơn bão, tỉnh; kiểm tra nhãn với trạm; thêm **một** nhóm biến mới |
| Điểm học cao hơn nhiều điểm kiểm chứng | Quá khớp | Bớt biến, mô hình đơn giản hơn |
| Kết quả đổi mạnh theo cách gán phần hoặc seed | Quá ít sự kiện | Không kết luận; xét ngưỡng thấp hơn; báo độ dao động |
| Hỏng ở bước dữ liệu | Lỗi gộp hoặc lọc | Quay lại mục 6, thêm kiểm thử cho lỗi đó, chạy lại |
| Đạt điều kiện nhận | | Cập nhật cấu hình tốt nhất, sang mục tiêu kế |
| Hai vòng liên tiếp không cải thiện, hoặc đến hạn | | Dừng cải tiến, đi tới cổng đóng băng |

**Sau test:** không chỉnh mô hình nữa. Test kém hơn kiểm chứng thì báo cả hai và nêu nguyên nhân có thể. Ý tưởng cải tiến ghi vào "hướng phát triển"; muốn kiểm chứng khách quan phải chờ dữ liệu mới.

**Điểm dừng hoặc thu hẹp** [N1]: nếu sau EDA số nhóm bão có sự kiện ở `R*` quá ít để học, hạ ngưỡng hoặc thu hẹp bài toán và báo giảng viên, trước khi viết thêm mô hình.

## 12. Lịch dự kiến

Giả định hạn giữa tháng 2/2027.

| Tuần | Ngày | Vòng | Việc chính | Mốc |
|---|---|---|---|---|
| 1 | 7–13/12 | 0 | Chạy thông luồng nhỏ theo mục 13 (dữ liệu gốc đã tải xong ngày 4/12) | Có con số đầu tiên (chỉ để thử luồng) |
| 2 | 14–20/12 | 1 | Bảng 1998–2019, kiểm thử mã | |
| 3 | 21–27/12 | 1 | Kiểm tra chất lượng, EDA, ghi `R*`, ghi tệp gán phần | Chốt `R*` |
| 4 | 28/12–3/1 | 1 | Ba baseline, logistic; bắt đầu viết phần dữ liệu và phương pháp | **Gửi giảng viên** |
| 5 | 4–10/1 | 2 | Biến ERA5, ERA5-Land, địa hình; xử lý góp ý | |
| 6 | 11–17/1 | 3 | LightGBM, kiểm chứng lồng nhau, chọn mô hình, mốc mức nguy cơ | Gửi giảng viên lần hai |
| 7 | 18–24/1 | Sửa, test | Xử lý góp ý, qua cổng đóng băng, chạy test | **Test** |
| 8 | 25–31/1 | Cuối | Phân tích, hoàn thành bản nháp báo cáo | Nháp đầy đủ |
| 9 | 1–7/2 | Dự phòng | Sửa theo góp ý; Tết khoảng 6/2 | |
| 10 | 8–14/2 | Dự phòng | Không xếp việc bắt buộc | Nộp |

Rủi ro tải dữ liệu đã qua: dữ liệu gốc tải đủ ngày 4/12 ([nhật ký tải](../02_du_lieu/nguon_du_lieu.md#nhật-ký-tải)). Phần chưa làm là gộp theo tỉnh, tạo bảng mẫu và kiểm thử.

## 13. Đã chốt cho vòng 0

Người thực hiện chốt ngày 2026-12-04, **giảng viên chưa xem**.

| # | Câu hỏi | Đã chốt |
|---|---|---|
| Q1 | Chỉ số chính | Brier skill score so với baseline khoảng cách, kèm hiệu số Brier và PR-AUC |
| Q2 | Cường độ tối thiểu tại `t` | Giữ mọi điểm quỹ đạo, đưa gió làm biến; báo thêm kết quả riêng cho mốc từ cấp áp thấp nhiệt đới |
| Q3 | Vùng và cách đo | Dưới 500 km; đỉnh ranh giới GAUL 2025 lấy thưa, bỏ đảo xa bờ |
| Q4 | Thêm baseline mưa 24 giờ trước | Thêm |
| Q5 | Kiểm chứng lồng nhau | Làm, với phạm vi dò nhỏ |
| Q6 | Phạm vi tối thiểu nếu trễ | Mưa 24 giờ, một ngưỡng, baseline, logistic, LightGBM |
| Q7 | Số lần gửi giảng viên trước test | Hai (tuần 4 và tuần 6) |
| Q8 | Ranh giới tỉnh | 34 tỉnh (GAUL 2025) |
| Q9 | Mưa của tỉnh | Trung bình là nhãn chính, phân vị 90 các ô là nhãn phụ |
| Q10 | Ngưỡng tạm | 100 mm/24 giờ; `R*` chính thức chốt sau EDA |

## 14. Nguồn

Đọc ngày 4/12/2026.

| Mã | Tài liệu | Mức đã đọc |
|---|---|---|
| N1 | Studer và cộng sự, [Towards CRISP-ML(Q)](https://arxiv.org/pdf/2003.05155) | Phần mô tả quy trình |
| N2 | Google, [Rules of Machine Learning](https://developers.google.com/machine-learning/guides/rules-of-ml) | Phần đầu nguyên văn, phần sau qua tóm tắt tự động |
| N3 | Google Research, [Deep Learning Tuning Playbook](https://github.com/google-research/tuning_playbook) | Mục "incremental tuning strategy" |
| N4 | scikit-learn, [Common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html) | Toàn trang |
| N5 | scikit-learn, [Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html) | Phần lớn trang |
| N6 | scikit-learn, [Probability calibration](https://scikit-learn.org/stable/modules/calibration.html) | Toàn trang |
| N7 | scikit-learn, [Nested versus non-nested cross-validation](https://scikit-learn.org/stable/auto_examples/model_selection/plot_nested_cross_validation_iris.html) | Trang ví dụ |
| N8 | scikit-learn, [Tuning the decision threshold](https://scikit-learn.org/stable/modules/classification_threshold.html) | Phần liên quan |
| N9 | Kapoor và cộng sự, [REFORMS](https://pmc.ncbi.nlm.nih.gov/articles/PMC11092361), Science Advances 2024 | Bảng danh sách kiểm tra |
| N10 | Kapoor và Narayanan, [Leakage and the reproducibility crisis](https://pmc.ncbi.nlm.nih.gov/articles/PMC10499856), Patterns 2023 | Khoảng một phần ba đầu, còn lại qua tóm tắt tự động |
| N11 | WWRP/WGNE JWGFVR, [Forecast verification: methods and FAQ](https://jwgfvr.github.io/forecastverification) | Khoảng một phần ba đầu, còn lại qua tóm tắt tự động |
| N12 | Chase và cộng sự, [A Machine Learning Tutorial for Operational Meteorology, Part I](https://arxiv.org/abs/2204.07492), Weather and Forecasting 2022 | Phần đầu nguyên văn, phần chia dữ liệu qua tóm tắt tự động |

- Chưa đọc được bài về kiểm chứng chéo theo khối cho dữ liệu không gian, thời gian (Roberts và cộng sự 2017, trang chặn truy cập).
- Trước khi trích vào báo cáo NCKH, cần đọc lại nguyên văn đoạn được trích.
- Con số cụ thể trong dự án (5 phần ngoài, 4 phần trong, tối đa bao nhiêu vòng, lịch tuần) là đề xuất của dự án, không lấy từ nguồn.

## Lịch sử phiên bản

**Phiên bản hiện tại: 0.5.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 0.5 | 2026-12-04 | Bỏ đảo xa phía nam khỏi phép đo (số mẫu mới) và đưa địa hình, ERA5, độ ẩm đất vào bảng mẫu |
| 0.4 | 2026-12-04 | Chốt mục 13: vùng 500 km, 34 tỉnh, cách lấy mưa, chỉ số chính, baseline, kiểm chứng, phạm vi, lịch gửi; cập nhật số đếm |
| 0.3 | 2026-12-04 | Cập nhật lịch tuần 1 và rủi ro: dữ liệu gốc đã tải xong |
| 0.2 | 2026-12-04 | Chuyển danh sách cổng đóng băng sang `tieu_chi_chay.md` |
| 0.1 | 2026-12-04 | Bản nháp đầu tiên: quy trình theo vòng, đối chiếu với quy trình chuẩn |
