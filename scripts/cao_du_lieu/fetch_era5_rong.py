"""Hướng 2 và 3: ERA5 mặt đất trên vùng rộng (100–120°Đ, 5–35°B), mốc 00, 06, 12, 18 giờ UTC.

Chạy từ thư mục gốc (cần tài khoản Earth Engine đã xác thực):
    .venv/bin/python scripts/cao_du_lieu/fetch_era5_rong.py --uoc-tinh   # chỉ đếm, không tải
    .venv/bin/python scripts/cao_du_lieu/fetch_era5_rong.py --thu        # tải 2 ngày
    .venv/bin/python scripts/cao_du_lieu/fetch_era5_rong.py              # mùa học 1998–2019
    thêm --mua-test để tải dữ liệu gốc của mùa 2020–2025

Lưu data/raw/era5rong_luoi/<năm>/. Chạy lại sẽ bỏ qua ngày đã có.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed

from ngay_tai import VUNG_RONG, moc_du_bao, ngay_quan_trac

BANDS = ["u_component_of_wind_10m", "v_component_of_wind_10m", "dewpoint_temperature_2m",
         "temperature_2m", "mean_sea_level_pressure"]
HOURS = [0, 6, 12, 18]
BYTE_MOI_GIA_TRI = 3.0  # đo trên tệp ERA5 đã tải


def so_o():
    (a, b), (c, d) = VUNG_RONG["lon"], VUNG_RONG["lat"]
    return int(round((b - a) / 0.25) + 1) * int(round((d - c) / 0.25) + 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--uoc-tinh", action="store_true")
    ap.add_argument("--thu", action="store_true")
    ap.add_argument("--mua-test", action="store_true")
    args = ap.parse_args()
    days = ngay_quan_trac(moc_du_bao(args.mua_test))
    gb = len(days) * len(HOURS) * len(BANDS) * so_o() * BYTE_MOI_GIA_TRI / 1e9
    print(f"{len(days)} ngày, {so_o()} ô, ước khoảng {gb:.2f} GB")
    if args.uoc_tinh:
        return
    import ee
    import fetch_raw as f

    ee.Initialize(project=f.PROJECT, opt_url=f.HIGH_VOLUME)
    (a, b), (c, d) = VUNG_RONG["lon"], VUNG_RONG["lat"]
    grid = f.make_grid(0.25, a - 0.125, b + 0.125, c - 0.125, d + 0.125)

    def one(day):
        if not f.day_path("era5rong", day).exists():
            f.retry(lambda: f.fetch_hourly("era5rong", day, "ECMWF/ERA5/HOURLY", BANDS, grid, HOURS))

    days = days[:2] if args.thu else days
    failed = []
    with ThreadPoolExecutor(max_workers=f.WORKERS) as ex:
        jobs = {ex.submit(one, day): day for day in days}
        for i, job in enumerate(as_completed(jobs), 1):
            if job.exception():
                failed.append((jobs[job], str(job.exception())[:120]))
            if i % 25 == 0 or i == len(jobs):
                print(f"  {i}/{len(jobs)} ngày, lỗi {len(failed)}", flush=True)
    if failed:
        raise SystemExit(f"{len(failed)} ngày lỗi, ví dụ {failed[0]}. Chạy lại để tải tiếp.")


if __name__ == "__main__":
    main()
