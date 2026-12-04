"""Kiểm tra bổ sung hướng 2: mức tăng của LGB3 so với LGB2 có dồn vào 00 và 12 UTC không.

Lý do: ERA5 tại giờ t được dựng lại có dùng quan trắc sau t; cửa sổ này dài hơn ở 00 và 12 UTC.
Lượt huong2 chính thức chỉ lưu dự báo từng dòng của phan_1, nên ở đây chạy lại khoang_cach, LGB2, LGB3
trên cả 5 cách gán phần, có lưu dự báo. phan_1 dùng để kiểm khớp với lượt chính thức.

Chạy từ thư mục gốc:
    .venv/bin/python scripts/huan_luyen/kiem_theo_gio_huong2.py --jobs 10

Không đổi biến, lưới tham số hay cách gán phần; không đọc mùa test.
"""
import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts" / "huan_luyen"))

from forecasting.bao import scores  # noqa: E402
from forecasting.bao.cv import nested_cv  # noqa: E402
from forecasting.bao.dataset import load_training  # noqa: E402
from forecasting.utils import load_config, set_seed  # noqa: E402
from train_huong2 import build_huong2_specs, git_state, log_line, sha256  # noqa: E402

OFFICIAL = ROOT / "experiments" / "huong2_20261205_020705"
LATE_HOURS = (0, 12)
N_BOOT = 2000

RULE = ("D = hiệu BSS (LGB3 − LGB2, so với khoang_cach) trên các dòng 00+12 UTC trừ trên các dòng 06+18 UTC, "
        "tính riêng từng cách gán phần. Xác nhận nghi ngờ: D > 0 ở ít nhất 4/5 cách chia **và** trung bình 5 cách chia "
        "của hiệu BSS ở 06+18 UTC nhỏ hơn một nửa trung bình ở 00+12 UTC. Bác bỏ: D > 0 ở không quá 2/5 cách chia. "
        "Còn lại: không kết luận. phan_1 đã được xem trước khi đặt luật này.")


def one(spec, cfg, table, column):
    p, _ = nested_cv(spec, cfg, table, column)
    return spec.name, column, p


def gain_part(y, p_new, p_old, p_ref, mask):
    return scores.skill(y[mask], p_new[mask], p_ref[mask]) - scores.skill(y[mask], p_old[mask], p_ref[mask])


