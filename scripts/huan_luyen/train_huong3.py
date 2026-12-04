"""Huấn luyện hướng 3: LGB4 = LGB2 thêm mưa dự báo GEFS theo tỉnh; M9 = M6 thêm mưa GEFS (logistic).

Chỉ dùng các dòng có GEFS (mùa 2000–2019). LGB2 và M6 được học lại trên đúng các dòng này để so công bằng.
Biến GEFS lấy từ lượt kiem_nhanh_gefs (mã băm ghi vào thong_tin.json).

Chạy từ thư mục gốc:
    .venv/bin/python scripts/huan_luyen/train_huong3.py --thu          # tập con, bắt lỗi
    .venv/bin/python scripts/huan_luyen/train_huong3.py --jobs 12      # chính thức, ghi sổ thí nghiệm

Không đọc mùa test; không ghi đè bảng.
"""
import argparse
import json
import os
import platform
import sys
from datetime import datetime
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")

import lightgbm
import numpy as np
import pandas as pd
import sklearn
from joblib import Parallel, delayed

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts" / "huan_luyen"))

from forecasting.bao import scores  # noqa: E402
from forecasting.bao.cv import Spec, nested_cv  # noqa: E402
from forecasting.bao.dataset import load_training, subset_for_trial  # noqa: E402
from forecasting.bao.vong3 import accept_4_of_5  # noqa: E402
from forecasting.utils import load_config, set_seed  # noqa: E402
from train_huong2 import build_huong2_specs, evaluate_alarm_levels, git_state, log_line, sha256  # noqa: E402

GEFS_TABLE = ROOT / "experiments" / "kiem_nhanh_gefs_20261205_041414" / "mua_gefs_tinh.csv.gz"
GEFS_TREE = ["gefs_tb", "gefs_max"]
GEFS_LINEAR = ["log_gefs_tb", "log_gefs_max"]
N_BOOT = 2000


