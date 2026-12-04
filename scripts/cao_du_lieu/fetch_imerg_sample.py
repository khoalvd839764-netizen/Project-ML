"""Lấy thử mưa tích lũy IMERG sau thời điểm đổ bộ t0 cho vài tỉnh (mẫu nhỏ để kiểm tra pipeline).

Chạy từ thư mục gốc:
    .venv/bin/python scripts/cao_du_lieu/fetch_imerg_sample.py

Thời gian IMERG theo UTC. Mỗi ảnh IMERG V07 là 30 phút, đơn vị mm/giờ, nên mm = tổng * 0,5.
"""
import csv
import sys
from datetime import datetime, timedelta
from pathlib import Path

import ee

ROOT = Path(__file__).resolve().parents[2]
PROJECT = "gen-lang-client-0832930909"

STORM = "KAJIKI_2025"
T0 = datetime(2025, 8, 25, 9, 0)  # điểm đầu tiên có DIST2LAND = 0 trong IBTrACS (UTC)
PROVINCES = ["Ha Tinh", "Nghe An", "Thanh Hoa", "Quang Binh", "Quang Tri", "Ha Noi City", "Ho Chi Minh City"]
WINDOWS = [24, 48, 72]
OUT = ROOT / "data" / "raw" / "imerg" / f"{STORM.lower()}_imerg_tinh.csv"


def main() -> None:
    ee.Initialize(project=PROJECT)
    fc = (
        ee.FeatureCollection("FAO/GAUL/2015/level1")
        .filter(ee.Filter.eq("ADM0_NAME", "Viet Nam"))
        .filter(ee.Filter.inList("ADM1_NAME", PROVINCES))
    )
    found = sorted(fc.aggregate_array("ADM1_NAME").getInfo())
    missing = set(PROVINCES) - set(found)
    print("tỉnh tìm thấy:", found)
    if missing:
        print("KHÔNG tìm thấy:", sorted(missing))

    imerg = ee.ImageCollection("NASA/GPM_L3/IMERG_V07").select("precipitation")
    reducer = ee.Reducer.mean().combine(ee.Reducer.max(), sharedInputs=True)

    rows = []
    for h in WINDOWS:
        start, end = T0, T0 + timedelta(hours=h)
        coll = imerg.filterDate(start.isoformat(), end.isoformat())
        n_images = coll.size().getInfo()
        total = coll.sum().multiply(0.5).rename("mua_mm")  # mm
        stats = total.reduceRegions(collection=fc, reducer=reducer, scale=11132)
        for f in stats.getInfo()["features"]:
            p = f["properties"]
            rows.append(
                {
                    "bao": STORM,
                    "t0_utc": T0.isoformat(sep=" "),
                    "moc_gio": h,
                    "tinh": p["ADM1_NAME"],
                    "so_anh_imerg": n_images,
                    "mua_tb_mm": round(p["mean"], 1) if p.get("mean") is not None else None,
                    "mua_max_mm": round(p["max"], 1) if p.get("max") is not None else None,
                }
            )
        print(f"xong mốc {h} giờ ({n_images} ảnh)")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("đã lưu:", OUT.relative_to(ROOT), f"({len(rows)} dòng)")


if __name__ == "__main__":
    sys.exit(main())