def boot_diff(y, p_new, p_old, p_ref, groups, late):
    """Khoảng 95% của D, lấy lại theo nhóm bão."""
    index, counts = scores.group_draws(groups, N_BOOT, 0)

    def per_group(v):
        return np.bincount(index, weights=v, minlength=counts.shape[1])

    out = []
    for mask in (late, ~late):
        m = mask.astype(float)
        num = per_group(((p_old - y) ** 2 - (p_new - y) ** 2) * m)
        den = per_group((p_ref - y) ** 2 * m)
        out.append((counts @ num) / (counts @ den))
    return np.percentile(out[0] - out[1], [2.5, 97.5])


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

    run_id = f"kiem_gio_huong2_{datetime.now():%Y%m%d_%H%M%S}"
    out = ROOT / "experiments" / run_id
    out.mkdir(parents=True)
    log_line(ROOT / "experiments" / "so_thi_nghiem.md",
             f"## {run_id}\n\n"
             f"- Mục tiêu: kiểm tra bổ sung sau huong2_20261205_020705 — mức tăng LGB3 có dồn vào 00 và 12 UTC "
             f"(nghi ngờ ERA5 dùng quan trắc sau t) không. Chạy lại khoang_cach, LGB2, LGB3 trên 5 cách chia, lưu dự báo.\n"
             f"- Luật (ghi trước khi tính): {RULE}\n"
             f"- Mã: {commit}{' (script kiểm tra chưa commit)' if dirty else ''}; bảng: {sha256(table_path)[:12]}.")

    baselines, candidates = build_huong2_specs(cfg)
    specs = [s for s in baselines + candidates if s.name in ("khoang_cach", "LGB2", "LGB3")]
    print(f"Chạy {len(specs)} mô hình × {len(assignments)} cách chia, {args.jobs} tiến trình...", flush=True)
    started = datetime.now()
    results = Parallel(n_jobs=args.jobs, verbose=5)(
        delayed(one)(s, cfg, table, c) for c in assignments for s in specs)
    minutes = (datetime.now() - started).total_seconds() / 60

    pred = table[["sid", "t", "tinh", "nhom", label]].copy()
    for name, column, p in results:
        pred[f"{name}__{column}"] = p
    pred.to_csv(out / "du_bao_5_cach_chia.csv.gz", index=False)

    # Kiểm khớp với lượt chính thức: dự báo phan_1 và BSS từng cách chia
    official = pd.read_csv(OFFICIAL / "du_bao_kiem_chung.csv.gz", parse_dates=["t"])
    merged = pred.merge(official[["sid", "t", "tinh", "LGB2", "LGB3", "khoang_cach"]], on=["sid", "t", "tinh"],
                        validate="one_to_one")
    match = {n: float(np.abs(merged[f"{n}__phan_1"] - merged[n]).max()) for n in ("khoang_cach", "LGB2", "LGB3")}
    spread = pd.read_csv(OFFICIAL / "cach_chia.csv").set_index(["cach_chia", "mo_hinh"]).bss_khoang_cach

    y = pred[label].to_numpy(int)
    groups = pred.nhom.to_numpy()
    late = pred.t.dt.hour.isin(LATE_HOURS).to_numpy()
    rows = []
    for c in assignments:
        p3, p2, pk = (pred[f"{n}__{c}"].to_numpy() for n in ("LGB3", "LGB2", "khoang_cach"))
        bss = {n: scores.skill(y, pred[f"{n}__{c}"], pk) for n in ("LGB2", "LGB3")}
        g_late, g_early = gain_part(y, p3, p2, pk, late), gain_part(y, p3, p2, pk, ~late)
        lo, hi = boot_diff(y, p3, p2, pk, groups, late)
        row = {"cach_chia": c, "hieu_bss": bss["LGB3"] - bss["LGB2"],
               "lech_bss_lgb2_so_chinh_thuc": abs(bss["LGB2"] - spread[c, "LGB2"]),
               "lech_bss_lgb3_so_chinh_thuc": abs(bss["LGB3"] - spread[c, "LGB3"]),
               "hieu_00_12": g_late, "hieu_06_18": g_early, "D": g_late - g_early, "D_thap": lo, "D_cao": hi}
        for hour in (0, 6, 12, 18):
            row[f"hieu_{hour:02d}"] = gain_part(y, p3, p2, pk, pred.t.dt.hour.to_numpy() == hour)
        rows.append(row)
    res = pd.DataFrame(rows)
    res.to_csv(out / "theo_gio.csv", index=False)

    n_pos = int((res.D > 0).sum())
    late_mean, early_mean = res.hieu_00_12.mean(), res.hieu_06_18.mean()
    if n_pos >= 4 and early_mean < late_mean / 2:
        verdict = "xác nhận nghi ngờ"
    elif n_pos <= 2:
        verdict = "bác bỏ"
    else:
        verdict = "không kết luận"
    summary = {"ket_luan": verdict, "so_cach_chia_D_duong": n_pos, "hieu_00_12_tb": late_mean,
               "hieu_06_18_tb": early_mean, "khop_phan_1": match, "phut": round(minutes, 1)}
    (out / "ket_luan.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    log_line(ROOT / "experiments" / "so_thi_nghiem.md",
             f"- Kết luận: {verdict}. D > 0 ở {n_pos}/5 cách chia; hiệu BSS TB 00+12 UTC={late_mean:+.4f}, "
             f"06+18 UTC={early_mean:+.4f}. Khớp phan_1 với lượt chính thức: lệch tối đa "
             f"{max(match.values()):.1e}.\n- Nhận xét: (điền tay)\n")
    print(res.round(4).to_string(index=False))
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
