# Đề xuất đề tài nghiên cứu khoa học

**Kính gửi:** Giảng viên hướng dẫn Tăng Lê Ngọc Gia Huy  
**Người đề xuất:** Lê Võ Đăng Khoa  
**Ngày:** 2026-12-02, cập nhật 2026-12-04  
**Trạng thái:** đề xuất, **chờ ý kiến của thầy/cô**. Đã tải đủ dữ liệu gốc và tạo bảng mẫu cho 1998–2019. Chưa huấn luyện mô hình.

Các tệp liên quan: [nguon_du_lieu.md](../docs/02_du_lieu/nguon_du_lieu.md) (nguồn dữ liệu), [tai_lieu_tham_khao.md](../docs/05_tham_khao/tai_lieu_tham_khao.md) (bài báo), [../docs/04_bai_toan_va_mo_hinh/input_output.md](../docs/04_bai_toan_va_mo_hinh/input_output.md) (input, output, bảng ví dụ), [../docs/04_bai_toan_va_mo_hinh/mo_hinh_va_danh_gia.md](../docs/04_bai_toan_va_mo_hinh/mo_hinh_va_danh_gia.md) (mô hình, công nghệ), [../log_action/](../log_action/) (nhật ký, kế hoạch, vấn đề cần chốt).

## Tổng kết hướng đi hiện tại của dự án

Đây là hướng đi em đề xuất, tóm tắt để thầy/cô nắm nhanh. Chi tiết ở các mục bên dưới.

- **Đề tài:** học máy dự báo mức nguy hiểm do bão theo từng tỉnh ở Việt Nam (34 tỉnh). Khi bão ở gần Việt Nam, mô hình cho biết tỉnh nào có xác suất cao nhất bị **mưa rất to** (kết quả chính) và **gió giật mạnh** (kết quả phụ), rồi xếp hạng các tỉnh. Em dự báo **mức nguy hiểm**, chưa dự báo thiệt hại (nhà đổ, người chết).
- **Cách dự báo:** tại mỗi mốc 6 giờ khi **tâm bão cách đất liền Việt Nam dưới 500 km**, em dự báo 24 giờ tiếp theo bằng vị trí, sức gió, hướng đi mới nhất và lượng mưa đã rơi. Có dự báo trước khi bão vào bờ, và gồm cả bão không đổ bộ. Em chưa tự dự báo đường đi của bão.
- **Dữ liệu:** toàn bộ công khai: quỹ đạo bão (IBTrACS), mưa vệ tinh (IMERG), gió và khí quyển (ERA5), địa hình (Copernicus DEM), ranh giới tỉnh (FAO GAUL). Em đã tải đủ phần quanh các cơn bão giai đoạn 1998–2025. Số đo mưa và gió ở trạm của NOAA dùng để đối chiếu một phần.
- **Số mẫu:** em đếm sơ bộ **265 cơn bão và áp thấp nhiệt đới** từng vào vùng 500 km giai đoạn 1998–2025 (gộp các cơn chồng thời gian còn 213 nhóm). Không nhiều, nên em dùng mô hình đơn giản.
- **Mô hình và đánh giá:** logistic regression, LightGBM nhỏ và random forest, so với ba cách đoán đơn giản (tần suất lịch sử theo tỉnh; khoảng cách tới tâm bão; chỉ dựa vào mưa 24 giờ vừa rơi). Chỉ số chính là Brier skill score so với cách đoán theo khoảng cách. Giữ riêng mùa 2020–2025 để kiểm tra một lần. Giải thích bằng SHAP.
- **Điểm mới em hy vọng đóng góp:** mô hình xếp hạng nguy cơ mưa to gió lớn theo tỉnh cho Việt Nam, có xét địa hình, đánh giá chặt chẽ theo cơn bão. Em chưa tìm thấy mô hình tương tự ở mức tỉnh cho Việt Nam, nhưng em mới đọc phần tóm tắt các bài, nên chưa dám khẳng định "chưa ai làm".
- **Tình trạng:** đã chốt hướng và các lựa chọn cho bước chạy thử, rà soát tài liệu, tải đủ dữ liệu gốc. **Chưa huấn luyện.**
- **Hạn chế chính:** số cơn bão không nhiều nên kết quả kém chắc chắn; mưa và gió là số ước tính từ vệ tinh và mô hình khí tượng (gió thấp hơn thực tế, chưa có số đo trạm để đối chiếu); chưa có tiêu chuẩn chính thức để chọn ngưỡng "mưa rất to", "gió mạnh"; khi chạy thật, dữ liệu thời gian thực sẽ thô hơn dữ liệu dùng để học.
- **Em xin được thầy/cô góp ý:** hướng đi này đã phù hợp chưa; mưa là chính, gió giật là phụ có được không; vùng dự báo 500 km; cách lấy mưa của tỉnh và ngưỡng 100 mm; chỉ số chính; thời hạn và mẫu báo cáo (xem mục 11).

