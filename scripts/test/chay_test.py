"""Chạy test MỘT LẦN theo docs/test/01_giao_thuc_test.md.

Học lại khoang_cach, M6, M9, LGB2, LGB4 trên toàn bộ mùa 2000–2019 (tham số chọn bằng vòng trong trên phan_1),
dự báo bảng mùa test, tính chỉ số. Trước khi tính, ghi vào sổ thí nghiệm mã băm của giao thức và mã.
Nếu đã có lượt test, script dừng; chạy lại chỉ khi sửa lỗi kỹ thuật, kèm lý do (--chay-lai "lý do").

Chạy từ thư mục gốc:
    .venv/bin/python scripts/test/chay_test.py
"""
import argparse
import hashlib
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
from forecasting.bao.cv import Spec, choose_c, predict  # noqa: E402
from forecasting.bao.dataset import derive, load_training  # noqa: E402
from forecasting.utils import load_config, set_seed  # noqa: E402
from train_huong2 import build_huong2_specs, evaluate_alarm_levels, git_state, log_line  # noqa: E402

PROTOCOL = ROOT / "docs" / "test" / "01_giao_thuc_test.md"
TEST_TABLE = ROOT / "data" / "processed" / "bang_test_2020_2025.csv.gz"
GEFS_TRAIN = ROOT / "experiments" / "kiem_nhanh_gefs_20261205_041414" / "mua_gefs_tinh.csv.gz"
CODE = [PROTOCOL, Path(__file__), ROOT / "scripts" / "test" / "tao_bang_test.py", ROOT / "src" / "forecasting" / "bao" / "gefs.py",
        ROOT / "scripts" / "huan_luyen" / "train_huong3.py"]