def one(spec, cfg, table, column):
    p, runs = nested_cv(spec, cfg, table, column)
    return spec.name, column, p, runs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--thu", action="store_true")
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--config", default=ROOT / "configs" / "bao.yaml")
    args = ap.parse_args()

    cfg = load_config(args.config)
    h, h2 = cfg["huan_luyen"], cfg["huan_luyen_huong2"]
    bm = h2["ba_muc"]
    set_seed(cfg["seed"])
    commit, dirty = git_state()
    table_path, folds_path = ROOT / h2["bang"], ROOT / h["gan_phan"]
    table = load_training(table_path, folds_path, cfg)
    gefs = pd.read_csv(GEFS_TABLE, parse_dates=["t"])
    table = table.merge(gefs, on=["t", "tinh"], how="inner", validate="many_to_one").reset_index(drop=True)
    for tree, linear in zip(GEFS_TREE, GEFS_LINEAR):
        table[linear] = np.log1p(table[tree])
    if table[GEFS_TREE].isna().any().any() or table.mua_bao.min() < 2000:
        raise ValueError("Bảng GEFS có dòng thiếu hoặc mùa trước 2000")
    if args.thu:
        table = subset_for_trial(table, cfg)
    label, main = h["nhan"], h["cach_chia_chinh"]
    assignments = [c for c in pd.read_csv(folds_path, nrows=0).columns if c.startswith("phan_")]

    run_id = f"{'thu_huong3' if args.thu else 'huong3'}_{datetime.now():%Y%m%d_%H%M%S}"
    out = ROOT / "experiments" / run_id
    out.mkdir(parents=True)
    info = {"ma_luot": run_id, "chay_thu": args.thu, "commit": commit, "chua_commit": dirty,
            "bang_sha256": sha256(table_path), "gefs_sha256": sha256(GEFS_TABLE), "gan_phan_sha256": sha256(folds_path),
            "seed": cfg["seed"], "python": platform.python_version(), "sklearn": sklearn.__version__,
            "lightgbm": lightgbm.__version__, "dong": len(table), "nhom": int(table.nhom.nunique()),
            "su_kien": int(table[label].sum()), "mua": [int(table.mua_bao.min()), int(table.mua_bao.max())]}
    (out / "thong_tin.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    ledger = ROOT / "experiments" / "so_thi_nghiem.md"
    if not args.thu:
        log_line(ledger, f"## {run_id}\n\n"
                         f"- Mục tiêu: hướng 3 — LGB4 (LGB2 thêm mưa GEFS 24 giờ theo tỉnh: trung bình, lớn nhất), "
                         f"M9 (M6 thêm log mưa GEFS). Chỉ mùa 2000–2019 (dòng có GEFS); LGB2, M6 học lại trên cùng dòng.\n"
                         f"- Điều kiện nhận LGB4: hiệu BSS (LGB4 trừ LGB2, so với khoang_cach) trung bình dương và dương "
                         f"ở ít nhất 4/5 cách gán phần. Ba mức ở mốc {bm['moc_canh_bao']} trên {main} như hướng 2 "
                         f"(tỉnh xa > {bm['tinh_xa_km']} km từ {bm['bat_tinh_xa_it_nhat']:.0%}; mưa trước < {bm['mua_it_mm']} mm "
                         f"từ {bm['bat_mua_it_it_nhat']:.0%}; cảnh báo đúng từ {bm['canh_bao_dung_it_nhat']:.0%}).\n"
                         f"- Mã: {commit}{' (còn thay đổi chưa commit)' if dirty else ''}; bảng: {info['bang_sha256'][:12]}; "
                         f"GEFS: {info['gefs_sha256'][:12]}.")

    baselines, candidates = build_huong2_specs(cfg)
    by = {s.name: s for s in baselines + candidates}
    lgb2, m6 = by["LGB2"], by["M6"]
    specs = [by["khoang_cach"], m6, Spec("M9", list(m6.features) + GEFS_LINEAR, m6.grid, kind=m6.kind),
             lgb2, Spec("LGB4", list(lgb2.features) + GEFS_TREE, lgb2.grid, kind=lgb2.kind)]
    started = datetime.now()
    results = Parallel(n_jobs=args.jobs, verbose=5)(
        delayed(one)(s, cfg, table, c) for c in assignments for s in specs)
    minutes = (datetime.now() - started).total_seconds() / 60
    P = {(n, c): p for n, c, p, _ in results}
    runs = pd.DataFrame([r for *_, rr in results for r in rr])
    runs.to_csv(out / "tung_luot.csv", index=False)

    y = table[label].to_numpy(int)
    names = [s.name for s in specs]
    pred = table[["sid", "t", "tinh", "nhom", "mua_bao", label, "kc_tinh_gan_km", "mua_truoc24_tb"] + GEFS_TREE].copy()
    for n in names:
        for c in assignments:
            pred[f"{n}__{c}"] = P[n, c]
    pred.to_csv(out / "du_bao_5_cach_chia.csv.gz", index=False)

    # Hiệu qua 5 cách chia và quyết định
    skill = lambda n, c: scores.skill(y, P[n, c], P["khoang_cach", c])
    spread = pd.DataFrame([{"cach_chia": c, "mo_hinh": n, "bss_khoang_cach": skill(n, c), "brier": scores.brier(y, P[n, c])}
                           for c in assignments for n in names])
    spread.to_csv(out / "cach_chia.csv", index=False)
    gain_rows = []
    for new, old in (("LGB4", "LGB2"), ("M9", "M6"), ("LGB4", "M9")):
        g = [skill(new, c) - skill(old, c) for c in assignments]
        gain_rows.append({"mo_hinh": new, "so_voi": old, "hieu_bss_tb": float(np.mean(g)),
                          "so_cach_chia_tot_hon": sum(x > 0 for x in g), "dat_4_5": accept_4_of_5(g, 4),
                          **{f"hieu_{c}": x for c, x in zip(assignments, g)}})
    gains = pd.DataFrame(gain_rows)
    gains.to_csv(out / "hieu_5_cach_chia.csv", index=False)
    accept = bool(gains.iloc[0].dat_4_5)

    # Khoảng tin cậy trên cách chia chính
    index, counts = scores.group_draws(pred.nhom.to_numpy(), 100 if args.thu else N_BOOT, cfg["seed"])
    groups = pred.nhom.to_numpy()
    metrics, comps = [], []
    for n in names:
        p = P[n, main]
        metrics.append({"mo_hinh": n, **scores.describe(y, p, groups, index, counts)})
        for ref in ("khoang_cach", "LGB2", "M6"):
            if ref != n:
                comps.append({"mo_hinh": n, "so_voi": ref, **scores.compare(y, p, P[ref, main], index, counts)})
    pd.DataFrame(metrics).to_csv(out / "chi_so.csv", index=False)
    pd.DataFrame(comps).to_csv(out / "so_sanh.csv", index=False)

    # Ba mức ở mốc 0,2
    levels = [{"mo_hinh": n, "cach_chia": c, **evaluate_alarm_levels(table, P[n, c] >= bm["moc_canh_bao"], label, bm)}
              for c in assignments for n in names if n != "khoang_cach"]
    levels = pd.DataFrame(levels)
    levels.to_csv(out / "ba_muc_5_cach_chia.csv", index=False)
    main_levels = levels[levels.cach_chia == main].set_index("mo_hinh")

    # Theo giờ và theo khoảng cách (LGB4 so với LGB2, cách chia chính)
    hour = pred.t.dt.hour.to_numpy()
    ref = P["khoang_cach", main]
    by_hour = {f"{x:02d}": scores.skill(y[hour == x], P["LGB4", main][hour == x], ref[hour == x])
               - scores.skill(y[hour == x], P["LGB2", main][hour == x], ref[hour == x]) for x in (0, 6, 12, 18)}
    dist = pd.cut(pred.kc_tinh_gan_km, [0, 200, 300, 500, 800, 1e5], labels=["<200", "200-300", "300-500", "500-800", ">800"])
    ev = y == 1
    by_dist = pd.DataFrame({n: pd.Series(P[n, main] >= bm["moc_canh_bao"])[ev].groupby(dist[ev].to_numpy(), observed=False).mean()
                            for n in ("M6", "LGB2", "LGB4")})
    by_dist["su_kien"] = pd.Series(ev[ev]).groupby(dist[ev].to_numpy(), observed=False).size()
    by_dist.to_csv(out / "theo_khoang_cach.csv")

    # Cờ chênh học và kiểm chứng
    def train_brier(n, c):
        r = runs[(runs.mo_hinh == n) & (runs.cach_chia == c)]
        return float(np.average(r.brier_phan_hoc, weights=r.so_dong_hoc))
    gap = {n: float(np.mean([(1 - train_brier(n, c) / train_brier("khoang_cach", c)) - skill(n, c) for c in assignments]))
           for n in names if n != "khoang_cach"}
    limit = h["co_nghi_ngo"]["chenh_hoc_kiem_chung"]

    lgb4_vs = next(c for c in comps if c["mo_hinh"] == "LGB4" and c["so_voi"] == "khoang_cach")
    lgb4_lgb2 = next(c for c in comps if c["mo_hinh"] == "LGB4" and c["so_voi"] == "LGB2")
    L = main_levels.loc["LGB4"]
    decision = {"nhan_lgb4": accept, "hieu_bss_lgb4_tru_lgb2_tb": float(gains.iloc[0].hieu_bss_tb),
                "so_cach_chia_tot_hon": int(gains.iloc[0].so_cach_chia_tot_hon),
                "bss_lgb4_phan_chinh": lgb4_vs["bss"], "bss_lgb4_khoang": [lgb4_vs["bss_thap"], lgb4_vs["bss_cao"]],
                "hieu_brier_lgb2_tru_lgb4": lgb4_lgb2["hieu_brier"],
                "hieu_brier_khoang": [lgb4_lgb2["hieu_brier_thap"], lgb4_lgb2["hieu_brier_cao"]],
                "ba_muc_lgb4": {"tinh_xa": float(L.ty_le_bat_tinh_xa), "mua_it": float(L.ty_le_bat_mua_it),
                                "canh_bao_dung": float(L.ty_le_canh_bao_dung), "dat_ca_ba": bool(L.dat_ca_ba_muc)},
                "hieu_theo_gio": by_hour, "chenh_hoc_kiem_chung_tb": gap,
                "co_d7_khong_dat": [n for n, v in gap.items() if v > limit],
                "hoi_tu": bool(runs.hoi_tu.all()), "phut": round(minutes, 1)}
    (out / "quyet_dinh.json").write_text(json.dumps(decision, ensure_ascii=False, indent=2), encoding="utf-8")
    if not args.thu:
        log_line(ledger, f"- Kết quả: nhận LGB4: {'có' if accept else 'không'}. Hiệu BSS (LGB4 − LGB2) TB "
                         f"{decision['hieu_bss_lgb4_tru_lgb2_tb']:+.4f}, tốt hơn ở {decision['so_cach_chia_tot_hon']}/5. "
                         f"BSS LGB4 so với khoang_cach ({main}): {lgb4_vs['bss']:.3f} "
                         f"[{lgb4_vs['bss_thap']:.3f}; {lgb4_vs['bss_cao']:.3f}].\n"
                         f"- Ba mức ({main}, mốc {bm['moc_canh_bao']}): tỉnh xa={L.ty_le_bat_tinh_xa:.1%}, "
                         f"mưa ít={L.ty_le_bat_mua_it:.1%}, cảnh báo đúng={L.ty_le_canh_bao_dung:.1%} "
                         f"(đạt cả ba: {bool(L.dat_ca_ba_muc)}). Cờ D7 không đạt: {', '.join(decision['co_d7_khong_dat']) or 'không'}.\n"
                         f"- Nhận xét: (điền tay)\n")
    print(gains.round(4).to_string(index=False))
    print(main_levels[["ty_le_bat_tinh_xa", "ty_le_bat_mua_it", "ty_le_canh_bao_dung", "so_canh_bao", "bao_nham"]].round(3).to_string())
    print(by_dist.round(3).to_string())
    print(json.dumps(decision, ensure_ascii=False, indent=2))
    if args.thu:
        print("Lượt chạy thử trên tập con: con số không dùng để kết luận.")


if __name__ == "__main__":
    main()
