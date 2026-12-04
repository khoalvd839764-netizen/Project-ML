"""Bổ sung mưa 6 giờ trước t (và biến trên cao nếu có) vào bảng mẫu mùa học, tạo bản v2.

Chạy từ thư mục gốc:
    .venv/bin/python scripts/xu_ly/them_mua_6h.py

Không ghi đè data/processed/bang_mau_1998_2019.csv.gz; không đọc dữ liệu mùa test.
"""
import argparse
import hashlib
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from forecasting.bao.atmosphere import DailyGrid, UpperAtmosphere  # noqa: E402
from forecasting.bao.geo import Provinces  # noqa: E402
from forecasting.bao.rain import RainStore  # noqa: E402
from forecasting.utils import load_config  # noqa: E402

RAW = ROOT / "data" / "raw"


def read_limit(cfg):
    """Mốc chặn đọc mưa/khí quyển: đầu năm test cộng cửa sổ nhãn dài nhất."""
    return datetime(cfg["mau"]["mua_test"][0], 1, 1) + timedelta(hours=max(cfg["nhan"]["cua_so_gio"]))


def load_provinces(cfg, grid):
    b = cfg["ranh_gioi"]
    return Provinces(
        RAW / "ranh_gioi" / f"gaul{b['ban']}_vietnam_tinh.geojson",
        b["cot_ten"],
        *grid,
        b["kinh_do_toi_da"],
        b["thua_dinh"],
        (b["dao_xa_nam"]["vi_do_duoi"], b["dao_xa_nam"]["kinh_do_tren"]),
    )


def compute_past_6h(times, provinces, rain, q):
    """Tính mua_truoc6_tb và mua_truoc6_max cho từng cặp (t, tinh) từ [t-6h, t)."""
    rows = []
    n = len(provinces.names)
    for t_val in times:
        t_dt = pd.Timestamp(t_val).to_pydatetime()
        grid = rain.window(t_dt - timedelta(hours=6), 6)
        vals = np.full((n, 3), np.nan) if grid is None else provinces.stats(grid, q)
        rows.append(pd.DataFrame({
            "t": t_val,
            "tinh": provinces.names,
            "mua_truoc6_tb": vals[:, 0],
            "mua_truoc6_max": vals[:, 2],
        }))
    return pd.concat(rows, ignore_index=True)


def compute_upper_air(times, upper_source, provinces):
    """Tính các biến khí quyển trên cao tại t theo tỉnh nếu tệp ngày tồn tại."""
    rows = []
    for t_val in times:
        t_dt = pd.Timestamp(t_val).to_pydatetime()
        feats = upper_source.features(t_dt)
        rows.append(pd.DataFrame({"t": t_val, "tinh": provinces.names, **feats}))
    return pd.concat(rows, ignore_index=True)


def verify_24h_recompute(table, provinces, rain, q, sample_n=20):
    """Kiểm tra cách đọc mưa hiện tại tính lại khớp mua_truoc24_tb của bảng cũ."""
    unique_t = sorted(table["t"].unique())
    pick = unique_t[:sample_n]
    max_diff = 0.0
    for t_val in pick:
        t_dt = pd.Timestamp(t_val).to_pydatetime()
        grid = rain.window(t_dt - timedelta(hours=24), 24)
        vals = np.full((len(provinces.names), 3), np.nan) if grid is None else provinces.stats(grid, q)
        recomputed = dict(zip(provinces.names, vals[:, 0]))
        sub = table[table["t"] == t_val]
        expected = sub["mua_truoc24_tb"].to_numpy(dtype=float)
        got = sub["tinh"].map(recomputed).to_numpy(dtype=float)
        both_nan = np.isnan(expected) & np.isnan(got)
        if not np.array_equal(np.isnan(expected), np.isnan(got)):
            raise ValueError(f"Mốc {t_val}: trạng thái thiếu của mua_truoc24_tb không khớp bảng cũ")
        if (~both_nan).any():
            diff = float(np.max(np.abs(expected[~both_nan] - got[~both_nan])))
            max_diff = max(max_diff, diff)
            if diff > 1e-3:
                raise ValueError(f"Mốc {t_val}: mua_truoc24_tb tính lại lệch {diff:.4f} mm")
    return max_diff


