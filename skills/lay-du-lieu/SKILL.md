---
name: lay-du-lieu
description: Kéo dữ liệu bão, mưa, gió từ nguồn công khai vào data/raw và ghi nhật ký tải.
---

# Lấy dữ liệu

1. Tra nguồn trong [nguon_du_lieu.md](../../docs/02_du_lieu/nguon_du_lieu.md); đọc điều khoản sử dụng.
2. Với Earth Engine, xác thực một lần:

   ```bash
   .venv/bin/earthengine authenticate
   ```

3. Chạy tập lệnh từ thư mục gốc (đổi biến `PROJECT` sang project của bạn):

   ```bash
   .venv/bin/python scripts/cao_du_lieu/fetch_imerg_sample.py
   ```

   ```bash
   .venv/bin/python scripts/cao_du_lieu/fetch_era5_wind_sample.py
   ```

4. Kiểm tra: số ảnh đúng với cửa sổ thời gian (IMERG 48 ảnh cho 24 giờ), đủ tỉnh, đơn vị đúng, thời gian là UTC.
5. Ghi vào bảng nhật ký tải: nguồn, ngày, phiên bản, vùng và biến, đường dẫn.
6. Không sửa tay tệp trong `data/raw/`; không đưa dữ liệu lên git.
