"""Lấy thử gió ERA5 (gió 10 m và gió giật) quanh thời điểm đổ bộ của bão Kajiki 2025 theo tỉnh.

Mục đích: đo xem ERA5 "thấy" được bao nhiêu gió bão so với gió cực đại ở tâm bão (IBTrACS), để quyết
định có dùng gió làm đầu ra hay không.

Chạy từ thư mục gốc:
    .venv/bin/python scripts/cao_du_lieu/fetch_era5_wind_sample.py

Thời gian theo UTC. ERA5 trên Earth Engine: lưới 0,25°, hằng giờ.
"""
import csv
import sys
from datetime import datetime, timedelta
from pathlib import Path

import ee

ROOT = Path(__file__).resolve().parents[2]
PROJECT = "gen-lang-client-0832930909"

STORM = "KAJIKI_2025"
T0 = datetime(2025, 8, 25, 9, 0)
BEFORE_H, AFTER_H = 6, 24  # cửa sổ: từ t0 - 6 giờ đến t0 + 24 giờ
PROVINCES = ["Ha Tinh", "Nghe An", "Thanh Hoa", "Quang Binh", "Quang Tri", "Ha Noi City"]
OUT = ROOT / "data" / "raw" / "era5" / f"{STORM.lower()}_gio_era5_tinh.csv"


def main() -> None:
    ee.Initialize(project=PROJECT)
    fc = (
        ee.FeatureCollection("FAO/GAUL/2015/level1")
        .filter(ee.Filter.eq("ADM0_NAME", "Viet Nam"))
        .filter(ee.Filter.inList("ADM1_NAME", PROVINCES))
    )
    start = (T0 - timedelta(hours=BEFORE_H)).isoformat()
    end = (T0 + timedelta(hours=AFTER_H)).isoformat()
    ic = ee.ImageCollection("ECMWF/ERA5/HOURLY").filterDate(start, end)
    print("số ảnh ERA5:", ic.size().getInfo())

    def speed(img):
        u = img.select("u_component_of_wind_10m")
        v = img.select("v_component_of_wind_10m")
        return u.pow(2).add(v.pow(2)).sqrt().rename("gio_10m")

    v10_max = ic.map(speed).max().rename("gio_10m_max")
    gust_inst = ic.select("instantaneous_10m_wind_gust").max().rename("giat_tuc_thoi_max")
    gust_since = ic.select("wind_gust_since_previous_post_processing_10m").max().rename("giat_tich_luy_max")
    img = v10_max.addBands(gust_inst).addBands(gust_since)

    res = img.reduceRegions(collection=fc, reducer=ee.Reducer.max(), scale=27830).getInfo()["features"]
    rows = []
    for f in res:
        p = f["properties"]
        rows.append(
            {
                "bao": STORM,
                "cua_so_utc": f"{start} -> {end}",
                "tinh": p["ADM1_NAME"],
                "gio_10m_max_kmh": round(p["gio_10m_max"] * 3.6),
                "giat_tuc_thoi_max_kmh": round(p["giat_tuc_thoi_max"] * 3.6),
                "giat_tich_luy_max_kmh": round(p["giat_tich_luy_max"] * 3.6),
            }
        )
    rows.sort(key=lambda r: -r["giat_tich_luy_max_kmh"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r["tinh"], r["gio_10m_max_kmh"], r["giat_tuc_thoi_max_kmh"], r["giat_tich_luy_max_kmh"])
    print("đã lưu:", OUT.relative_to(ROOT))


if __name__ == "__main__":
    sys.exit(main())
