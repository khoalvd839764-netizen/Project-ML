# Tài liệu tham khảo

Cập nhật: 2026-12-02.

**Lưu ý quan trọng:** mọi mục dưới đây ghi từ **đoạn trích trong kết quả tìm kiếm**, chưa mở và đọc toàn văn. Trước khi trích dẫn cần mở từng bài để kiểm tra kết quả, dữ liệu và định dạng trích dẫn chuẩn. Nhiều mục là bản thảo (preprint), chưa phản biện.

Ưu tiên đọc: **A** đọc ngay, **B** khi viết phần liên quan, **C** tham khảo.

## Bài học rút ra từ tài liệu và cách làm theo

Cột "Chắc chắn": **Cao** = nhiều nguồn cùng ý hoặc nguồn rõ; **Vừa** = một nguồn, từ đoạn trích; **Giả thuyết** = suy luận của tôi, chưa có nguồn khoa học đỡ.

### Thiết kế mô hình

| # | Rút ra (nguồn) | Làm theo thế nào trong đề tài | Chắc chắn |
|---|---|---|---|
| 1 | Mô hình dự báo thiệt hại do bão chia **hai giai đoạn**: trước hết phân loại xem thiệt hại có vượt 10% không, rồi mới ước lượng mức (bản lưới của mô hình 510, [NHESS 2024](https://nhess.copernicus.org/articles/24/309/2024/)) | Mô hình chính là **phân loại "mưa vượt ngưỡng `R*`"**. Hồi quy lượng mưa chỉ làm phần phụ nếu đủ mẫu | Vừa |
| 2 | Mô hình 510 huấn luyện trên khoảng 39 đến hơn 60 cơn bão, nên số cơn bão cỡ chục vẫn làm được (cùng nguồn) | Không bỏ đề tài vì ít cơn bão, nhưng **dùng ít biến hơn** (15–25) và mô hình đơn giản. Đoạn trích không cho biết họ kiểm soát quá khớp thế nào, cần đọc toàn văn | Vừa |
| 3 | Mô hình 510 được so với một **baseline vật lý đơn giản** (đường cong gió–thiệt hại) và học máy tốt hơn nó (cùng nguồn) | Ngoài climatology theo tỉnh, luôn có **baseline quy tắc theo khoảng cách và cường độ bão**. Nếu học máy không thắng baseline này thì phải nói thẳng | Vừa |
| 4 | "Mô hình không thể tốt hơn thông tin nguy cơ đưa vào"; bản vận hành thay thông tin lịch sử lúc đổ bộ bằng **dự báo ECMWF** (cùng nguồn) | Input hiện dùng đường đi và cường độ **quan sát** tại `t0`, nêu rõ trong bài. Hướng mở rộng: thay bằng dự báo của cơ quan khí tượng | Vừa |
| 5 | Bản toàn cầu dùng **dữ liệu có sẵn toàn cầu** để dễ chuyển sang nước khác; các tác giả nêu nhân rộng ở nước khác là việc cần làm tiếp (cùng nguồn) | Đề tài chỉ dùng IBTrACS, IMERG, ERA5, DEM (đều toàn cầu), nên có thể ghi là **quy trình tái lập được** và áp dụng thử cho Việt Nam | Vừa |
| 6 | Hiệu chỉnh mưa cực đoan ở Việt Nam bằng **random forest và XGBoost**, huấn luyện 2001–2014 rồi kiểm tra 2015–2023, kết quả theo **7 vùng khí hậu** ([SOLA](https://www.jstage.jst.go.jp/article/sola/advpub/0/advpub_2025-034/_article/-char/en)) | Dùng ít nhất **hai loại cây** để so sánh; chia theo thời gian (cơn bão năm gần nhất làm test); **báo cáo kết quả theo vùng khí hậu**, không chỉ gộp chung | Vừa |
| 7 | Nghiên cứu mưa bão Molave 2020 so với mưa vệ tinh GSMaP ở mốc **12 và 24 giờ** ([arXiv](https://arxiv.org/html/2509.08277v2)) | Cân nhắc thêm mốc **12 giờ** (mưa tập trung sớm sau đổ bộ). Dùng sản phẩm mưa vệ tinh làm chuẩn là thông lệ, nhưng phải ghi sai số của IMERG | Vừa |
| 8 | Ước lượng mưa ở bốn tỉnh miền Trung dùng kiến trúc **ba tầng phân loại** và gặp khó ở vùng núi ([PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12904594/), [VNU](https://js.vnu.edu.vn/EES/article/view/5325/4251)) | Phân loại **mức mưa** (nhẹ, to, cực đoan) thay vì hồi quy số mm; nêu hạn chế vùng núi. Nếu xin được mưa trạm thì **đối chiếu IMERG** với trạm | Vừa |
| 9 | Random forest dự báo mưa ngày do bão tại 133 trạm ở Trung Quốc ([Remote Sensing 2024](https://mdpi-res.com/d_attachment/remotesensing/remotesensing-16-02207/article_deploy/remotesensing-16-02207.pdf)) | Random forest là **đối chứng hợp lý** cho LightGBM. Cần đọc bài để xem họ chọn đặc trưng bão nào | Vừa |
| 10 | Nhiều bộ dữ liệu bảng: **baseline đơn giản hoặc GBDT chỉnh nhẹ** là đủ, chỉnh tham số tỉ mỉ ít giá trị ([arXiv](https://arxiv.org/html/2305.02997v4), [arXiv](https://arxiv.org/html/2408.14817v1)) | **Không tốn công chỉnh tham số.** Dùng cấu hình nhỏ cố định, dành thời gian cho baseline, kiểm chứng và giải thích | Cao |

### Đặc trưng

| # | Rút ra (nguồn) | Làm theo thế nào | Chắc chắn |
|---|---|---|---|
| 11 | Suy yếu sau đổ bộ phụ thuộc **gió ban đầu, thời gian trên đất liền, mặt nạ đất–biển, lớp phủ**; địa hình và lớp phủ cần được xét ([xLSTM](https://scholar.hit.edu.cn/en/publications/a-physics-informed-deep-learning-framework-for-the-tropical-cyclo/), [Atmosphere 2023](https://doi.org/10.3390/atmos14020253)) | Giữ **gió cực đại, khí áp tại `t0`**, khoảng cách tới bờ. Cân nhắc **lớp phủ đất** (ESA WorldCover qua Earth Engine) làm biến phụ | Vừa |
| 12 | Mô hình 510 dùng khoảng 40 biến thuộc **nguy cơ, dễ bị tổn thương, năng lực ứng phó, phơi nhiễm** | Đề tài chỉ làm **nguy cơ** (bão, địa hình, độ ẩm đất). Dễ bị tổn thương và phơi nhiễm chỉ thêm khi mở rộng sang thiệt hại | Vừa |
| 13 | Tin tức nói dãy Trường Sơn đóng vai trò rào chắn, tăng đối lưu, kéo dài mưa miền Trung ([VnExpress](https://e.vnexpress.net/news/news/environment/south-central-vietnam-reels-from-worst-flooding-in-half-a-century-4985488.html)) | Thêm biến **địa hình theo hướng đón gió** (độ cao tăng dọc hướng gió tới). **Đây là giả thuyết từ tin tức**, cần tìm bài khoa học trước khi tuyên bố trong báo cáo | Giả thuyết |

### Đánh giá và giải thích

| # | Rút ra (nguồn) | Làm theo thế nào | Chắc chắn |
|---|---|---|---|
| 14 | Sự kiện cực đoan nên đánh giá bằng **đường cong precision–recall** và Brier skill score; recall có thể đạt tối đa chỉ bằng cách luôn đoán lớp hiếm ([GraphCast](https://arxiv.org/pdf/2212.12794), [arXiv](https://arxiv.org/pdf/2303.08736), [arXiv](https://arxiv.org/pdf/2001.08712)) | Báo **PR-AUC, Brier skill score, độ trúng top-k**; không báo accuracy; luôn đi kèm baseline | Cao |
| 15 | **Cách chọn quy trình đánh giá có thể đổi thứ hạng mô hình**; dự báo hậu xử lý vẫn chưa hiệu chỉnh tốt ở vùng cực đoan ([arXiv](https://arxiv.org/pdf/2610.31237), [arXiv](https://arxiv.org/pdf/2209.04872)) | **Cố định quy trình đánh giá trước khi chạy** (cách chia, chỉ số, ngưỡng), không đổi sau khi thấy kết quả. Vẽ đường cong hiệu chỉnh kèm khoảng tin cậy, không ép hiệu chỉnh khi mẫu quá ít | Vừa |
| 16 | SHAP được dùng để giải thích mô hình nhiệt và cực đoan ([PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12650741/), [XAI4Extremes](https://arxiv.org/pdf/2503.08163)) | Dùng SHAP; **kiểm tra tương quan giữa các biến địa hình** (độ cao trung bình và tối đa) và gộp nhóm khi diễn giải, vì SHAP chia điểm lung tung giữa các biến tương quan (đây là hiểu biết chung của tôi, không phải kết luận của các bài này) | Vừa |

### Giới hạn khi mở rộng sang dự báo trước đổ bộ

| # | Rút ra (nguồn) | Làm theo thế nào | Chắc chắn |
|---|---|---|---|
| 17 | Mô hình AI thời tiết có sai số **quỹ đạo** ngang mô hình số trị nhưng **cường độ** còn yếu, thiên lệch thấp ([TCBench](https://arxiv.org/html/2601.23268v1), [DeMaria và cộng sự](https://www.arxiv.org/pdf/2409.06735)) | Khi mở rộng, **không dùng cường độ thô từ mô hình AI** làm input. Dùng dự báo chính thức hoặc hiệu chỉnh. Lý do thêm để hiện giờ dùng cường độ quan sát | Vừa |

### Không nên làm theo

- **Không tuyên bố vượt dự báo của cơ quan khí tượng** hay mô hình số trị. Các bài trên đều coi dự báo số trị là chuẩn.
- **Không dùng deep learning hay mô hình nền tảng** với cỡ chục đến một trăm cơn bão. Các bài cho thấy cây tăng cường là đủ.
- **Không chia dữ liệu theo dòng.** Các tỉnh của cùng một cơn bão tương quan mạnh.
- **Không gọi kết quả là "dự báo thiệt hại"**: đề tài đo mưa, không đo thiệt hại.
- **Không dùng 40 biến** như mô hình 510 khi chỉ có chục cơn bão, trừ khi đã đọc kỹ cách họ kiểm soát quá khớp.

### Việc đọc toàn văn cần làm trước khi áp dụng

1. [NHESS 2024, mô hình 510](https://nhess.copernicus.org/articles/24/309/2024/): cách chọn biến, cách kiểm soát quá khớp, cách chia dữ liệu theo cơn bão, chỉ số đánh giá.
2. [Random forest mưa bão Trung Quốc](https://mdpi-res.com/d_attachment/remotesensing/remotesensing-16-02207/article_deploy/remotesensing-16-02207.pdf): đặc trưng bão và cách xử lý mưa.
3. [SOLA](https://www.jstage.jst.go.jp/article/sola/advpub/0/advpub_2025-034/_article/-char/en): cách chọn ngưỡng cực đoan và đánh giá theo vùng.
4. Tìm thêm một bài khoa học về ảnh hưởng của Trường Sơn đến mưa bão để thay cho nguồn tin tức ở mục 13.

## 1. Dự báo tác động và thiệt hại do bão bằng học máy

| Bài | Nội dung (từ đoạn trích) | Dùng để | Ưu tiên |
|---|---|---|---|
| [Mô hình 510 và bản toàn cầu, NHESS 2024](https://nhess.copernicus.org/articles/24/309/2024/) | Mô hình học máy dự báo thiệt hại nhà cửa do bão ở Philippines; bản toàn cầu bằng XGBoost trên lưới dùng 39 cơn bão 2006–2020, hai giai đoạn (có vượt 10% thiệt hại không, rồi mức). Các tác giả nêu nhân rộng sang nước khác là việc cần làm tiếp | Mẫu thiết kế biến và đánh giá; cho thấy ít cơn bão vẫn làm được; hướng mở rộng sang thiệt hại | A |
| [UNDRR, dự báo dựa trên tác động cho bão ở Philippines](https://www.undrr.org/quick/95780) | Dùng mô hình làm ngưỡng kích hoạt hành động sớm | Bối cảnh ứng dụng | C |

## 2. Mưa do bão và mưa cực đoan ở Việt Nam

| Bài | Nội dung | Dùng để | Ưu tiên |
|---|---|---|---|
| [Chọn thành viên dự báo tập hợp ECMWF cho mưa bão, bão Molave 2020, arXiv](https://arxiv.org/html/2509.08277v2) | Dùng cây quyết định và so khớp mẫu hình chọn thành viên dự báo, so với mưa quan sát GSMaP | Cho thấy mưa bão ở Việt Nam đang được nghiên cứu theo hướng hậu xử lý dự báo số trị, không phải mô hình theo tỉnh | A |
| [Ước lượng mưa bốn tỉnh ven biển miền Trung, PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12904594/) | Dùng Himawari-8, ERA5, DEM và mưa trạm, giai đoạn 2019–2023 | Biến và dữ liệu cho mưa miền núi | B |
| [Hiệu chỉnh dự báo mưa cực đoan Việt Nam, SOLA](https://www.jstage.jst.go.jp/article/sola/advpub/0/advpub_2025-034/_article/-char/en) | RF và XGBoost hậu xử lý ECMWF, 7 vùng khí hậu, huấn luyện 2001–2014, kiểm tra 2015–2023 | Mẫu chia dữ liệu và đánh giá | A |
| [Random forest mưa bão tại 133 trạm Trung Quốc, Remote Sensing 2024](https://mdpi-res.com/d_attachment/remotesensing/remotesensing-16-02207/article_deploy/remotesensing-16-02207.pdf) | Dự báo mưa ngày của bão theo trạm | Mẫu phương pháp tham chiếu | A |
| [VNU, ước lượng mưa nhiều tầng cho miền Trung](https://js.vnu.edu.vn/EES/article/view/5325/4251) | Nêu khó khăn ước lượng mưa lớn ở vùng núi | Bối cảnh | C |
| [VnExpress, lũ lịch sử miền Trung nam](https://e.vnexpress.net/news/news/environment/south-central-vietnam-reels-from-worst-flooding-in-half-a-century-4985488.html) | Bản tin: dãy Trường Sơn đóng vai trò rào chắn, tăng đối lưu và kéo dài mưa | Động cơ cho đặc trưng địa hình. **Là tin tức, không phải tài liệu khoa học** | C |

## 3. Suy yếu và cường độ bão sau đổ bộ (liên quan)

| Bài | Nội dung | Dùng để | Ưu tiên |
|---|---|---|---|
| [Physics-informed xLSTM cho suy yếu sau đổ bộ](https://scholar.hit.edu.cn/en/publications/a-physics-informed-deep-learning-framework-for-the-tropical-cyclo/) | Đông và Đông Nam Á; các yếu tố chính: gió ban đầu, thời gian sau đổ bộ, mặt nạ đất–biển, lớp phủ | Đặc trưng cường độ và đất–biển | B |
| [Atmosphere 2023, suy giảm hàm mũ](https://doi.org/10.3390/atmos14020253) | Mô hình suy giảm hàm mũ cho bão ở Trung Quốc, địa hình và lớp phủ cần được xét | Nền tảng cho đặc trưng cường độ | B |
| [TCBench](https://arxiv.org/html/2601.23268v1), [DeMaria và cộng sự](https://www.arxiv.org/pdf/2409.06735) | Mô hình AI thời tiết có sai số quỹ đạo ngang mô hình số trị nhưng cường độ còn yếu | Lý do không tự dự báo quỹ đạo; hạn chế khi dùng dự báo AI làm đầu vào sau này | B |

## 4. Dữ liệu bảng ít mẫu

| Bài | Nội dung | Dùng để | Ưu tiên |
|---|---|---|---|
| [Khi nào mạng nơ-ron thắng cây tăng cường](https://arxiv.org/html/2305.02997v4) | Ở nhiều bộ dữ liệu, baseline đơn giản hoặc GBDT chỉnh nhẹ là đủ | Biện minh mô hình đơn giản | A |
| [Benchmark học máy và học sâu trên dữ liệu bảng](https://arxiv.org/html/2408.14817v1) | XGBoost thắng các mô hình học sâu | Biện minh LightGBM | B |
| [TabArena](https://arxiv.org/html/2506.16791v2) | Mô hình nền tảng bảng tốt hơn ở dữ liệu rất nhỏ | Giới hạn kết luận | C |

## 5. Đánh giá sự kiện hiếm và xác suất

| Bài | Nội dung | Dùng để | Ưu tiên |
|---|---|---|---|
| [GraphCast](https://arxiv.org/pdf/2212.12794) | Sự kiện cực đoan theo ngưỡng, đánh giá bằng đường cong PR và SEDI | Cách đánh giá | B |
| [Hậu xử lý chỉ số nóng bức](https://arxiv.org/pdf/2001.08712) | Brier score, hiệu chỉnh | Đánh giá xác suất | B |
| [Kiểm chứng có trọng số](https://arxiv.org/pdf/2209.04872) | Hậu xử lý vẫn chưa hiệu chỉnh tốt ở vùng cực đoan | Hạn chế hiệu chỉnh | C |

## 6. Giải thích mô hình

| Bài | Nội dung | Dùng để | Ưu tiên |
|---|---|---|---|
| [XAI4Extremes](https://arxiv.org/pdf/2503.08163) | Giải thích sau huấn luyện cho tiền thân sự kiện cực đoan | Phương pháp giải thích | B |
| [XGBoost và SHAP, Hàn Quốc](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12650741/) | Mẫu dùng SHAP trên dữ liệu khí tượng | Mẫu SHAP | C |

## 7. Chưa tìm thấy (khoảng trống, cần tra thêm)

- Mô hình học máy xác suất mưa cực đoan theo tỉnh khi bão đổ bộ Việt Nam, dùng thông số bão và địa hình.
- Mô hình dự báo thiệt hại do bão theo tỉnh cho Việt Nam theo kiểu 510.
- Phân tích SHAP về vai trò địa hình Việt Nam (dãy Trường Sơn) với mưa bão.
- Đây là kết quả của tìm kiếm nhanh, **không đủ để khẳng định "chưa ai làm"**. Cần tìm thêm bằng Google Scholar, tạp chí trong nước (Tạp chí Khí tượng Thủy văn, VNU), và bằng tiếng Việt trước khi viết "điểm mới".
