"""Xem nhanh mưa dự báo GEFS theo tỉnh trước khi quyết định huấn luyện (hướng 3).

Với mỗi thời điểm t của bảng mùa học: lấy bản phát 00 UTC mới nhất đã có tại t (trễ 6 giờ),
cộng mưa dự báo từ t đến t + 24 giờ, gộp theo tỉnh (trung bình và lớn nhất trên các ô của tỉnh).
Mùa 1998–1999 không có GEFS: để trống, chỉ chấm trên các dòng có GEFS.

Đo: khả năng tách đơn biến (ROC-AUC) ở toàn bộ, tỉnh xa > 500 km, mưa 24 giờ trước < 5 mm;
và ghép logistic với dự báo LGB2 ngoài phần học trên 5 cách chia.

Chạy từ thư mục gốc:
    .venv/bin/python scripts/huan_luyen/kiem_nhanh_gefs.py --jobs 12

Không đọc mùa test; không ghi đè bảng.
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
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts" / "huan_luyen"))
sys.path.insert(0, str(ROOT / "scripts" / "xu_ly"))

from forecasting.bao import gefs, scores  # noqa: E402
from forecasting.bao.dataset import load_training  # noqa: E402
from forecasting.utils import load_config  # noqa: E402
from them_mua_6h import load_provinces  # noqa: E402
from train_huong2 import git_state, log_line, sha256  # noqa: E402

GEFS_DIR = ROOT / "data" / "raw" / "gefs_du_bao"
CHECK = ROOT / "experiments" / "kiem_gio_huong2_20261205_034852" / "du_bao_5_cach_chia.csv.gz"
AUC_MIN = 0.85
RULE = (f"Đi tiếp huấn luyện LGB2 thêm mưa GEFS khi (1) ROC-AUC đơn biến của mưa GEFS trung bình tỉnh đạt từ "
        f"{AUC_MIN} ở ít nhất một trong hai nhóm yếu (tỉnh cách tâm > 500 km; mưa 24 giờ trước < 5 mm) và (2) ghép "
        f"logistic với dự báo LGB2 làm BSS tăng ở ít nhất 4/5 cách gán phần. Chỉ chấm trên dòng có GEFS (2000–2019).")
SUB_LAT = np.where((gefs.LAT >= 5) & (gefs.LAT <= 30))[0]
SUB_LON = np.where((gefs.LON >= 100) & (gefs.LON <= 115))[0]


def per_issue(path, starts, masks):
    """Mưa 24 giờ theo tỉnh cho các giờ bắt đầu cần dùng của một bản phát."""
    fields = gefs.six_hour_fields(path)
    out = {}
    for s in starts:
        total = gefs.window_total(fields, s)[np.ix_(SUB_LAT, SUB_LON)]
        out[s] = (np.array([total[m].mean() for m in masks]), np.array([total[m].max() for m in masks]))
    return path.name, out


def auc(y, x):
    return float(roc_auc_score(y, x)) if 0 < y.sum() < len(y) else np.nan


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--config", default=ROOT / "configs" / "bao.yaml")
    args = ap.parse_args()
    cfg = load_config(args.config)
    h, h2 = cfg["huan_luyen"], cfg["huan_luyen_huong2"]
    commit, dirty = git_state()
    table_path = ROOT / h2["bang"]
    table = load_training(table_path, ROOT / h["gan_phan"], cfg)
    label = h["nhan"]

    run_id = f"kiem_nhanh_gefs_{datetime.now():%Y%m%d_%H%M%S}"
    out = ROOT / "experiments" / run_id
    out.mkdir(parents=True)
    ledger = ROOT / "experiments" / "so_thi_nghiem.md"
    log_line(ledger, f"## {run_id}\n\n- Mục tiêu: xem nhanh mưa dự báo GEFS theo tỉnh (hướng 3) trước khi huấn luyện.\n"
                     f"- Luật (ghi trước khi tính): {RULE}\n"
                     f"- Mã: {commit}{' (script chưa commit)' if dirty else ''}; bảng: {sha256(table_path)[:12]}.")

    provinces = load_provinces(cfg, (gefs.LAT[SUB_LAT], gefs.LON[SUB_LON]))
    masks = provinces.masks(gefs.LAT[SUB_LAT], gefs.LON[SUB_LON])
    if not all(m.any() for m in masks):
        raise ValueError("Có tỉnh không có ô GEFS")
    times = pd.DataFrame({"t": sorted(table.t.unique())})
    times["phat"] = times.t.map(lambda t: gefs.issue_time(t.to_pydatetime()))
    times["bat_dau"] = times.t.map(lambda t: gefs.lead_start(t.to_pydatetime()))
    times["tep"] = times.phat.map(lambda d: GEFS_DIR / str(d.year) / f"apcp_sfc_{d:%Y%m%d}00_c00.grib2")
    have = times.tep.map(Path.exists)
    if (times[~have].phat.dt.year >= 2000).any():
        raise FileNotFoundError(f"Thiếu tệp GEFS: {times[~have & (times.phat.dt.year >= 2000)].tep.tolist()[:5]}")
    jobs = times[have].groupby("tep").bat_dau.apply(lambda s: sorted(set(s)))
    print(f"Giải {len(jobs)} bản phát GEFS ({(~have).sum()} thời điểm 1998–1999 không có)...", flush=True)
    done = dict(Parallel(n_jobs=args.jobs, verbose=2)(delayed(per_issue)(p, s, masks) for p, s in jobs.items()))

    rows = []
    for r in times[have].itertuples():
        mean, peak = done[r.tep.name][r.bat_dau]
        rows.append(pd.DataFrame({"t": r.t, "tinh": provinces.names, "gefs_tb": mean, "gefs_max": peak}))
    extra = pd.concat(rows, ignore_index=True)
    extra.to_csv(out / "mua_gefs_tinh.csv.gz", index=False, float_format="%.3f")

    pred = pd.read_csv(CHECK, parse_dates=["t"])
    d = table.merge(extra, on=["t", "tinh"], how="inner", validate="many_to_one")
    d = d.merge(pred.drop(columns=["nhom", label]), on=["sid", "t", "tinh"], validate="one_to_one")
    y = d[label].to_numpy(int)
    groups = {"tat_ca": np.ones(len(d), bool), "tinh_xa": (d.kc_tinh_gan_km > 500).to_numpy(),
              "mua_it": (d.mua_truoc24_tb < 5).to_numpy()}
    compare = ["gefs_tb", "gefs_max", "h2_hoi_tu_300", "log_mua_truoc6_tb", "kc_tinh_gan_km", "LGB2__phan_1"]
    sign = {"kc_tinh_gan_km": -1}
    auc_table = pd.DataFrame({g: {c: auc(y[m], sign.get(c, 1) * d[c].to_numpy()[m]) for c in compare}
                              for g, m in groups.items()})
    auc_table.loc["so_su_kien"] = {g: int(y[m].sum()) for g, m in groups.items()}
    auc_table.to_csv(out / "auc_don_bien.csv")

    logit = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))
    folds = pd.read_csv(ROOT / h["gan_phan"])
    d = d.drop(columns=[c for c in d.columns if c.startswith("phan_")]).merge(folds, on="nhom")
    gains = []
    for c in [c for c in folds.columns if c.startswith("phan_")]:
        base, ref = logit(d[f"LGB2__{c}"].to_numpy()), d[f"khoang_cach__{c}"].to_numpy()
        z = np.log1p(d[["gefs_tb", "gefs_max"]].to_numpy())
        p0, p1 = np.zeros(len(d)), np.zeros(len(d))
        for f in np.unique(d[c]):
            tr, te = (d[c] != f).to_numpy(), (d[c] == f).to_numpy()
            for x, p in ((base[:, None], p0), (np.column_stack([base, z]), p1)):
                p[te] = LogisticRegression(max_iter=2000).fit(x[tr], y[tr]).predict_proba(x[te])[:, 1]
        row = {"cach_chia": c, "hieu_bss": scores.skill(y, p1, ref) - scores.skill(y, p0, ref)}
        for g, m in groups.items():
            row[f"bat_0.2_{g}"] = f"{int(((p0 >= .2) & (y == 1) & m).sum())}->{int(((p1 >= .2) & (y == 1) & m).sum())}"
        gains.append(row)
    gains = pd.DataFrame(gains)
    gains.to_csv(out / "ghep_lgb2.csv", index=False)

    ok_auc = bool(max(auc_table.loc["gefs_tb", "tinh_xa"], auc_table.loc["gefs_tb", "mua_it"]) >= AUC_MIN)
    ok_gain = bool((gains.hieu_bss > 0).sum() >= 4)
    summary = {"di_tiep": ok_auc and ok_gain, "dat_auc": ok_auc, "dat_ghep": ok_gain,
               "hieu_bss_tb": float(gains.hieu_bss.mean()), "so_cach_chia_duong": int((gains.hieu_bss > 0).sum()),
               "dong_co_gefs": len(d), "su_kien_co_gefs": int(y.sum()),
               "tuong_quan_gefs_thuc_te": float(np.corrcoef(d.gefs_tb, d.mua_24h_tb)[0, 1])}
    (out / "ket_luan.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    log_line(ledger, f"- Kết quả: đi tiếp: {'có' if summary['di_tiep'] else 'không'}. AUC gefs_tb tỉnh xa "
                     f"{auc_table.loc['gefs_tb', 'tinh_xa']:.3f}, mưa ít {auc_table.loc['gefs_tb', 'mua_it']:.3f}; "
                     f"ghép với LGB2 tăng BSS TB {summary['hieu_bss_tb']:+.4f} ({summary['so_cach_chia_duong']}/5).\n"
                     f"- Nhận xét: (điền tay)\n")
    print(auc_table.round(3).to_string())
    print(gains.round(4).to_string(index=False))
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
