"""Mưa dự báo GEFS VẬN HÀNH (NOAA, kho công khai noaa-gefs-pds trên AWS) cho mùa test 2020–2025.

Thành viên đối chứng, bản phát 00 UTC, chỉ lấy các bản tin mưa tích lũy 6 giờ tới +48 giờ
(0-6, 6-12, ..., 42-48), tải theo khoảng byte từ tệp mục lục.
- Từ ngày phát 2020-09-23: GEFSv12, lưới 0,25° (atmos/pgrb2sp25/gec00.t00z.pgrb2s.0p25.fFFF).
- Trước đó: GEFSv11, lưới 1° (pgrb2a/gec00.t00z.pgrb2afFF).

Chỉ tải dữ liệu gốc; không đọc nhãn mùa test.

Chạy từ thư mục gốc:
    .venv/bin/python scripts/cao_du_lieu/fetch_gefs_van_hanh.py --uoc-tinh
    .venv/bin/python scripts/cao_du_lieu/fetch_gefs_van_hanh.py --thu
    .venv/bin/python scripts/cao_du_lieu/fetch_gefs_van_hanh.py

Lưu data/raw/gefs_van_hanh/<năm>/apcp_<YYYYMMDD>00_c00.grib2 kèm .idx (chỉ các bản tin đã lấy).
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date

import requests

from ngay_tai import ROOT, moc_du_bao, ngay_phat_du_bao

GOC = "https://noaa-gefs-pds.s3.amazonaws.com"
OUT = ROOT / "data" / "raw" / "gefs_van_hanh"
HEADERS = {"User-Agent": "research-data-fetch/1.0"}
V12_FROM = date(2020, 9, 23)
LEADS = range(6, 49, 6)


def url(day, lead):
    if day >= V12_FROM:
        return f"{GOC}/gefs.{day:%Y%m%d}/00/atmos/pgrb2sp25/gec00.t00z.pgrb2s.0p25.f{lead:03d}"
    return f"{GOC}/gefs.{day:%Y%m%d}/00/pgrb2a/gec00.t00z.pgrb2af{lead:02d}"


def get(u, start=None, end=None):
    headers = dict(HEADERS)
    if start is not None:
        headers["Range"] = f"bytes={start}-{end - 1}"
    r = requests.get(u, headers=headers, timeout=180)
    r.raise_for_status()
    return r.content


def apcp_range(idx_text, lead):
    """Dòng mục lục và khoảng byte của bản tin mưa tích lũy (lead-6)-lead giờ."""
    lines = idx_text.splitlines()
    want = f"APCP:surface:{lead - 6}-{lead} hour acc"
    for i, line in enumerate(lines):
        if want in line:
            start = int(line.split(":")[1])
            end = int(lines[i + 1].split(":")[1]) if i + 1 < len(lines) else None
            return line, start, end
    raise ValueError(f"Không thấy {want}")


def plan(day):
    """[(dòng mục lục, url, byte đầu, byte cuối)] cho một ngày phát."""
    out = []
    for lead in LEADS:
        u = url(day, lead)
        line, start, end = apcp_range(get(u + ".idx").decode(), lead)
        if end is None:
            end = int(requests.head(u, headers=HEADERS, timeout=60).headers["Content-Length"])
        out.append((line, u, start, end))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--uoc-tinh", action="store_true")
    ap.add_argument("--thu", action="store_true")
    args = ap.parse_args()
    days = ngay_phat_du_bao(moc_du_bao(True))
    days = [d for d in days if d.year >= 2020]
    old = [d for d in days if d < V12_FROM]
    sizes = {name: sum(e - s for _, _, s, e in plan(d)) for name, d in (("v11", old[0]), ("v12", days[-1]))} if old \
        else {"v12": sum(e - s for _, _, s, e in plan(days[-1]))}
    total = len(old) * sizes.get("v11", 0) + (len(days) - len(old)) * sizes["v12"]
    print(f"{len(days)} ngày phát ({len(old)} ngày GEFSv11, {len(days) - len(old)} ngày GEFSv12); "
          f"mỗi ngày {', '.join(f'{k} {v / 1e6:.1f} MB' for k, v in sizes.items())}; tổng khoảng {total / 1e9:.2f} GB")
    if args.uoc_tinh:
        return
    import fetch_raw as f

    def one(day):
        path = OUT / str(day.year) / f"apcp_{day:%Y%m%d}00_c00.grib2"
        if path.exists():
            return
        parts = f.retry(lambda: plan(day))
        data, idx = b"", []
        for line, u, start, end in parts:
            fields = line.split(":")
            fields[1] = str(len(data))
            idx.append(":".join(fields))
            data += f.retry(lambda: get(u, start, end))
        f.atomic_write(path.with_name(path.name + ".idx"), ("\n".join(idx) + "\n").encode())
        f.atomic_write(path, data)
        version = "GEFSv12 0,25°" if day >= V12_FROM else "GEFSv11 1°"
        f.record(path, f"NOAA GEFS vận hành {version}, APCP 6 giờ, c00 00UTC, tới +48 giờ")

    days = days[:1] + days[-1:] if args.thu else days
    failed = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        jobs = {ex.submit(one, d): d for d in days}
        for i, job in enumerate(as_completed(jobs), 1):
            if job.exception():
                failed.append((jobs[job], str(job.exception())[:120]))
            if i % 20 == 0 or i == len(jobs):
                print(f"  {i}/{len(jobs)} ngày, lỗi {len(failed)}", flush=True)
    if failed:
        raise SystemExit(f"{len(failed)} ngày lỗi, ví dụ {failed[0]}. Chạy lại để tải tiếp.")


if __name__ == "__main__":
    main()
