"""Thêm biến hướng 2 (và bản đối chứng t - 12 giờ) vào bảng mẫu mùa học, tạo bản v3.

Chạy từ thư mục gốc:
    .venv/bin/python scripts/xu_ly/them_bien_huong2.py --thu    # 20 thời điểm, không ghi tệp
    .venv/bin/python scripts/xu_ly/them_bien_huong2.py

Không ghi đè bảng v2; không đọc dữ liệu mùa test.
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

from forecasting.bao.atmosphere import DailyGrid  # noqa: E402
from forecasting.bao.dataset import check_training_only  # noqa: E402
from forecasting.bao.huong2 import CONTROL, FEATURES, Surroundings, terrain_on_grid  # noqa: E402
from forecasting.utils import load_config  # noqa: E402
from them_mua_6h import load_provinces, read_limit  # noqa: E402

RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"


def build(cfg):
    store = DailyGrid(RAW / "era5rong_luoi", "era5rong", read_limit(cfg))
    lat, lon = store.grid()
    provinces = load_provinces(cfg, (lat, lon))
    height = terrain_on_grid(RAW / "dem_90m", lat, lon)
    return Surroundings(store, provinces, lat, lon, height, cfg["huong2"]), provinces


def compute(times, source, names, progress=True):
    frames = []
    for i, t in enumerate(times, 1):
        frame = pd.DataFrame(source.features(pd.Timestamp(t).to_pydatetime()))
        frame.insert(0, "tinh", names)
        frame.insert(0, "t", t)
        frames.append(frame)
        if progress and (i % 200 == 0 or i == len(times)):
            print(f"  {i}/{len(times)} thời điểm", flush=True)
    return pd.concat(frames, ignore_index=True)


def validate(old, new):
    columns = FEATURES + CONTROL
    if len(old) != len(new):
        raise ValueError(f"Số dòng lệch: cũ={len(old)}, mới={len(new)}")
    pd.testing.assert_frame_equal(old.reset_index(drop=True), new[old.columns].reset_index(drop=True))
    values = new[columns].to_numpy(dtype=float)
    if not np.isfinite(values).all():
        bad = new[columns].isna().sum()
        raise ValueError(f"Biến mới có giá trị thiếu: {bad[bad > 0].to_dict()}")
    for name in ("h2_am_300", "h2c_am_300"):
        if not new[name].between(0, 30).all():
            raise ValueError(f"{name} ngoài khoảng 0–30 g/kg")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=str(ROOT / "configs" / "bao.yaml"))
    ap.add_argument("--in-table", default=str(PROCESSED / "bang_mau_1998_2019_v2.csv.gz"))
    ap.add_argument("--out-table", default=str(PROCESSED / "bang_mau_1998_2019_v3.csv.gz"))
    ap.add_argument("--thu", action="store_true", help="tính 20 thời điểm, in tóm tắt, không ghi")
    args = ap.parse_args()
    cfg = load_config(args.config)
    in_path, out_path = Path(args.in_table), Path(args.out_table)
    if out_path.resolve() == in_path.resolve():
        raise ValueError("Không được ghi đè bảng cũ")

    old = pd.read_csv(in_path, parse_dates=["t"])
    check_training_only(old, cfg)
    times = sorted(old.t.unique())
    source, provinces = build(cfg)
    if args.thu:
        pick = [times[i] for i in np.linspace(0, len(times) - 1, 20).astype(int)]
        print(compute(pick, source, provinces.names, False)[FEATURES + CONTROL].describe().T.round(3).to_string())
        return
    print(f"Tính biến hướng 2 cho {len(times)} thời điểm...", flush=True)
    extra = compute(times, source, provinces.names)
    new = old.merge(extra, on=["t", "tinh"], how="left", validate="many_to_one")
    validate(old, new)

    tmp = out_path.with_name(out_path.name + ".part")
    new.to_csv(tmp, index=False, float_format="%.4f", compression={"method": "gzip", "mtime": 0})
    tmp.replace(out_path)
    meta = {
        "bang": out_path.name, "bang_goc": in_path.name, "so_dong": len(new), "so_cot": new.shape[1],
        "bien_moi": FEATURES, "bien_doi_chung": CONTROL,
        "ma_bam_bang_goc": hashlib.sha256(in_path.read_bytes()).hexdigest(),
        "ma_bam_sha256": hashlib.sha256(out_path.read_bytes()).hexdigest(),
        "tao_luc": datetime.now().isoformat(timespec="seconds"),
    }
    out_path.with_name(out_path.name.removesuffix(".csv.gz") + ".json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Đã ghi {out_path.name}: {len(new):,} dòng, {new.shape[1]} cột, sha256={meta['ma_bam_sha256'][:12]}")


if __name__ == "__main__":
    main()