def validate_v2(old_table, new_table, tol=1e-3):
    """Kiểm tra: số dòng, khóa, mọi cột cũ y hệt; mưa 6h không âm và <= mưa 24h."""
    if len(old_table) != len(new_table):
        raise ValueError(f"Số dòng lệch: cũ={len(old_table)}, mới={len(new_table)}")
    keys = ["sid", "t", "tinh"]
    for col in old_table.columns:
        a, b = old_table[col], new_table[col]
        if a.dtype.kind in ("f", "i", "u"):
            same = np.allclose(a.to_numpy(dtype=float), b.to_numpy(dtype=float), atol=1e-9, equal_nan=True)
        else:
            same = (a.astype(str) == b.astype(str)).all()
        if not same:
            raise ValueError(f"Cột cũ {col} bị thay đổi khi tạo bảng v2")
    if not (old_table[keys].astype(str).to_numpy() == new_table[keys].astype(str).to_numpy()).all():
        raise ValueError("Khóa (sid, t, tinh) không khớp")

    for c6, c24 in (("mua_truoc6_tb", "mua_truoc24_tb"), ("mua_truoc6_max", "mua_truoc24_max")):
        v6 = new_table[c6].to_numpy(dtype=float)
        v24 = new_table[c24].to_numpy(dtype=float)
        valid6 = ~np.isnan(v6)
        if (v6[valid6] < -1e-9).any():
            raise ValueError(f"{c6} có giá trị âm")
        both = valid6 & ~np.isnan(v24)
        if (v6[both] > v24[both] + tol).any():
            worst = float(np.max(v6[both] - v24[both]))
            raise ValueError(f"{c6} lớn hơn {c24} tới {worst:.4f} mm")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=str(ROOT / "configs" / "bao.yaml"))
    ap.add_argument("--in-table", default=str(ROOT / "data" / "processed" / "bang_mau_1998_2019.csv.gz"))
    ap.add_argument("--out-table", default=str(ROOT / "data" / "processed" / "bang_mau_1998_2019_v2.csv.gz"))
    args = ap.parse_args()

    cfg = load_config(args.config)
    in_path = Path(args.in_table)
    out_path = Path(args.out_table)
    if out_path.resolve() == in_path.resolve():
        raise ValueError("Không được ghi đè bảng cũ")

    old_table = pd.read_csv(in_path, parse_dates=["t"])
    rain = RainStore(RAW / "imerg_luoi", before=read_limit(cfg))
    provinces = load_provinces(cfg, rain.grid())
    q = cfg["nhan"]["phan_vi_phu"]

    print(f"Đọc bảng cũ: {len(old_table):,} dòng, {old_table.shape[1]} cột", flush=True)
    max_diff_24 = verify_24h_recompute(old_table, provinces, rain, q)
    print(f"Kiểm tra tính lại mua_truoc24_tb (20 mốc): lệch tối đa {max_diff_24:.6f} mm", flush=True)

    unique_t = sorted(old_table["t"].unique())
    print(f"Tính mưa 6 giờ cho {len(unique_t)} mốc t...", flush=True)
    rain6 = compute_past_6h(unique_t, provinces, rain, q)
    new_table = old_table.merge(rain6, on=["t", "tinh"], how="left", validate="many_to_one")

    upper_dir = RAW / "era5_tren_cao_luoi"
    upper_added = False
    if upper_dir.exists() and any(upper_dir.glob("*/*.npz")):
        print("Phát hiện dữ liệu trên cao, đang gộp thêm...", flush=True)
        upper_src = UpperAtmosphere(DailyGrid(upper_dir, "era5_upper", read_limit(cfg)), provinces)
        upper_df = compute_upper_air(unique_t, upper_src, provinces)
        upper_cols = [c for c in upper_df.columns if c not in ("t", "tinh")]
        if upper_df[upper_cols].notna().any().any():
            new_table = new_table.merge(upper_df, on=["t", "tinh"], how="left", validate="many_to_one")
            upper_added = True
        else:
            print("Dữ liệu trên cao toàn giá trị thiếu (NaN); bỏ qua nhóm biến trên cao.", flush=True)
    else:
        print("Chưa có dữ liệu khí quyển trên cao (era5_tren_cao_luoi); bỏ qua nhóm biến trên cao.", flush=True)

    validate_v2(old_table, new_table)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_path.with_name(out_path.name + ".part")
    new_table.to_csv(tmp, index=False, float_format="%.4f", compression={"method": "gzip", "mtime": 0})
    tmp.replace(out_path)

    digest = hashlib.sha256(out_path.read_bytes()).hexdigest()
    meta = {
        "bang": out_path.name,
        "bang_goc": in_path.name,
        "so_dong": len(new_table),
        "so_cot": new_table.shape[1],
        "lech_toi_da_mua_24h_mm": max_diff_24,
        "co_bien_tren_cao": upper_added,
        "ma_bam_sha256": digest,
        "tao_luc": datetime.now().isoformat(timespec="seconds"),
    }
    meta_path = out_path.with_name(out_path.name.removesuffix(".csv.gz") + ".json")
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Đã ghi: {out_path} ({len(new_table):,} dòng, {new_table.shape[1]} cột, sha256={digest[:12]})")


if __name__ == "__main__":
    main()
