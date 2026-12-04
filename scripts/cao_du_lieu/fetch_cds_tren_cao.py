"""Hướng 4: ERA5 trên cao (850 và 700 hPa) từ Copernicus CDS, vùng 100–120°Đ, 5–35°B.

Việc người dùng tự làm trước:
    1. Đăng ký tại cds.climate.copernicus.eu, chấp nhận điều khoản bộ "ERA5 hourly data on pressure levels".
    2. Lưu khóa API vào ~/.cdsapirc theo hướng dẫn trên trang hồ sơ (không để khóa trong thư mục dự án).
    3. .venv/bin/pip install cdsapi

Chạy từ thư mục gốc:
    .venv/bin/python scripts/cao_du_lieu/fetch_cds_tren_cao.py --uoc-tinh
    .venv/bin/python scripts/cao_du_lieu/fetch_cds_tren_cao.py --thu        # một tháng
    .venv/bin/python scripts/cao_du_lieu/fetch_cds_tren_cao.py              # mùa học
    thêm --mua-test cho dữ liệu gốc mùa 2020–2025
    thêm --gop-nam để gộp các tháng còn thiếu của một năm vào một yêu cầu: ít lần xếp hàng hơn,
    nhưng phải lấy dư ngày (CDS nhận danh sách tháng và ngày rồi lấy mọi tổ hợp), tải khoảng gấp 4

    thêm --song-song 4 để chạy tối đa 4 yêu cầu cùng lúc (không cao hơn, tránh dồn máy chủ)

Mỗi tháng một tệp NetCDF trong data/raw/era5_tren_cao_cds/ (khi gộp: mỗi năm một tệp *_gop.nc,
tên kèm các tháng có trong tệp). Chạy lại sẽ bỏ qua tháng đã có.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from itertools import groupby
from pathlib import Path

from ngay_tai import ROOT, VUNG_RONG, moc_du_bao, ngay_quan_trac

OUT = ROOT / "data" / "raw" / "era5_tren_cao_cds"
DATASET = "reanalysis-era5-pressure-levels"
BIEN = ["specific_humidity", "u_component_of_wind", "v_component_of_wind"]
MUC = ["850", "700"]
GIO = ["00:00", "06:00", "12:00", "18:00"]


def yeu_cau(year, days):
    """Yêu cầu cho các ngày của một năm. CDS lấy mọi tổ hợp tháng × ngày trong danh sách."""
    (a, b), (c, d) = VUNG_RONG["lon"], VUNG_RONG["lat"]
    return {"product_type": ["reanalysis"], "variable": BIEN, "pressure_level": MUC,
            "year": [str(year)], "month": sorted({f"{x.month:02d}" for x in days}),
            "day": sorted({f"{x.day:02d}" for x in days}),
            "time": GIO, "area": [d, a, c, b], "data_format": "netcdf", "download_format": "unarchived"}


def theo_thang(days):
    return [(key, list(group)) for key, group in groupby(days, lambda x: (x.year, x.month))]


def thang_da_co(root=OUT):
    """Các (năm, tháng) đã nằm trong một tệp tải xong, kể cả tệp gộp."""
    done = set()
    for path in Path(root).rglob("era5_tren_cao_*.nc"):
        stamp = path.stem[len("era5_tren_cao_"):]
        if stamp.endswith("_gop"):
            year, months = stamp[:4], stamp[5:-4].split("-")
            done.update((int(year), int(m)) for m in months)
        else:
            done.add((int(stamp[:4]), int(stamp[4:6])))
    return done


def cong_viec(days, done, gop_nam=False):
    """Danh sách (năm, tên tệp, ngày) còn phải tải."""
    left = [(key, group) for key, group in theo_thang(days) if key not in done]
    if not gop_nam:
        return [(y, f"era5_tren_cao_{y}{m:02d}.nc", group) for (y, m), group in left]
    jobs = []
    for year, items in groupby(left, lambda item: item[0][0]):
        items = list(items)
        months = "-".join(f"{key[1]:02d}" for key, _ in items)
        jobs.append((year, f"era5_tren_cao_{year}_{months}_gop.nc", [x for _, group in items for x in group]))
    return jobs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--uoc-tinh", action="store_true")
    ap.add_argument("--thu", action="store_true")
    ap.add_argument("--mua-test", action="store_true")
    ap.add_argument("--gop-nam", action="store_true", help="một yêu cầu cho mỗi năm, tải dư ngày")
    ap.add_argument("--song-song", type=int, default=1, choices=range(1, 5), help="số yêu cầu cùng lúc, tối đa 4")
    args = ap.parse_args()
    days = ngay_quan_trac(moc_du_bao(args.mua_test))
    months = theo_thang(days)
    values = len(days) * len(GIO) * len(BIEN) * len(MUC) * 81 * 121
    print(f"{len(days)} ngày trong {len(months)} tháng, ước {values * 2 / 1e9:.1f}–{values * 4 / 1e9:.1f} GB (chưa thử)")
    if args.uoc_tinh:
        return
    if not (Path.home() / ".cdsapirc").exists():
        raise SystemExit("Chưa có ~/.cdsapirc. Xem hướng dẫn ở đầu tệp.")
    try:
        import cdsapi
    except ImportError:
        raise SystemExit("Chưa cài cdsapi: .venv/bin/pip install cdsapi")
    import fetch_raw as f

    jobs = cong_viec(days, thang_da_co(), args.gop_nam)
    jobs = jobs[:1] if args.thu else jobs
    print(f"Còn {len(jobs)} yêu cầu, chạy {args.song_song} cùng lúc", flush=True)

    def one(job):
        year, name, group = job
        path = OUT / str(year) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + ".part")
        # Mỗi luồng một client; ẩn thanh tiến độ để các dòng không chồng nhau
        client = cdsapi.Client(progress=args.song_song == 1)
        client.retrieve(DATASET, yeu_cau(year, group), str(tmp))
        tmp.replace(path)
        f.record(path, f"CDS {DATASET} (850, 700 hPa)")
        return path

    failed = []
    pool = ThreadPoolExecutor(max_workers=args.song_song)
    futures = {pool.submit(one, job): job for job in jobs}
    try:
        for i, done in enumerate(as_completed(futures), 1):
            if done.exception():
                failed.append((futures[done][1], str(done.exception())[:200]))
                print(f"  lỗi {i}/{len(jobs)} {failed[-1][0]}: {failed[-1][1]}", flush=True)
            else:
                path = done.result()
                print(f"  xong {i}/{len(jobs)} {path.name}: {path.stat().st_size / 1e6:.1f} MB", flush=True)
    finally:
        pool.shutdown(wait=False, cancel_futures=True)
    if failed:
        raise SystemExit(f"{len(failed)} yêu cầu lỗi. Chạy lại để tải tiếp.")


if __name__ == "__main__":
    main()
