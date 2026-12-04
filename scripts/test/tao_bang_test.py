"""Tạo bảng mẫu mùa test 2020–2025 bằng đúng mã của mùa học, thêm mưa 6 giờ trước và mưa dự báo GEFS vận hành.

Giao thức: docs/test/01_giao_thuc_test.md. Bước này đọc dữ liệu mùa test nên phải bật rõ bằng --mo-test.
Script không in thống kê nào về nhãn.

Chạy từ thư mục gốc:
    .venv/bin/python scripts/test/tao_bang_test.py --mo-test
"""
import argparse
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts" / "xu_ly"))

from forecasting.bao import gefs  # noqa: E402
from forecasting.bao.atmosphere import Atmosphere, DailyGrid, SoilMoisture  # noqa: E402
from forecasting.bao.rain import RainStore  # noqa: E402
from forecasting.bao.storms import load_tracks  # noqa: E402
from forecasting.bao.table import build_table  # noqa: E402
from forecasting.utils import load_config  # noqa: E402
from process_data import IBTRACS, RAW, load_provinces  # noqa: E402
from them_mua_6h import compute_past_6h  # noqa: E402

OUT = ROOT / "data" / "processed" / "bang_test_2020_2025.csv.gz"
GEFS_DIR = RAW / "gefs_van_hanh"
SUB_LAT = np.where((gefs.LAT >= 5) & (gefs.LAT <= 30))[0]
SUB_LON = np.where((gefs.LON >= 100) & (gefs.LON <= 115))[0]


def gefs_features(times, cfg):
    """Mưa GEFS 24 giờ từ t theo tỉnh: trung bình và lớn nhất trên ô của tỉnh; kèm phiên bản bản phát."""
    provinces = load_provinces(cfg, (gefs.LAT[SUB_LAT], gefs.LON[SUB_LON]))
    masks = provinces.masks(gefs.LAT[SUB_LAT], gefs.LON[SUB_LON])
    if not all(m.any() for m in masks):
        raise ValueError("Có tỉnh không có ô GEFS")
    cache, rows = {}, []
    for t in times:
        t = pd.Timestamp(t).to_pydatetime()
        issue = gefs.issue_time(t)
        path = GEFS_DIR / str(issue.year) / f"apcp_{issue:%Y%m%d}00_c00.grib2"
        if path not in cache:
            cache.clear()
            cache[path] = gefs.six_hour_fields(path)
        total = gefs.window_total(cache[path], gefs.lead_start(t))[np.ix_(SUB_LAT, SUB_LON)]
        rows.append(pd.DataFrame({"t": t, "tinh": provinces.names,
                                  "gefs_tb": [total[m].mean() for m in masks],
                                  "gefs_max": [total[m].max() for m in masks],
                                  "gefs_ban": "v12" if issue.date() >= datetime(2020, 9, 23).date() else "v11"}))
    return pd.concat(rows, ignore_index=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mo-test", action="store_true", help="xác nhận mở dữ liệu mùa test theo giao thức")
    ap.add_argument("--config", default=str(ROOT / "configs" / "bao.yaml"))
    args = ap.parse_args()
    if not args.mo_test:
        raise SystemExit("Bước này đọc dữ liệu mùa test. Chạy lại với --mo-test nếu đúng ý.")
    cfg = load_config(args.config)
    m = cfg["mau"]
    q = cfg["nhan"]["phan_vi_phu"]

    times = pd.read_csv(ROOT / "data" / "interim" / "moc_du_bao.csv", parse_dates=["t"])
    times = times[times.SEASON.between(*m["mua_test"])].reset_index(drop=True)
    rain = RainStore(RAW / "imerg_luoi")
    provinces = load_provinces(cfg, rain.grid())
    tracks = load_tracks(IBTRACS, m["mua_bao"])
    terrain = pd.read_csv(ROOT / "data" / "interim" / "dia_hinh_tinh.csv")
    if list(terrain.tinh) != list(provinces.names):
        raise ValueError("Bảng địa hình không cùng thứ tự tỉnh")
    sources = (Atmosphere(DailyGrid(RAW / "era5_luoi", "era5"), provinces),
               SoilMoisture(DailyGrid(RAW / "era5land_luoi", "era5land"), provinces))
    print(f"Tạo bảng: {times.SID.nunique()} cơn, {len(times)} mốc", flush=True)

    def step(i, n, *_):
        if i % 100 == 0 or i == n:
            print(f"  {i}/{n} mốc", flush=True)

    table = build_table(times, tracks, provinces, rain, cfg, step, sources, terrain)
    unique_t = sorted(table.t.unique())
    print("Mưa 6 giờ trước và GEFS...", flush=True)
    past6 = compute_past_6h(unique_t, provinces, rain, q)
    table = table.merge(past6, on=["t", "tinh"], how="left", validate="many_to_one")
    table = table.merge(gefs_features(unique_t, cfg), on=["t", "tinh"], how="left", validate="many_to_one")

    train_cols = pd.read_csv(ROOT / cfg["huan_luyen_huong2"]["bang"], nrows=0).columns
    missing = [c for c in train_cols if c not in table.columns and not c.startswith(("h2_", "h2c_"))]
    if missing:
        raise ValueError(f"Bảng test thiếu cột của bảng học: {missing}")
    if table.mua_bao.min() < m["mua_test"][0]:
        raise ValueError("Bảng test có mùa học")
    if table[["gefs_tb", "gefs_max"]].isna().any().any():
        raise ValueError("Thiếu mưa GEFS")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_name(OUT.name + ".part")
    table.to_csv(tmp, index=False, float_format="%.4f", compression={"method": "gzip", "mtime": 0})
    tmp.replace(OUT)
    meta = {"bang": OUT.name, "so_dong": len(table), "so_cot": table.shape[1], "so_con": int(table.sid.nunique()),
            "so_moc": len(unique_t), "dong_gefs_v11": int((table.gefs_ban == "v11").sum()),
            "ma_bam_sha256": hashlib.sha256(OUT.read_bytes()).hexdigest(),
            "tao_luc": datetime.now().isoformat(timespec="seconds")}
    OUT.with_name("bang_test_2020_2025.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
