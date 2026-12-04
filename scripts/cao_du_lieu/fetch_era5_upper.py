"""Tải dữ liệu khí quyển trên cao ERA5 (850 và 700 hPa) cho mùa học 1998–2019 từ Google Earth Engine.

Chạy từ thư mục gốc (chỉ sau khi đã xác nhận nguồn với người dùng):
    .venv/bin/python scripts/cao_du_lieu/fetch_era5_upper.py --thu   # chạy thử 2 ngày
    .venv/bin/python scripts/cao_du_lieu/fetch_era5_upper.py         # toàn bộ ngày bão mùa học 1998–2019

Chỉ tải các ngày cần cho mùa học 1998–2019 (không tải mùa test 2020–2025).
"""
import argparse
import csv
import hashlib
import io
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

import ee
import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
OUT_DIR = RAW / "era5_tren_cao_luoi"
PROJECT = os.environ.get("EE_PROJECT", "gen-lang-client-0832930909")
HIGH_VOLUME = "https://earthengine-highvolume.googleapis.com"
WORKERS = 8
FILL = -9999.0

BANDS = [
    "relative_humidity_850hPa",
    "u_component_of_wind_850hPa",
    "v_component_of_wind_850hPa",
    "relative_humidity_700hPa",
    "u_component_of_wind_700hPa",
    "v_component_of_wind_700hPa",
]

GRID_ERA5 = {
    "dimensions": {"width": 39, "height": 69},
    "affineTransform": {"scaleX": 0.25, "shearX": 0, "translateX": 101.375,
                        "shearY": 0, "scaleY": -0.25, "translateY": 24.125},
    "crsCode": "EPSG:4326",
}

lock = threading.Lock()


def grid_centers(grid):
    t, d = grid["affineTransform"], grid["dimensions"]
    lon = t["translateX"] + t["scaleX"] * (np.arange(d["width"]) + 0.5)
    lat = t["translateY"] + t["scaleY"] * (np.arange(d["height"]) + 0.5)
    return lon, lat


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def record(path, source):
    manifest = RAW / "manifest.csv"
    row = [path.relative_to(ROOT).as_posix(), source,
           datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), path.stat().st_size, sha256(path)]
    with lock:
        new = not manifest.exists()
        with open(manifest, "a", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            if new:
                w.writerow(["tep", "nguon", "luc_tai_utc", "byte", "sha256"])
            w.writerow(row)


def fetch_day(day):
    out = OUT_DIR / str(day.year) / f"era5_upper_{day:%Y%m%d}.npz"
    if out.exists():
        return "bo_qua"
    out.parent.mkdir(parents=True, exist_ok=True)
    col = ee.ImageCollection("ECMWF/ERA5/HOURLY_PRESSURE_LEVELS").filterDate(
        day.strftime("%Y-%m-%d"), (day + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    )
    imgs = col.toList(24)
    n_hrs = imgs.size().getInfo()
    if n_hrs == 0:
        raise RuntimeError(f"Không có ảnh ERA5 pressure levels cho ngày {day} trên GEE")
    lon, lat = grid_centers(GRID_ERA5)
    vals = np.full((24, len(BANDS), len(lat), len(lon)), FILL, dtype=np.float32)
    hours = np.arange(24, dtype=np.int32)
    for h in range(n_hrs):
        img = ee.Image(imgs.get(h)).select(BANDS).unmask(FILL)
        for attempt in range(4):
            try:
                raw = ee.data.computePixels({"expression": img, "fileFormat": "NPY", "grid": GRID_ERA5})
                arr = np.load(io.BytesIO(raw))
                for b_idx, b_name in enumerate(BANDS):
                    vals[h, b_idx] = arr[b_name].astype(np.float32)
                break
            except Exception:
                if attempt == 3:
                    raise
                time.sleep(2 ** attempt)
    tmp = out.with_name(out.name + ".part.npz")
    np.savez_compressed(tmp, lon=lon, lat=lat, gio_utc=hours, bien=np.array(BANDS), gia_tri=vals)
    tmp.replace(out)
    record(out, "ECMWF/ERA5/HOURLY_PRESSURE_LEVELS (850, 700 hPa)")
    return "tai"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--thu", action="store_true", help="chỉ tải 2 ngày để kiểm tra")
    ap.add_argument("--bang", default=str(ROOT / "data" / "processed" / "bang_mau_1998_2019.csv.gz"))
    args = ap.parse_args()

    table = pd.read_csv(args.bang, usecols=["mua_bao", "t"], parse_dates=["t"])
    table = table[table["mua_bao"].between(1998, 2019)]
    days = sorted({pd.Timestamp(t).date() for t in table["t"].unique()})
    if args.thu:
        days = days[:2]

    ee.Initialize(project=PROJECT, opt_url=HIGH_VOLUME)
    print(f"Tổng số ngày cần tải (mùa học 1998–2019): {len(days)}")
    done = 0
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        futs = {ex.submit(fetch_day, d): d for d in days}
        for fut in as_completed(futs):
            fut.result()
            done += 1
            if done % 25 == 0 or done == len(days):
                print(f"  Tiến độ: {done}/{len(days)}", flush=True)


if __name__ == "__main__":
    main()