RISK = {"trung_binh": 0.09, "cao": 0.22, "rat_cao": 0.34}
N_BOOT = 2000


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fit_predict(spec, cfg, train, test, fold):
    param, _ = choose_c(spec, cfg, train, fold)
    p, _ = predict(spec, cfg, param, train, test)
    return spec.name, p, param if isinstance(param, (int, float, np.number)) else param.to_dict()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--jobs", type=int, default=5)
    ap.add_argument("--chay-lai", help="lý do chạy lại (chỉ khi sửa lỗi kỹ thuật)")
    ap.add_argument("--config", default=ROOT / "configs" / "bao.yaml")
    args = ap.parse_args()
    previous = sorted((ROOT / "experiments").glob("test_*/ket_qua.json"))
    if previous and not args.chay_lai:
        raise SystemExit(f"Đã có lượt test {previous[-1].parent.name}. Chỉ chạy lại khi sửa lỗi kỹ thuật, kèm --chay-lai.")

    cfg = load_config(args.config)
    h, h2 = cfg["huan_luyen"], cfg["huan_luyen_huong2"]
    bm, label, fold = h2["ba_muc"], h["nhan"], h["cach_chia_chinh"]
    set_seed(cfg["seed"])
    commit, dirty = git_state()

    run_id = f"test_{datetime.now():%Y%m%d_%H%M%S}"
    out = ROOT / "experiments" / run_id
    out.mkdir(parents=True)
    hashes = {p.name: sha(p) for p in CODE + [TEST_TABLE, GEFS_TRAIN]}
    info = {"ma_luot": run_id, "commit": commit, "chua_commit": dirty, "ma_bam": hashes, "chay_lai": args.chay_lai,
            "python": platform.python_version(), "sklearn": sklearn.__version__, "lightgbm": lightgbm.__version__}
    (out / "thong_tin.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    ledger = ROOT / "experiments" / "so_thi_nghiem.md"
    log_line(ledger, f"## {run_id}\n\n- Mục tiêu: chạy test mùa 2020–2025 một lần theo `docs/test/01_giao_thuc_test.md` "
                     f"(mã băm {hashes[PROTOCOL.name][:12]}). Chính: M9; phụ: LGB4; tham chiếu: LGB2, M6; baseline: khoang_cach.\n"
                     f"- Mã: {commit}{' (còn thay đổi chưa commit)' if dirty else ''}; "
                     + ", ".join(f"{k} {v[:12]}" for k, v in hashes.items())
                     + (f"\n- Chạy lại vì: {args.chay_lai}" if args.chay_lai else ""))

    # Học: toàn bộ 2000–2019 có GEFS
    train = load_training(ROOT / h2["bang"], ROOT / h["gan_phan"], cfg)
    train = train.merge(pd.read_csv(GEFS_TRAIN, parse_dates=["t"]), on=["t", "tinh"], how="inner", validate="many_to_one")
    test = derive(pd.read_csv(TEST_TABLE, parse_dates=["t"]))
    test = test[test[label].notna()].reset_index(drop=True)
    for frame in (train, test):
        frame["log_gefs_tb"], frame["log_gefs_max"] = np.log1p(frame.gefs_tb), np.log1p(frame.gefs_max)
    assert train.mua_bao.min() >= 2000 and train.mua_bao.max() <= 2019 and test.mua_bao.min() >= 2020

    baselines, candidates = build_huong2_specs(cfg)
    by = {s.name: s for s in baselines + candidates}
    m6, lgb2 = by["M6"], by["LGB2"]
    specs = [by["khoang_cach"], m6, Spec("M9", list(m6.features) + ["log_gefs_tb", "log_gefs_max"], m6.grid, kind=m6.kind),
             lgb2, Spec("LGB4", list(lgb2.features) + ["gefs_tb", "gefs_max"], lgb2.grid, kind=lgb2.kind)]
    print(f"Học trên {len(train):,} dòng, dự báo {len(test):,} dòng mùa test...", flush=True)
    results = Parallel(n_jobs=args.jobs)(delayed(fit_predict)(s, cfg, train, test, fold) for s in specs)
    P = {n: p for n, p, _ in results}
    params = {n: str(q) for n, _, q in results}

    y = test[label].to_numpy(int)
    groups = test.nhom.to_numpy()
    pred = test[["sid", "t", "tinh", "nhom", "mua_bao", label, "kc_tinh_gan_km", "mua_truoc24_tb", "gefs_tb", "gefs_max",
                 "gefs_ban"]].copy()
    for n, p in P.items():
        pred[n] = p
    pred.to_csv(out / "du_bao_test.csv.gz", index=False)

    def block(mask):
        yy, gg = y[mask], groups[mask]
        index, counts = scores.group_draws(gg, N_BOOT, cfg["seed"])
        metrics = [{"mo_hinh": n, **scores.describe(yy, P[n][mask], gg, index, counts)} for n in P]
        comps = [{"mo_hinh": a, "so_voi": b, **scores.compare(yy, P[a][mask], P[b][mask], index, counts)}
                 for a, b in [(n, "khoang_cach") for n in P if n != "khoang_cach"]
                 + [("M9", "LGB2"), ("LGB4", "LGB2"), ("LGB4", "M9"), ("M9", "M6")]]
        return pd.DataFrame(metrics), pd.DataFrame(comps)

    metrics, comps = block(np.ones(len(test), bool))
    metrics.to_csv(out / "chi_so.csv", index=False)
    comps.to_csv(out / "so_sanh.csv", index=False)
    v12 = (pred.gefs_ban == "v12").to_numpy()
    m12, c12 = block(v12)
    m12.to_csv(out / "chi_so_bo_gefs_v11.csv", index=False)
    c12.to_csv(out / "so_sanh_bo_gefs_v11.csv", index=False)

    levels = pd.DataFrame([{"mo_hinh": n, **evaluate_alarm_levels(test, P[n] >= bm["moc_canh_bao"], label, bm)}
                           for n in P if n != "khoang_cach"])
    levels.to_csv(out / "ba_muc.csv", index=False)

    p9 = P["M9"]
    edges = [0, RISK["trung_binh"], RISK["cao"], RISK["rat_cao"], 1.01]
    band = pd.cut(p9, edges, right=False, labels=["thap", "trung_binh", "cao", "rat_cao"])
    risk = pd.DataFrame({"so_dong": pd.Series(y).groupby(band, observed=False).size(),
                         "su_kien": pd.Series(y).groupby(band, observed=False).sum(),
                         "ty_le_xay_ra": pd.Series(y).groupby(band, observed=False).mean()})
    risk["tu_moc_ty_le_xay_ra"] = [y[p9 >= e].mean() if (p9 >= e).any() else np.nan for e in edges[:-1]]
    risk["tu_moc_bat_duoc"] = [y[p9 >= e].sum() / y.sum() if y.sum() else np.nan for e in edges[:-1]]
    risk.to_csv(out / "muc_nguy_co_m9.csv")

    main_cmp = comps[(comps.mo_hinh == "M9") & (comps.so_voi == "khoang_cach")].iloc[0]
    L = levels.set_index("mo_hinh").loc["M9"]
    summary = {"bss_m9": main_cmp.bss, "bss_m9_khoang": [main_cmp.bss_thap, main_cmp.bss_cao],
               "co_ich": bool(main_cmp.bss_thap > 0), "dat_ba_muc_m9": bool(L.dat_ca_ba_muc),
               "ba_muc_m9": {"tinh_xa": L.ty_le_bat_tinh_xa, "mua_it": L.ty_le_bat_mua_it, "canh_bao_dung": L.ty_le_canh_bao_dung},
               "dong": len(test), "su_kien": int(y.sum()), "nhom": int(pd.Series(groups).nunique()),
               "muc_E": metrics.iloc[0].muc_E, "tham_so": params}
    (out / "ket_qua.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2, default=float), encoding="utf-8")
    log_line(ledger, f"- Kết quả: BSS M9 so với khoang_cach {main_cmp.bss:.3f} [{main_cmp.bss_thap:.3f}; {main_cmp.bss_cao:.3f}]; "
                     f"ba mức M9: tỉnh xa={L.ty_le_bat_tinh_xa:.1%}, mưa ít={L.ty_le_bat_mua_it:.1%}, "
                     f"cảnh báo đúng={L.ty_le_canh_bao_dung:.1%} (đạt cả ba: {bool(L.dat_ca_ba_muc)}). "
                     f"{len(test):,} dòng, {int(y.sum())} sự kiện, mức E: {summary['muc_E']}.\n- Nhận xét: (điền tay)\n")
    print(metrics.round(4).to_string(index=False))
    print(comps.round(4).to_string(index=False))
    print(levels[["mo_hinh", "ty_le_bat_tinh_xa", "ty_le_bat_mua_it", "ty_le_canh_bao_dung", "so_canh_bao", "bao_nham"]].round(3).to_string(index=False))
    print(risk.round(3).to_string())
    print(json.dumps(summary, ensure_ascii=False, indent=2, default=float))


if __name__ == "__main__":
    main()
