# Mô hình và công nghệ cho huấn luyện

Trạng thái: **đề xuất** (2026-12-02), dựa trên tìm kiếm tài liệu nhanh, chưa đọc toàn văn. Chi tiết bài báo: [../reports/02_tai_lieu_tham_khao.md](../reports/02_tai_lieu_tham_khao.md).

## 1. Đặc điểm của bài toán quyết định lựa chọn

- Mẫu là **(cơn bão, thời điểm dự báo, tỉnh)**; dự báo được cập nhật mỗi vài giờ (đề xuất 6 giờ). Số mẫu độc lập thực sự là **số cơn bão**, khoảng 115 trong giai đoạn 1998–2025 (đếm sơ bộ). Các tỉnh trong cùng một cơn bão tương quan mạnh.
- Nhãn mưa cực đoan là sự kiện **hiếm** hơn nhiều so với "không".
- Cần **xếp hạng** tỉnh, không chỉ phân loại từng tỉnh.

Hệ quả: dùng **mô hình đơn giản, ít biến**, chia theo cơn bão, và báo cáo khoảng tin cậy.

## 2. Mô hình (theo thứ tự làm)

| Thứ tự | Mô hình | Vai trò | Lý do |
|---|---|---|---|
| 1 | Tần suất lịch sử theo tỉnh (climatology) | Baseline bắt buộc | Chuẩn để tính Brier skill score |
| 2 | Quy tắc theo khoảng cách tới tâm bão | Baseline vật lý đơn giản | Xác suất giảm theo khoảng cách; khó thắng hơn tưởng |
| 3 | Logistic regression có regularization | Mô hình đơn giản, giải thích được | Ổn định khi ít mẫu |
| 4 | **LightGBM nhỏ** (ít cây, giới hạn độ sâu) | **Mô hình chính** | Mạnh trên dữ liệu bảng, có SHAP; phải kiểm soát quá khớp |
| 5 | Random forest | So sánh | Thường ổn định khi ít mẫu |

**Không dùng:** mạng nơ-ron sâu, Transformer, mô hình nền tảng thời tiết (quá ít cơn bão), SMOTE (mẫu giả không có ý nghĩa vật lý khi mẫu là cơn bão).

Bằng chứng từ tài liệu: với nhiều bộ dữ liệu bảng, baseline đơn giản hoặc GBDT chỉnh nhẹ là đủ ([arXiv](https://arxiv.org/html/2305.02997v4)). Mô hình thiệt hại 510 cho thấy làm được với khoảng 40–60 cơn bão ([NHESS 2024](https://nhess.copernicus.org/articles/24/309/2024/)).

## 3. Kỹ thuật huấn luyện

| Vấn đề | Cách xử lý |
|---|---|
| Rò rỉ giữa các tỉnh và các thời điểm cập nhật cùng một cơn bão | **GroupKFold theo cơn bão**, không bao giờ chia theo dòng |
| Rò rỉ theo thời gian | Giữ các cơn bão của những năm gần nhất làm tập test, chạm một lần ở cuối |
| Ít cơn bão | Lặp lại kiểm chứng chéo, báo cáo trung bình và khoảng tin cậy; không dựa vào một lần chia |
| Quá khớp | Ít biến, giới hạn độ sâu và số cây, đặt hạng tối thiểu mẫu trên lá cao |
| Ca hiếm | Trọng số lớp |
| Ngưỡng xác suất | Chọn trên phần kiểm chứng theo mục tiêu |
| Hiệu chỉnh xác suất | Chỉ làm nếu đủ mẫu; với quá ít cơn bão thì báo cáo đường cong hiệu chỉnh có khoảng tin cậy và không ép hiệu chỉnh |
| Biến tương quan (độ cao trung bình, tối đa) | Kiểm tra tương quan, bỏ biến trùng lặp |

## 4. Chỉ số đánh giá

- Phân loại hiếm: **PR-AUC**, ROC-AUC, Brier score và **Brier skill score so với climatology theo tỉnh**.
- **Xếp hạng:** độ trúng top-k (trong k tỉnh mô hình xếp cao nhất, bao nhiêu tỉnh thật sự vượt ngưỡng), tương quan hạng (Spearman) giữa xác suất dự báo và mưa quan sát.
- Báo cáo **theo từng mốc** 24, 48, 72 giờ.
- Không báo độ chính xác (accuracy).

## 5. Công nghệ

| Hạng mục | Chọn | Trạng thái |
|---|---|---|
| Ngôn ngữ, môi trường | Python, `.venv` | Có (Python 3.14) |
| Dữ liệu | pandas, numpy | Đã cài |
| Học máy | scikit-learn, LightGBM | Đã cài (LightGBM 4.7.0) |
| Giải thích | SHAP | Đã cài (0.54.1) |
| Lấy và tính dữ liệu không gian | earthengine-api | Đã cài, đã xác thực |
| Dò điểm đổ bộ | geopandas, shapely | **Chưa cài**; cài khi cần, kiểm tra tương thích Python 3.14 |
| Biểu đồ và bản đồ | matplotlib | Đã cài |
| Demo (tùy chọn) | Streamlit | Chưa cài; làm sau cùng |
| Ghi thí nghiệm | Thư mục `experiments/` | Có |

## 6. Việc cần làm tiếp

- [ ] Mở rộng khung dự án: mẫu theo (cơn bão, tỉnh), GroupKFold theo cơn bão, chỉ số PR-AUC, Brier skill score và xếp hạng. Khung hiện tại là dự báo chuỗi thời gian cho hồi quy, cần đổi.
- [ ] Đọc toàn văn bài NHESS 2024 (mô hình 510) để học cách chọn biến và đánh giá.
- [ ] Cài geopandas và shapely khi làm bước dò điểm đổ bộ.
