# Khái niệm học máy dùng trong dự án

**Chưa huấn luyện mô hình nào.**

Tệp này giải thích các khái niệm học máy mà dự án dùng, dành cho người thực hiện, giảng viên hướng dẫn và trợ lý AI. Mỗi khái niệm trả lời hai câu: nó là gì, và dự án dùng nó thế nào. Khái niệm thời tiết: xem [thư mục 00](../00_khai_niem_thoi_tiet/README.md). Chỉ số đánh giá: xem [chi_so_danh_gia.md](chi_so_danh_gia.md).

Mục ghi **đề xuất** hoặc **chưa chốt** chưa được dùng như kết luận.

## 1. Bài toán dưới dạng học máy

Đây là bài toán **phân loại có giám sát**: mô hình học từ các cơn bão đã xảy ra, trong đó đã biết nơi nào mưa lớn, rồi ước lượng cho một cơn bão khác.

| Khái niệm | Là gì | Trong dự án |
|---|---|---|
| Mẫu | Một dòng dữ liệu | Bộ ba (cơn bão, thời điểm dự báo `t`, tỉnh). `t` là các mốc 6 giờ mà tâm bão cách đất liền Việt Nam dưới 500 km ([định nghĩa chuẩn](../04_bai_toan_va_mo_hinh/input_output.md#3-thời-điểm-dự-báo-và-cơn-bão-được-xét), **đã chốt**) |
| Đặc trưng | Cột đầu vào | Bão và diễn biến bão, khoảng cách tâm bão tới đất liền Việt Nam và tới tỉnh, hướng tương đối, địa hình, khí quyển, độ ẩm đất, mưa 24 giờ trước `t`, tháng. Danh sách **chưa chốt**, xem [input](../04_bai_toan_va_mo_hinh/input_output.md#4-input) |
| Nhãn | Điều cần dự báo | Mưa tích lũy của tỉnh trong khoảng thời gian tới có vượt ngưỡng hay không (1 hoặc 0). Phụ: gió giật |
| Đầu ra | Giá trị mô hình trả về | Xác suất từ 0 đến 1, dùng để xếp hạng các tỉnh |

Ví dụ một mẫu (**số liệu giả**):

| Cơn bão | Thời điểm | Tỉnh | Khoảng cách tâm bão tới tỉnh | Độ cao trung bình | Nhãn: mưa 24 giờ tới trên 100 mm | Xác suất dự báo |
|---|---|---|---|---|---|---|
| Bão A | t | Tỉnh X | 80 km | 350 m | 1 | 0,72 |

Ngưỡng mưa và gió giật: xem [mốc của dự án](../00_khai_niem_thoi_tiet/don_vi_va_nguong.md#6-mốc-của-dự-án).

**Xác suất** 0,72 nghĩa là: trong nhiều trường hợp được dự báo như vậy, kỳ vọng khoảng 72% thật sự vượt ngưỡng. Mô hình chỉ đạt được điều này nếu được **hiệu chỉnh** tốt, và phải kiểm tra chứ không mặc nhiên đúng.

## 2. Baseline

Chi tiết: [climatology theo tỉnh](mo_hinh_climatology.md), [khoảng cách tới tâm bão](mo_hinh_khoang_cach.md).

**Baseline** là cách dự báo đơn giản dùng làm mốc so sánh. Mô hình học máy chỉ có giá trị khi tốt hơn baseline trên dữ liệu chưa học.

| Baseline | Cách dự báo | Trả lời câu hỏi |
|---|---|---|
| **Climatology theo tỉnh** | Xác suất của một tỉnh bằng tỷ lệ mẫu vượt ngưỡng của tỉnh đó trong phần dữ liệu học | Mô hình có hơn việc chỉ biết "tỉnh này hay mưa lớn" không? |
| **Khoảng cách tới tâm bão** | Xác suất chỉ phụ thuộc khoảng cách: càng gần tâm bão càng cao | Mô hình có hơn việc chỉ biết "bão đang ở đâu" không? |

- Climatology **không nhìn vào cơn bão hiện tại**, nên khá dễ vượt qua. Baseline khoảng cách khó hơn.
- **Đề xuất:** luôn so với cả hai.
- Cả hai chỉ được tính từ phần dữ liệu học.
- **Chưa chốt:** công thức của baseline khoảng cách; cách xử lý tỉnh có rất ít mẫu vượt ngưỡng trong climatology.

## 3. Ba mô hình

Chi tiết: [logistic regression](mo_hinh_logistic_regression.md), [random forest](mo_hinh_random_forest.md), [LightGBM](mo_hinh_lightgbm.md).

| Mô hình | Cách hoạt động | Điểm mạnh | Điểm yếu |
|---|---|---|---|
| **Logistic regression** | Cộng các đặc trưng theo trọng số rồi đổi tổng thành xác suất | Đơn giản, đọc được hệ số, ổn định khi ít dữ liệu | Khó nắm quan hệ cong và tương tác giữa các biến nếu không tự tạo thêm biến |
| **Random forest** | Nhiều cây quyết định, mỗi cây học trên một mẫu ngẫu nhiên của dữ liệu, lấy trung bình | Nắm được quan hệ phức tạp, ít phải chỉnh | Mô hình nặng, khó đọc trực tiếp |
| **LightGBM** | Gradient boosting: các cây nhỏ nối tiếp nhau, cây sau sửa sai số của các cây trước | Thường mạnh trên dữ liệu dạng bảng | Dễ quá khớp nếu không giới hạn |

- **Cây quyết định** là chuỗi câu hỏi có/không, ví dụ "khoảng cách tới tâm bão dưới 150 km?", kết thúc bằng một xác suất.
- **Regularization** là hình phạt cho hệ số quá lớn trong logistic regression, để mô hình bớt bám vào nhiễu.
- Logistic regression cần đưa các đặc trưng về cùng thang đo (chuẩn hóa) khi dùng regularization. Hai mô hình cây không cần.

Mô hình nào là mô hình chính được quyết định ở thư mục `04_bai_toan_va_mo_hinh`.

## 4. Quá khớp và dữ liệu ít

**Quá khớp** là khi mô hình thuộc lòng dữ liệu học, kể cả nhiễu, nên điểm trên dữ liệu học cao nhưng trên dữ liệu mới thấp.

Dự án dễ gặp quá khớp vì **số cơn bão ít**: 265 cơn có ít nhất một thời điểm dự báo trong mùa 1998–2025 (đếm sơ bộ, giữ mọi cường độ), gộp các cơn chồng thời gian còn 213 nhóm ([chia tập](../02_du_lieu/chia_tap.md)). Một cơn bão sinh ra rất nhiều dòng, nhưng các tỉnh và thời điểm trong cùng cơn bão rất giống nhau. Vì vậy thêm dòng **không** đồng nghĩa với thêm thông tin độc lập.

Cách hạn chế: dùng ít đặc trưng, mô hình đơn giản, giới hạn độ sâu và số cây, yêu cầu mỗi lá có đủ nhiều mẫu.

## 5. Sự kiện hiếm

Số mẫu vượt ngưỡng mưa ít hơn nhiều so với số mẫu không vượt (đếm tạm 1998–2019: trung bình tỉnh trên 100 mm khoảng 1,5% số dòng).

- Một mô hình luôn đoán "không" vẫn đúng ở phần lớn mẫu, nên **không dùng accuracy**.
- **Trọng số lớp** là cách bắt mô hình coi trọng mẫu hiếm hơn khi học. Nó làm xác suất bị đẩy cao hơn thực tế. **Đề xuất:** mặc định không dùng; nếu thử thì phải hiệu chỉnh lại xác suất và so với bản không dùng.
- Không tạo mẫu giả (ví dụ SMOTE): mẫu nội suy giữa các cơn bão không bảo đảm hợp lý về vật lý.

## 6. Chia dữ liệu và rò rỉ

| Khái niệm | Là gì |
|---|---|
| Train | Phần dùng để học |
| Validation | Phần dùng để chọn thiết lập và ngưỡng xác suất. Dự án **đề xuất** không tách khối riêng mà dùng kiểm chứng chéo trên phần train |
| Test | Phần để đánh giá cuối, chỉ dùng một lần |
| GroupKFold theo cơn bão | Kiểm chứng chéo (luân phiên đổi phần học và phần kiểm tra) mà mọi dòng của một cơn bão nằm trong cùng một phần. Dự án **đề xuất** khóa nhóm là mã nhóm bão: hai cơn có thời điểm dự báo cách nhau không quá 96 giờ chung một nhóm ([chia tập](../02_du_lieu/chia_tap.md#1-đề-xuất)) |
| Rò rỉ dữ liệu | Thông tin của phần kiểm tra, hoặc thông tin chưa có tại thời điểm dự báo, lọt vào lúc học, làm kết quả đẹp giả |

Ví dụ rò rỉ trong dự án:

- Chia ngẫu nhiên theo dòng: cùng một cơn bão vừa nằm ở train vừa ở test.
- Dùng đặc trưng lấy từ sau thời điểm dự báo `t`, ví dụ khoảng cách tới điểm đổ bộ (trước khi bão vào bờ chưa biết) hoặc cường độ cực đại cả đời bão.
- Tính climatology, chuẩn hóa hoặc ngưỡng bách phân vị trên toàn bộ dữ liệu.

Trước khi kết luận về mô hình, chạy [danh sách kiểm tra rò rỉ](../../skills/kiem-tra-ro-ri/SKILL.md).

## 7. SHAP

**SHAP** chia một dự báo thành phần đóng góp của từng đặc trưng: đặc trưng nào đẩy xác suất lên, đặc trưng nào kéo xuống so với mức trung bình.

- Dùng để hiểu mô hình và phát hiện điều bất thường, ví dụ một biến không hợp lý lại đóng góp lớn.
- SHAP giải thích **mô hình**, không chứng minh **nguyên nhân** ngoài thực tế.
- Khi các đặc trưng tương quan mạnh (độ cao trung bình và độ cao tối đa), phần đóng góp bị chia giữa chúng, nên đọc theo nhóm.

## 8. Quy tắc cần bám theo khi viết mã

Phần này tóm tắt cho người viết mã và trợ lý AI.

| Quy tắc | Trạng thái |
|---|---|
| Chia theo cơn bão và nhóm bão chồng thời gian (khóa là mã nhóm, không phải `SID`), không theo dòng | Đề xuất |
| `t` là mốc 6 giờ có tâm bão cách đất liền Việt Nam dưới 500 km; không dùng mốc đổ bộ `t0` | Đã chốt |
| Đặc trưng chỉ dùng thông tin có tại hoặc trước `t` | Đề xuất |
| Mọi thống kê học từ dữ liệu chỉ tính trên train | Đề xuất |
| Tập test chỉ dùng một lần ở cuối | Đề xuất |
| So với cả ba baseline; chỉ số chính là Brier skill score so với baseline khoảng cách | Đã chốt |
| Kiểm chứng chéo lồng nhau | Đã chốt |
| Không báo accuracy, không dùng SMOTE | Đề xuất |
| Mặc định không dùng trọng số lớp | Đề xuất |

Mã trong `src/forecasting/` hiện vẫn là khung dự báo chuỗi thời gian, **chưa** làm theo các quy tắc trên.

## Lịch sử phiên bản

**Phiên bản hiện tại: 3.1.** Mỗi lần sửa nội dung phải tăng số phiên bản, cập nhật dòng này và thêm một dòng vào đầu bảng.

| Phiên bản | Ngày | Nội dung thay đổi |
|---|---|---|
| 3.1 | 2026-12-04 | Bỏ đảo xa phía nam khỏi phép đo (số mẫu mới) và đưa địa hình, ERA5, độ ẩm đất vào bảng mẫu |
| 3.0 | 2026-12-04 | Vùng 500 km, số cơn mới; chốt baseline, chỉ số chính, kiểm chứng lồng nhau |
| 2.1 | 2026-12-04 | Theo chia tập 2.0: 182 nhóm, quy tắc gộp 96 giờ |
| 2.0 | 2026-12-04 | Đồng bộ thời điểm dự báo theo vùng 200 km, số cơn bão, đặc trưng và khóa chia nhóm |
| 1.1 | 2026-12-04 | Thêm liên kết tới các tệp mô hình |
| 1.0 | 2026-12-04 | Bỏ nhãn nháp sau khi góp ý |
| 0.1 | 2026-12-04 | Bản nháp đầu tiên |
