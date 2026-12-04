"""Đối chứng cho mô hình nền: biến khí quyển M3 (và độ ẩm đất M4) tính lùi 12 giờ.

LGB2 và M6 dùng điểm sương, khí áp, gió ERA5 tại đúng giờ t. ERA5 tại t được dựng lại có dùng quan trắc
sau t, nên ở đây thay các biến đó bằng giá trị tại t − 12 giờ rồi so điểm.

    LGB2l3 / M6l3   : chỉ lùi 5 biến kq_*
    LGB2l34         : lùi cả kq_* và độ ẩm đất dat_am_* (mốc 6 giờ trước t − 12 giờ)

Chạy từ thư mục gốc:
    .venv/bin/python scripts/huan_luyen/doi_chung_lui12_m3.py --jobs 12

Không ghi đè bảng; không đọc mùa test.
"""
import argparse
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts" / "huan_luyen"))
sys.path.insert(0, str(ROOT / "scripts" / "xu_ly"))

from forecasting.bao import scores  # noqa: E402
from forecasting.bao.atmosphere import Atmosphere, DailyGrid, SoilMoisture  # noqa: E402
from forecasting.bao.cv import Spec, nested_cv  # noqa: E402
from forecasting.bao.dataset import load_training  # noqa: E402
from forecasting.utils import load_config, set_seed  # noqa: E402
from them_mua_6h import load_provinces, read_limit  # noqa: E402
from train_huong2 import build_huong2_specs, git_state, log_line, sha256  # noqa: E402

RAW = ROOT / "data" / "raw"
LAG = timedelta(hours=12)
KQ = ["kq_diem_suong_c", "kq_khi_ap_hpa", "kq_gio_u_ms", "kq_gio_v_ms", "kq_gio_tb_kmh"]
SOIL = ["dat_am_lop1", "dat_am_lop3"]
LIMIT_DROP = 0.02
RULE = (f"LGB2 coi là bị ảnh hưởng đáng kể khi BSS của LGB2l3 (so với khoang_cach) thấp hơn LGB2 trung bình quá "
        f"{LIMIT_DROP} và thấp hơn ở ít nhất 4/5 cách gán phần; khi đó đề xuất dùng bản lùi làm mô hình chuẩn. "
        f"Báo thêm LGB2l34 và M6l3 so với M6.")


def safe(fn, t, names):
    try:
        return fn(t)
    except FileNotFoundError:
        return None


def lagged_table(cfg, times, check_times):
    atm_store = DailyGrid(RAW / "era5_luoi", "era5", read_limit(cfg))
    soil_store = DailyGrid(RAW / "era5land_luoi", "era5land", read_limit(cfg))
    provinces = load_provinces(cfg, atm_store.grid())
    atm = Atmosphere(atm_store, provinces)
    soil = SoilMoisture(soil_store, provinces)
    frames, miss = [], {"kq": 0, "dat": 0}
    nan = {n: np.full(len(provinces.names), np.nan) for n in KQ + SOIL}
    for t in times:
        t = pd.Timestamp(t).to_pydatetime()
        a = safe(atm.features, t - LAG, provinces.names)
        s = safe(soil.features, t - LAG, provinces.names)
        miss["kq"] += a is None
        miss["dat"] += s is None
        a, s = a or nan, s or nan
        frame = pd.DataFrame({f"{n}_l12": a[n] for n in KQ} | {f"{n}_l12": s[n] for n in SOIL})
        frame.insert(0, "tinh", provinces.names)
        frame.insert(0, "t", t)
        frames.append(frame)
    # Kiểm cách tính: tính lại tại đúng t cho vài thời điểm, phải trùng cột trong bảng
    check = []
    for t in check_times:
        t = pd.Timestamp(t).to_pydatetime()
        f = pd.DataFrame(atm.features(t))
        f["tinh"], f["t"] = provinces.names, t
        check.append(f)
    return pd.concat(frames, ignore_index=True), miss, pd.concat(check, ignore_index=True)


