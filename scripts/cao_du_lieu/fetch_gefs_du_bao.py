"""Hướng 5: mưa DỰ BÁO của GEFSv12 reforecast (NOAA, kho công khai trên AWS), bản phát 00 UTC, tới +48 giờ.

GIỚI HẠN: kho này chỉ có 2000–2019. Thiếu mùa 1998–1999 và toàn bộ mùa test 2020–2025.
Trước khi đưa vào mô hình cần có nguồn dự báo tương thích cho mùa test.

Chạy từ thư mục gốc:
    .venv/bin/python scripts/cao_du_lieu/fetch_gefs_du_bao.py --uoc-tinh   # đếm và đo một tệp mục lục
    .venv/bin/python scripts/cao_du_lieu/fetch_gefs_du_bao.py --thu        # tải 2 ngày
    .venv/bin/python scripts/cao_du_lieu/fetch_gefs_du_bao.py              # mọi ngày mùa học từ 2000

Chỉ tải đoạn đầu tệp GRIB2 (tới +48 giờ, lưới toàn cầu), lưu data/raw/gefs_du_bao/<năm>/ kèm tệp .idx.
"""
import argparse
import re
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

from ngay_tai import ROOT, moc_du_bao, ngay_phat_du_bao

GOC = "https://noaa-gefs-retrospective.s3.amazonaws.com/GEFSv12/reforecast"
OUT = ROOT / "data" / "raw" / "gefs_du_bao"
HEADERS = {"User-Agent": "research-data-fetch/1.0"}
TOI_GIO = 48


def url(day, bien):
    return f"{GOC}/{day.year}/{day:%Y%m%d}00/c00/Days%3A1-10/{bien}_{day:%Y%m%d}00_c00.grib2"


def byte_cuoi(idx_text, toi_gio=TOI_GIO):
    """Vị trí byte kết thúc (không gồm) của các bản tin có giờ kết thúc không quá toi_gio. None: cả tệp."""
    for line in idx_text.splitlines():
        parts = line.split(":")
        hours = re.findall(r"(\d+) hour", parts[5]) if len(parts) > 5 else []
        span = re.search(r"(\d+)(?:-(\d+))? hour", parts[5]) if len(parts) > 5 else None
        if hours and span and int(span.group(2) or span.group(1)) > toi_gio:
            return int(parts[1])
    return None


def lay(u, byte_range=None):
    headers = dict(HEADERS)
    if byte_range:
        headers["Range"] = f"bytes=0-{byte_range - 1}"
    r = requests.get(u, headers=headers, timeout=180)
    r.raise_for_status()
    return r.content


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--uoc-tinh", action="store_true")
    ap.add_argument("--thu", action="store_true")
    ap.add_argument("--bien", default="apcp_sfc", help="tên biến theo tên tệp của kho")
    args = ap.parse_args()
    days = ngay_phat_du_bao(moc_du_bao(False))
    days = [d for d in days if d.year <= 2019]
    sample = byte_cuoi(lay(url(days[len(days) // 2], args.bien) + ".idx").decode())
    print(f"{len(days)} ngày phát (2000–2019), mỗi tệp khoảng {sample / 1e6:.1f} MB, tổng khoảng {len(days) * sample / 1e9:.1f} GB")
    if args.uoc_tinh:
        return
    import fetch_raw as f

    def one(day):
        path = OUT / str(day.year) / f"{args.bien}_{day:%Y%m%d}00_c00.grib2"
        if path.exists():
            return
        idx = f.retry(lambda: lay(url(day, args.bien) + ".idx"))
        data = f.retry(lambda: lay(url(day, args.bien), byte_cuoi(idx.decode())))
        f.atomic_write(path.with_name(path.name + ".idx"), idx)
        f.atomic_write(path, data)
        f.record(path, f"NOAA GEFSv12 reforecast {args.bien} c00 00UTC, tới +{TOI_GIO} giờ")

    days = days[:2] if args.thu else days
    failed = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        jobs = {ex.submit(one, d): d for d in days}
        for i, job in enumerate(as_completed(jobs), 1):
            if job.exception():
                failed.append((jobs[job], str(job.exception())[:120]))
            if i % 25 == 0 or i == len(jobs):
                print(f"  {i}/{len(jobs)} ngày, lỗi {len(failed)}", flush=True)
    if failed:
        raise SystemExit(f"{len(failed)} ngày lỗi, ví dụ {failed[0]}. Chạy lại để tải tiếp.")


if __name__ == "__main__":
    main()