## 1. Tên đề tài đề xuất

**Ứng dụng học máy dự báo mức nguy hiểm do bão theo từng tỉnh ở Việt Nam: xác suất mưa cực đoan 24–72 giờ, có xét địa hình.**

Khi một cơn bão ở gần Việt Nam, mô hình cho biết **tỉnh nào có xác suất chịu mưa cực đoan cao nhất** và xếp hạng các tỉnh theo nguy cơ.

Đây là **mức nguy hiểm (hazard)**, không phải dự báo thiệt hại. Hai loại nguy hiểm: **mưa cực đoan (đầu ra chính)** và **gió giật mạnh (đầu ra phụ)**. Gắn với thiệt hại thật là hướng mở rộng, chỉ làm nếu có dữ liệu.

## 2. Lý do chọn đề tài

- Bão đổ bộ thường kéo theo mưa lớn, là nguồn gốc của lũ và sạt lở; biết sớm tỉnh nào nguy cơ cao giúp ưu tiên ứng phó.
- Ở nước ngoài đã có mô hình học máy dự báo tác động của bão theo đơn vị hành chính, tiêu biểu là mô hình 510 cho Philippines, huấn luyện trên khoảng 40–60 cơn bão ([NHESS 2024](https://nhess.copernicus.org/articles/24/309/2024/)). Các tác giả nêu việc nhân rộng sang nước khác là công việc cần làm tiếp.
- Em chưa tìm thấy mô hình học máy tương tự ở mức tỉnh riêng cho Việt Nam. Đây là kết quả của tìm kiếm nhanh, chưa đủ để khẳng định "chưa ai làm", em sẽ tìm thêm trước khi viết điểm mới.
- Dữ liệu cần thiết đều công khai, nên quy trình tái lập được.

## 3. Mục tiêu và câu hỏi nghiên cứu

**Mục tiêu:** xây dựng mô hình học máy nhẹ, giải thích được, ước lượng cho từng tỉnh xác suất **mưa cực đoan** (chính) và **gió giật mạnh** (phụ) trong 24, 48, 72 giờ sau mỗi thời điểm dự báo.

**Câu hỏi:**
1. Với thông tin về bão, địa hình và khí quyển tại thời điểm dự báo, có dự báo được tỉnh nào chịu mưa cực đoan tốt hơn các cách đơn giản không (tần suất lịch sử, quy tắc theo khoảng cách tới tâm bão)?
2. Yếu tố nào quan trọng nhất: cường độ bão, khoảng cách tới tâm bão, hay địa hình (đặc biệt dãy Trường Sơn)?

**Đóng góp dự kiến:**
1. Mô hình xếp hạng nguy cơ mưa cực đoan theo tỉnh khi bão ở gần Việt Nam.
2. Đặc trưng địa hình từ DEM và phân tích SHAP về vai trò địa hình.
3. Đánh giá chặt chẽ theo cơn bão, so với baseline, có hiệu chỉnh xác suất.
4. Bộ dữ liệu ghép bão với mưa theo tỉnh và mã nguồn tái lập.

## 4. Bài toán

- Mẫu: một bộ ba **(cơn bão, thời điểm dự báo `t`, tỉnh)**; 34 tỉnh theo ranh giới FAO GAUL 2025.
- Thời điểm dự báo: các mốc 6 giờ mà tâm bão cách đất liền Việt Nam **dưới 500 km**. Giữ mọi cường độ, gồm cả áp thấp nhiệt đới.
- Nhãn chính: **mưa trung bình tỉnh** tích lũy từ `t` đến `t` + 24 giờ vượt ngưỡng `R*` (ngưỡng tạm 100 mm). Nhãn phụ: phân vị 90 của các ô trong tỉnh. Thêm mốc 48 và 72 giờ. `R*` chính thức chốt sau khi khảo sát dữ liệu (EDA).
- Số mẫu độc lập thực sự là **số cơn bão** (các tỉnh trong cùng một cơn bão tương quan mạnh).

| Giai đoạn (đếm sơ bộ) | Cơn bão | Thời điểm dự báo | Nhóm bão |
|---|---|---|---|
| Học 1998–2019 | 203 | 2.081 | 165 |
| Kiểm tra 2020–2025 | 62 | 642 | 48 |

Đếm trên 1998–2019: mưa trung bình tỉnh trên 100 mm có 1.076 dòng thuộc 90 nhóm bão; trên 200 mm chỉ có 100 dòng thuộc 24 nhóm, **sát ngưỡng chỉ đủ để mô tả**. Cách đếm: [input_output.md](../docs/04_bai_toan_va_mo_hinh/input_output.md).

**Các giả định em đang dùng, xin ý kiến thầy/cô:**
- "Ảnh hưởng nặng" đo bằng **mưa tích lũy** (IMERG, đầu ra chính) và **gió giật** (ERA5, đầu ra phụ). Không gộp hai loại thành một chỉ số vì phải chọn trọng số tùy ý; mỗi loại có nhãn mức nguy cơ riêng.
- Dùng đường đi và cường độ bão **quan sát được** tại mỗi thời điểm; chưa dùng dự báo đường đi của cơ quan khí tượng.
- Đơn vị địa lý: **34 tỉnh** sau sáp nhập. Đổi lại, tỉnh rộng nên mưa lớn cục bộ bị trung bình làm mờ.

## 5. Phương pháp

### 5.1 Input và output

Chi tiết và bảng ví dụ (dữ liệu giả): [../docs/04_bai_toan_va_mo_hinh/input_output.md](../docs/04_bai_toan_va_mo_hinh/input_output.md).

**Input** (chỉ dùng thông tin có tại thời điểm dự báo `t`), khoảng 15–25 biến:

| Nhóm | Biến | Nguồn |
|---|---|---|
| Bão | Vị trí, gió cực đại, khí áp tâm, hướng và tốc độ di chuyển | IBTrACS |
| Quan hệ bão và tỉnh | Khoảng cách tâm bão tới đất liền Việt Nam và tới tỉnh, hướng tương đối | Tính từ trên |
| Địa hình tỉnh | Độ cao trung bình và tối đa, độ dốc, khoảng cách tới bờ | Copernicus DEM |
| Khí quyển | Điểm sương, khí áp mực biển, gió 10 m tại `t` | ERA5 |
| Đất | Độ ẩm đất tại mốc gần nhất trước `t` | ERA5-Land |
| Diễn biến | Số giờ kể từ lần đầu vào vùng 500 km; mưa 24 giờ trước `t`; bão đang mạnh lên hay yếu đi | IBTrACS, IMERG |
| Lịch | Tháng | — |

**Output** cho mỗi (cơn bão, thời điểm cập nhật, tỉnh):
1. **Chính:** xác suất mưa tích lũy 24, 48, 72 giờ vượt ngưỡng cực đoan.
2. **Phụ:** xác suất gió giật vượt ngưỡng mạnh trong cùng các mốc.
3. Thứ hạng tỉnh và hai nhãn mức nguy cơ (thấp, trung bình, cao, rất cao), riêng cho mưa và gió, luôn kèm xác suất.

**Về gió:** dùng **gió giật của ERA5** (dữ liệu tái phân tích, lưới 0,25°). Đã đo thử trên bão Kajiki 2025: gió 10 m ERA5 chỉ khoảng 40% gió ở tâm bão, gió giật cao hơn rõ (tới khoảng 120 km/h ở Nghệ An) và thứ hạng tỉnh hợp lý; **chưa có số đo trạm để đối chiếu**, nên dùng gió chủ yếu để xếp hạng tỉnh, không nêu giá trị tuyệt đối.

### 5.2 Mô hình và đánh giá

Chi tiết: [../docs/04_bai_toan_va_mo_hinh/mo_hinh_va_danh_gia.md](../docs/04_bai_toan_va_mo_hinh/mo_hinh_va_danh_gia.md).

| Hạng mục | Lựa chọn |
|---|---|
| Baseline | Tần suất lịch sử theo tỉnh (climatology); khoảng cách tới tâm bão; logistic chỉ dùng mưa 24 giờ trước `t` |
| Mô hình | Logistic regression; LightGBM nhỏ (chính); random forest để so sánh |
| Ít mẫu | Mô hình đơn giản, ít biến; **chia theo nhóm bão** (GroupKFold), không chia theo dòng; kiểm chứng chéo lồng nhau |
| Chỉ số | **Chính:** Brier skill score so với baseline khoảng cách; kèm PR-AUC, ROC-AUC; xếp hạng: độ trúng top-k, tương quan hạng |
| Giải thích | SHAP |
| Phần mềm | Python, pandas, scikit-learn, LightGBM, SHAP, earthengine-api |

### 5.3 Dữ liệu

Nguồn, hạn chế và nhật ký tải: [nguon_du_lieu.md](../docs/02_du_lieu/nguon_du_lieu.md). Dữ liệu tải ngày 4/12/2026.

| Nguồn | Dùng để | Trạng thái |
|---|---|---|
| IBTrACS (NOAA NCEI) | Quỹ đạo và cường độ bão | Đã tải đầy đủ lưu vực Tây Bắc Thái Bình Dương |
| IMERG (Google Earth Engine) | Nhãn mưa tích lũy | Đã tải 2.238 ngày quanh bão; từ 1/10/2025 là bản tạm |
| ERA5 (Earth Engine) | Khí quyển; **gió giật làm nhãn gió** | Đã tải 2.238 ngày |
| ERA5-Land (Earth Engine) | Độ ẩm đất | Đã tải 2.238 ngày |
| Copernicus DEM GLO-30 (Earth Engine) | Địa hình | Đã tải 128 ô, lưu ở khoảng 90 m |
| FAO GAUL cấp 1 | Ranh giới tỉnh | Đã tải hai bản; dùng bản 2025 (34 tỉnh) |
| NOAA GHCN-Daily, NOAA ISD | Số đo mưa ngày và gió tại trạm, để đối chiếu IMERG và ERA5 | Đã tải trạm Việt Nam |
| DesInventar Việt Nam | Thiệt hại (hướng mở rộng) | Đã xem thử gói xuất: 185 bản ghi bão, 52 tỉnh, **chỉ 1989–2010**; có người chết và nhà hỏng, không có diện tích hoa màu |

Đối chiếu thử IMERG với trạm mưa trên 1998–2019 (`scripts/xu_ly/process_data.py`): tương quan theo ngày khoảng 0,70 khi lấy cửa sổ 24 giờ kết thúc lúc 12 UTC; trong 263 lần trạm đo trên 100 mm, IMERG cũng trên 100 mm ở 96 lần. Một phần do so một điểm với một ô khoảng 10 km.

## 6. Tổng quan tài liệu (chọn lọc)

Danh sách đầy đủ và 17 bài học rút ra kèm cách áp dụng: [tai_lieu_tham_khao.md](../docs/05_tham_khao/tai_lieu_tham_khao.md). **Em mới đọc đoạn trích kết quả tìm kiếm, chưa đọc toàn văn.**

| Chủ đề | Bài | Học được gì |
|---|---|---|
| Dự báo thiệt hại do bão bằng ML | [Mô hình 510 và bản toàn cầu, NHESS 2024](https://nhess.copernicus.org/articles/24/309/2024/) | Làm được với khoảng 40–60 cơn bão; nhân rộng sang nước khác là việc cần làm tiếp |
| Mưa do bão ở Việt Nam | [Chọn thành viên dự báo tập hợp ECMWF cho bão Molave, arXiv](https://arxiv.org/html/2509.08277v2) | Mưa bão ở Việt Nam được nghiên cứu theo hướng hậu xử lý dự báo số trị |
| Mưa miền Trung | [Ước lượng mưa bốn tỉnh ven biển miền Trung, PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12904594/) | Dữ liệu và biến cho mưa miền núi |
| Mưa bão bằng ML (tham chiếu) | [Random forest mưa bão 133 trạm Trung Quốc](https://mdpi-res.com/d_attachment/remotesensing/remotesensing-16-02207/article_deploy/remotesensing-16-02207.pdf) | Mẫu phương pháp dự báo mưa bão theo điểm |
| Hậu xử lý mưa cực đoan ở Việt Nam | [SOLA](https://www.jstage.jst.go.jp/article/sola/advpub/0/advpub_2025-034/_article/-char/en) | RF và XGBoost cho mưa cực đoan theo 7 vùng khí hậu |
| Suy yếu sau đổ bộ (liên quan) | [Physics-informed xLSTM](https://scholar.hit.edu.cn/en/publications/a-physics-informed-deep-learning-framework-for-the-tropical-cyclo/), [Atmosphere 2023](https://doi.org/10.3390/atmos14020253) | Cường độ sau đổ bộ phụ thuộc đất–biển, lớp phủ |

**Điều em rút ra để làm theo:**
1. Làm **phân loại "mưa vượt ngưỡng"** là chính, hồi quy chỉ là phụ (mô hình 510 làm hai giai đoạn).
2. Cỡ chục cơn bão vẫn làm được nhưng phải **dùng ít biến và mô hình đơn giản**; không bắt chước 40 biến của mô hình 510.
3. Luôn có baseline: tần suất lịch sử theo tỉnh, quy tắc theo khoảng cách tới tâm bão, và mưa vừa rơi.
4. **Không tốn công chỉnh tham số**; dành thời gian cho baseline, chia theo cơn bão và giải thích.
5. **Cố định quy trình đánh giá trước khi chạy**; báo PR-AUC, Brier skill score, độ trúng top-k, và kết quả theo vùng khí hậu.
6. Dùng **dữ liệu toàn cầu** để quy trình tái lập được; nêu rõ input là quan sát tại thời điểm dự báo, không phải dự báo.
7. Biến địa hình theo hướng đón gió mới là **giả thuyết từ tin tức**, chưa có nguồn khoa học.

## 7. Kết quả dự kiến

**Sản phẩm**
1. Bộ dữ liệu (cơn bão × thời điểm × tỉnh) đã xử lý và mã nguồn tái lập.
2. Mô hình xác suất mưa cực đoan theo tỉnh, đã hiệu chỉnh nếu đủ mẫu.
3. Bảng so sánh mô hình với baseline, đánh giá theo cơn bão.
4. Phân tích SHAP về vai trò địa hình và đặc trưng bão.
5. Bản đồ và bảng xếp hạng tỉnh nguy cơ cho một số cơn bão điển hình.
6. Báo cáo NCKH.

**Kết quả hợp lý để kỳ vọng** (không hứa con số vì chưa có dữ liệu):
- Tốt hơn baseline tần suất lịch sử và quy tắc theo khoảng cách.
- Biến quan trọng nhiều khả năng là khoảng cách tới tâm bão, cường độ bão, địa hình (giả thuyết cần kiểm chứng).
- Kết quả kém chắc chắn (khoảng tin cậy rộng) vì ít cơn bão.

**Không kỳ vọng:** vượt dự báo mưa của cơ quan khí tượng; dự báo thiệt hại thật; dự báo khi bão còn cách đất liền từ 500 km trở lên.

## 8. Tính khả thi, hạn chế và rủi ro

| Rủi ro | Cách giảm |
|---|---|
| Số cơn bão độc lập không nhiều (213 nhóm; phần kiểm tra chỉ 48) | Mô hình đơn giản, ít biến, chia theo nhóm bão, báo cáo khoảng tin cậy |
| Mưa không đồng nghĩa với thiệt hại | Gọi đúng tên là "mức nguy hiểm"; mở rộng sang thiệt hại nếu có dữ liệu |
| IMERG là ước lượng vệ tinh, sai số ở vùng núi | Đối chiếu với tài liệu, nêu hạn chế; nếu xin được mưa trạm thì đối chiếu |
| Gió giật ERA5 là dữ liệu tái phân tích, không phải đo trực tiếp; gió 10 m bị làm phẳng (khoảng 40% gió tâm bão ở bão Kajiki) | Chỉ dùng gió làm đầu ra phụ để xếp hạng tỉnh; nêu rõ hạn chế; nếu xin được số đo gió trạm thì đối chiếu |
| Ở xa bờ, mưa lớn trong 24 giờ tới có thể chưa do bão hoặc chưa đến | Báo thêm kết quả theo khoảng cách tâm bão |
| Tỉnh sau sáp nhập rộng, mưa trung bình làm mờ mưa cục bộ | Thêm nhãn phụ phân vị 90; giữ ô lớn nhất trong bảng |
| Mô hình dùng đường đi và cường độ quan sát, không dự báo đường đi | Nêu rõ; hướng phát triển là ghép với dự báo quỹ đạo của cơ quan khí tượng |

**Hướng mở rộng: gắn với thiệt hại (nếu có dữ liệu).** Theo kiểu mô hình 510. Chỉ làm sau khi kiểm tra DesInventar: bao nhiêu bản ghi là bão, đơn vị địa lý, các trường (người chết, nhà hỏng, diện tích lúa), mức đầy đủ. Dữ liệu dừng ở 2019, thiếu các cơn bão gần đây. Chưa kiểm tra điều khoản sử dụng.

## 9. Kế hoạch thực hiện

| Bước | Việc | Trạng thái |
|---|---|---|
| 1 | Xin ý kiến thầy/cô về hướng đề tài (mục 11) | **Chờ ý kiến** |
| 2 | Tải dữ liệu gốc, đếm cơn bão, chốt thời điểm dự báo | Đã làm (4/12) |
| 3 | Gộp theo tỉnh, tạo bảng mẫu, ghi tệp chia phần | Đã làm cho 1998–2019 |
| 4 | Khảo sát dữ liệu (EDA), chốt `R*`; gửi thầy/cô kết quả baseline và logistic (khoảng 28/12–3/1) | Chưa làm |
| 5 | LightGBM, random forest; gửi thầy/cô lần hai (khoảng 11–17/1); chạy test một lần | Chưa làm |
| 6 | SHAP, phân tích các cơn bão điển hình, viết báo cáo | Chưa làm |
| 7 | (Tùy chọn) kiểm tra DesInventar, mở rộng sang thiệt hại | Chưa làm |

## 10. Tình trạng hiện tại

| Hạng mục | Trạng thái |
|---|---|
| Hướng đề tài, input và output | Đã chốt các lựa chọn cho bước chạy thử, chờ ý kiến thầy/cô |
| Rà soát tài liệu khoa học | Xong ở mức đoạn trích; **chưa đọc toàn văn** |
| Khung dự án, môi trường Python | Xong |
| Tài khoản Google Earth Engine | Xong, đã kiểm tra truy cập |
| Kéo dữ liệu | Đã tải đủ dữ liệu gốc (4/12/2026) |
| Đếm cơn bão | Đã đếm sơ bộ bằng đoạn mã tạm |
| Bảng mẫu 1998–2019 | Đã tạo |
| EDA, huấn luyện, đánh giá | Mới có bảng đếm; chưa huấn luyện |
| Khung mã `src/forecasting/` | Là khung chung, **chưa chỉnh** cho mẫu (cơn bão, tỉnh) |

Các lớp của dự án (luồng từ dữ liệu đến báo cáo):

```
LỚP 1  DỮ LIỆU     data/raw  ->  data/interim  ->  data/processed
          |
LỚP 2  XỬ LÝ       scripts/cao_du_lieu/, scripts/xu_ly/, src/forecasting/data, src/forecasting/features
          |
LỚP 3  MÔ HÌNH     src/forecasting/models, scripts/train.py  ->  models/, experiments/
          |
LỚP 4  ĐÁNH GIÁ    scripts/evaluate.py, src/forecasting/metrics.py  ->  results/
          |
LỚP 5  BÁO CÁO     reports/, docs/, skills/, log_action/
```

Hiện lớp 1 đã có dữ liệu gốc, lớp 2 mới có tập lệnh tải dữ liệu. Lớp 3 và 4 chưa làm; lớp 5 đã có.

## 11. Xin được thầy/cô góp ý

1. **Hướng đề tài:** có chấp nhận dự báo **mức nguy hiểm (mưa)**, không phải thiệt hại?
2. **Số cơn bão ít:** 213 nhóm bão giai đoạn 1998–2025, trong đó phần kiểm tra 48. Thầy/cô thấy chấp nhận được không?
3. **Định nghĩa "ảnh hưởng nặng":** em đề xuất mưa tích lũy 24–72 giờ làm đầu ra chính và gió giật ERA5 làm đầu ra phụ (không gộp thành một chỉ số). Thầy/cô có đồng ý không, và có nguồn số đo gió tại trạm để đối chiếu không?
4. **Thời điểm dự báo:** em dự báo mỗi 6 giờ khi tâm bão cách đất liền dưới 500 km. Bán kính này có hợp lý không?
5. **Dữ liệu thiệt hại:** thầy/cô có hướng xin số liệu thiệt hại từ cơ quan quản lý thiên tai để mở rộng không?
6. **Ngưỡng mưa cực đoan:** em tạm dùng 100 mm/24 giờ cho mưa trung bình tỉnh (34 tỉnh), phụ là phân vị 90. Nên theo tiêu chuẩn nào để thống nhất với cơ quan khí tượng?
7. **Chỉ số chính:** Brier skill score so với cách đoán theo khoảng cách có phù hợp không?

## 12. Phụ lục: cài đặt và quy tắc làm việc

```bash
make setup      # tạo môi trường ảo .venv và cài thư viện
make test       # chạy kiểm thử cho khung chung
```

Để chạy lệnh lấy mưa IMERG mẫu cần tài khoản Google Earth Engine đã xác thực:

```bash
.venv/bin/earthengine authenticate
.venv/bin/python scripts/cao_du_lieu/fetch_imerg_sample.py
```

Lưu ý: tệp `scripts/cao_du_lieu/fetch_imerg_sample.py` đang ghi cứng mã project Earth Engine của người đề xuất; người khác cần thay bằng project của mình. Các lệnh `make train` và `make evaluate` thuộc khung chuỗi thời gian cũ, **chưa dùng được** cho bài toán này.

**Quy tắc nghiên cứu:**
- Chia dữ liệu theo **nhóm bão**, không theo dòng.
- Luôn so với baseline trước khi kết luận; báo cáo khoảng tin cậy.
- Dữ liệu gốc lưu ở `data/raw/`, không sửa tay; mỗi lần tải ghi nguồn, ngày và phiên bản vào `docs/02_du_lieu/nguon_du_lieu.md`.
- Đặt seed và lưu cấu hình mỗi lần chạy vào `experiments/`.