def one(spec, cfg, table, column):
    p, _ = nested_cv(spec, cfg, table, column)
    return spec.name, column, p


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--config", default=ROOT / "configs" / "bao.yaml")
    args = ap.parse_args()

    cfg = load_config(args.config)
    h, h2 = cfg["huan_luyen"], cfg["huan_luyen_huong2"]
    set_seed(cfg["seed"])
    commit, dirty = git_state()
    table_path, folds_path = ROOT / h2["bang"], ROOT / h["gan_phan"]
    table = load_training(table_path, folds_path, cfg)
    label = h["nhan"]
    assignments = [c for c in pd.read_csv(folds_path, nrows=0).columns if c.startswith("phan_")]

    run_id = f"doi_chung_lui12_m3_{datetime.now():%Y%m%d_%H%M%S}"
    out = ROOT / "experiments" / run_id
    out.mkdir(parents=True)
    ledger = ROOT / "experiments" / "so_thi_nghiem.md"
    log_line(ledger, f"## {run_id}\n\n"
                     f"- Mục tiêu: kiểm mô hình nền — biến khí quyển M3 (và độ ẩm đất) tính lùi 12 giờ, "
                     f"xem LGB2 và M6 có nhờ quan trắc sau t trong ERA5 không.\n"
                     f"- Luật (ghi trước khi tính): {RULE}\n"
                     f"- Mã: {commit}{' (script đối chứng chưa commit)' if dirty else ''}; "
                     f"bảng: {sha256(table_path)[:12]}.")

    times = sorted(table.t.unique())
    print("Tính biến lùi 12 giờ...", flush=True)
    extra, miss, check = lagged_table(cfg, times, times[::200])
    merged = check.merge(table[["t", "tinh"] + KQ].drop_duplicates(["t", "tinh"]), on=["t", "tinh"],
                         suffixes=("_tinh_lai", ""))
    recompute_diff = max(float(np.nanmax(np.abs(merged[f"{n}_tinh_lai"] - merged[n]))) for n in KQ)
    print(f"  tính lại tại t, lệch tối đa so với bảng: {recompute_diff:.2e}; thiếu: {miss}", flush=True)
    if recompute_diff > 1e-3:
        raise ValueError("Cách tính biến khí quyển không trùng bảng gốc")
    extra.to_csv(out / "bien_lui12.csv.gz", index=False, float_format="%.4f")
    table = table.merge(extra, on=["t", "tinh"], how="left", validate="many_to_one")

    _, candidates = build_huong2_specs(cfg)
    base = {s.name: s for s in candidates}
    swap = lambda feats, names: [f"{f}_l12" if f in names else f for f in feats]
    lgb2, m6 = base["LGB2"], base["M6"]
    specs = [Spec("LGB2l3", swap(lgb2.features, KQ), lgb2.grid, kind=lgb2.kind),
             Spec("LGB2l34", swap(lgb2.features, KQ + SOIL), lgb2.grid, kind=lgb2.kind),
             m6, Spec("M6l3", swap(m6.features, KQ), m6.grid, kind=m6.kind)]
    for s in specs[:2] + specs[3:]:
        assert any(f.endswith("_l12") for f in s.features) and not any(f in KQ for f in s.features)
    started = datetime.now()
    results = Parallel(n_jobs=args.jobs, verbose=5)(delayed(one)(s, cfg, table, c) for c in assignments for s in specs)
    minutes = (datetime.now() - started).total_seconds() / 60

    old = pd.read_csv(ROOT / "experiments" / "kiem_gio_huong2_20261205_034852" / "du_bao_5_cach_chia.csv.gz",
                      parse_dates=["t"])
    pred = table[["sid", "t", "tinh", "nhom", label]].copy()
    for name, c, p in results:
        pred[f"{name}__{c}"] = p
    pred = pred.merge(old.drop(columns=["nhom", label]), on=["sid", "t", "tinh"], validate="one_to_one")
    pred.to_csv(out / "du_bao_5_cach_chia.csv.gz", index=False)

    y = pred[label].to_numpy(int)
    late = pred.t.dt.hour.isin((0, 12)).to_numpy()
    rows = []
    for c in assignments:
        ref = pred[f"khoang_cach__{c}"].to_numpy()
        for name in ("LGB2", "LGB2l3", "LGB2l34", "M6", "M6l3"):
            p = pred[f"{name}__{c}"].to_numpy()
            rows.append({"cach_chia": c, "mo_hinh": name, "bss": scores.skill(y, p, ref),
                         "bss_00_12": scores.skill(y[late], p[late], ref[late]),
                         "bss_06_18": scores.skill(y[~late], p[~late], ref[~late])})
    res = pd.DataFrame(rows)
    res.to_csv(out / "bss_5_cach_chia.csv", index=False)
    wide = res.pivot(index="cach_chia", columns="mo_hinh", values="bss")
    drop = wide.LGB2 - wide.LGB2l3
    affected = bool(drop.mean() > LIMIT_DROP and (drop > 0).sum() >= 4)
    summary = {"lgb2_bi_anh_huong": affected, "giam_bss_lgb2l3_tb": float(drop.mean()),
               "so_cach_chia_giam": int((drop > 0).sum()),
               "giam_bss_lgb2l34_tb": float((wide.LGB2 - wide.LGB2l34).mean()),
               "giam_bss_m6l3_tb": float((wide.M6 - wide.M6l3).mean()),
               "bss_tb": {k: float(v) for k, v in wide.mean().items()},
               "thieu": miss, "lech_tinh_lai": recompute_diff, "phut_huan_luyen": round(minutes, 1)}
    (out / "ket_luan.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    log_line(ledger, f"- Kết quả: LGB2 bị ảnh hưởng đáng kể: {'có' if affected else 'không'}. BSS TB: "
                     + ", ".join(f"{k}={v:.3f}" for k, v in summary["bss_tb"].items())
                     + f". Giảm khi lùi M3: {summary['giam_bss_lgb2l3_tb']:+.4f} ({summary['so_cach_chia_giam']}/5).\n"
                     f"- Nhận xét: (điền tay)\n")
    print(wide.round(4).to_string())
    print(res.groupby("mo_hinh")[["bss", "bss_00_12", "bss_06_18"]].mean().round(4).to_string())
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
