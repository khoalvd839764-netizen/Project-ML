"""Đối chứng công bằng cho hướng 2: đủ 9 biến h2 nhưng tính lùi 12 giờ (LGB3l).

Mỗi biến lấy tại t − 12 giờ; ba biến thay đổi là (t − 12) trừ (t − 24). Trường ERA5 tại t − 12 giờ
không chứa quan trắc sau t, nên mức tăng của LGB3l so với LGB2 gần với mức dùng được khi dự báo thật.
Thời điểm thiếu tệp ngày t − 24 giờ thì ba biến thay đổi để trống; LightGBM tự xử lý giá trị thiếu.

Dùng lại dự báo khoang_cach và LGB2 của lượt kiem_gio_huong2 (đã khớp lượt chính thức).

Chạy từ thư mục gốc:
    .venv/bin/python scripts/huan_luyen/doi_chung_lui12_huong2.py --jobs 10

Không ghi đè bảng v3; không đọc mùa test.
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
from forecasting.bao.cv import Spec, nested_cv  # noqa: E402
from forecasting.bao.dataset import load_training  # noqa: E402
from forecasting.bao.huong2 import CHANGE, FEATURES, LAG_HOURS, NOW  # noqa: E402
from forecasting.utils import load_config, set_seed  # noqa: E402
from them_bien_huong2 import build  # noqa: E402
from train_huong2 import build_huong2_specs, git_state, log_line, sha256  # noqa: E402

CHECK = ROOT / "experiments" / "kiem_gio_huong2_20261205_034852"
LAGGED = [name.replace("h2_", "h2l_", 1) for name in FEATURES]
RULE = ("Nhận LGB3l thay LGB2 khi hiệu BSS (LGB3l − LGB2, so với khoang_cach) trung bình dương và dương ở ít nhất "
        "4/5 cách gán phần (cùng luật nhận LGB3). Báo thêm: hiệu ở 00+12 và 06+18 UTC; kết quả khi bỏ các thời điểm "
        "thiếu t − 24 giờ. Không dùng kết quả này để đổi biến, lưới hay mức.")


def lagged_features(source, names, times):
    """9 biến h2 tính lùi 12 giờ cho mọi tỉnh tại từng thời điểm t."""
    frames, missing = [], 0
    for i, t in enumerate(times, 1):
        t = pd.Timestamp(t).to_pydatetime()
        before = t - timedelta(hours=LAG_HOURS)
        now = source.state(before)
        try:
            prev = source.state(before - timedelta(hours=LAG_HOURS))
        except FileNotFoundError:
            prev, missing = None, missing + 1
        out = {name: now[name] for name in NOW}
        pairs = {"h2_am_300_d12": "h2_am_300", "h2_vao_d12": "_vao_cung", "h2_hoi_tu_300_d12": "h2_hoi_tu_300"}
        for change in CHANGE:
            base = pairs[change]
            out[change] = now[base] - prev[base] if prev is not None else np.full(len(names), np.nan)
        frame = pd.DataFrame({lag: out[name] for name, lag in zip(FEATURES, LAGGED)})
        frame.insert(0, "tinh", names)
        frame.insert(0, "t", t)
        frames.append(frame)
        if i % 500 == 0:
            print(f"  {i}/{len(times)} thời điểm", flush=True)
    return pd.concat(frames, ignore_index=True), missing


def one(spec, cfg, table, column):
    p, _ = nested_cv(spec, cfg, table, column)
    return column, p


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

    run_id = f"doi_chung_lui12_{datetime.now():%Y%m%d_%H%M%S}"
    out = ROOT / "experiments" / run_id
    out.mkdir(parents=True)
    ledger = ROOT / "experiments" / "so_thi_nghiem.md"
    log_line(ledger, f"## {run_id}\n\n"
                     f"- Mục tiêu: đối chứng công bằng sau kiem_gio_huong2 — LGB3l = LGB2 thêm đủ 9 biến h2 tính lùi "
                     f"12 giờ (biến thay đổi: t − 12 trừ t − 24), để ước lượng mức tăng dùng được khi dự báo thật.\n"
                     f"- Luật (ghi trước khi tính): {RULE}\n"
                     f"- Mã: {commit}{' (script đối chứng chưa commit)' if dirty else ''}; "
                     f"bảng: {sha256(table_path)[:12]}.")

    print("Tính biến lùi 12 giờ...", flush=True)
    source, provinces = build(cfg)
    extra, missing = lagged_features(source, provinces.names, sorted(table.t.unique()))
    extra.to_csv(out / "bien_lui12.csv.gz", index=False, float_format="%.4f")
    table = table.merge(extra, on=["t", "tinh"], how="left", validate="many_to_one")
    assert table[LAGGED[0]].notna().all()
    no_prev = table[LAGGED].isna().any(axis=1).to_numpy()

    _, candidates = build_huong2_specs(cfg)
    lgb2 = next(s for s in candidates if s.name == "LGB2")
    lgb3l = Spec("LGB3l", list(lgb2.features) + LAGGED, lgb2.grid, kind="lgb_freq")
    started = datetime.now()
    results = dict(Parallel(n_jobs=args.jobs, verbose=5)(delayed(one)(lgb3l, cfg, table, c) for c in assignments))
    minutes = (datetime.now() - started).total_seconds() / 60

    old = pd.read_csv(CHECK / "du_bao_5_cach_chia.csv.gz", parse_dates=["t"])
    pred = table[["sid", "t", "tinh", "nhom", label]].copy()
    for c in assignments:
        pred[f"LGB3l__{c}"] = results[c]
    pred = pred.merge(old.drop(columns=["nhom", label]), on=["sid", "t", "tinh"], validate="one_to_one")
    pred.to_csv(out / "du_bao_5_cach_chia.csv.gz", index=False)

    y = pred[label].to_numpy(int)
    hour = pred.t.dt.hour.to_numpy()
    late = np.isin(hour, (0, 12))
    keep = ~no_prev

    def gain(new, c, mask):
        pk = pred[f"khoang_cach__{c}"].to_numpy()
        return (scores.skill(y[mask], pred[f"{new}__{c}"].to_numpy()[mask], pk[mask])
                - scores.skill(y[mask], pred[f"LGB2__{c}"].to_numpy()[mask], pk[mask]))

    every = np.ones(len(pred), bool)
    rows = [{"cach_chia": c, "mo_hinh": m, "hieu_bss": gain(m, c, every), "hieu_00_12": gain(m, c, late),
             "hieu_06_18": gain(m, c, ~late), "hieu_bo_thieu_t24": gain(m, c, keep)}
            for c in assignments for m in ("LGB3", "LGB3l")]
    res = pd.DataFrame(rows)
    res.to_csv(out / "hieu_so_voi_lgb2.csv", index=False)

    lg = res[res.mo_hinh == "LGB3l"]
    n_pos = int((lg.hieu_bss > 0).sum())
    accept = bool(lg.hieu_bss.mean() > 0 and n_pos >= 4)
    summary = {"nhan_lgb3l": accept, "hieu_bss_tb": float(lg.hieu_bss.mean()), "so_cach_chia_duong": n_pos,
               "hieu_00_12_tb": float(lg.hieu_00_12.mean()), "hieu_06_18_tb": float(lg.hieu_06_18.mean()),
               "thoi_diem_thieu_t24": missing, "dong_thieu_t24": int(no_prev.sum()), "phut_huan_luyen": round(minutes, 1)}
    (out / "ket_luan.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    log_line(ledger, f"- Kết quả: nhận LGB3l: {'có' if accept else 'không'}. Hiệu BSS (LGB3l − LGB2) TB "
                     f"{summary['hieu_bss_tb']:+.4f}, dương ở {n_pos}/5; 00+12 UTC {summary['hieu_00_12_tb']:+.4f}, "
                     f"06+18 UTC {summary['hieu_06_18_tb']:+.4f}. Thiếu t − 24 giờ: {missing} thời điểm.\n"
                     f"- Nhận xét: (điền tay)\n")
    print(res.round(4).to_string(index=False))
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
