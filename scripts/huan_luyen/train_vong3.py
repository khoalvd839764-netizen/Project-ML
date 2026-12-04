"""Vòng huấn luyện 3: M5 (tần suất tỉnh), M6 (mưa 6h), M7 (trên cao), LGB2, hiệu chỉnh và mốc nguy cơ.

Chạy từ thư mục gốc:
    .venv/bin/python scripts/huan_luyen/train_vong3.py --thu     # chạy thử trên tập con, chỉ để bắt lỗi
    .venv/bin/python scripts/huan_luyen/train_vong3.py           # chạy chính thức (mã phải đã commit)

Kết quả ghi vào experiments/vong3_<thời gian>/; lượt chính thức ghi thêm vào experiments/so_thi_nghiem.md.
"""
import argparse
import hashlib
import json
import platform
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import joblib
import lightgbm
import numpy as np
import pandas as pd
import sklearn

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from forecasting.bao import scores  # noqa: E402
from forecasting.bao.cv import Spec, choose_c, lgbm_grid, nested_cv, predict, time_split  # noqa: E402
from forecasting.bao.dataset import load_training, subset_for_trial  # noqa: E402
from forecasting.bao.vong3 import (  # noqa: E402
    accept_4_of_5,
    apply_sigmoid,
    choose_lgb2,
    find_risk_thresholds,
    fit_sigmoid,
    inner_oof_predictions,
    nested_cv_calibrated,
    reliability_table,
)
from forecasting.utils import load_config, set_seed  # noqa: E402

CODE_PATHS = ["src", "scripts", "configs", "tests"]


def git_state():
    """A3: mã commit và việc còn thay đổi chưa commit trong phần mã, cấu hình."""
    def run(*args):
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    return run("rev-parse", "HEAD"), bool(run("status", "--porcelain", "--", *CODE_PATHS))


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def log_line(path, text):
    if not path.exists():
        path.write_text("# Sổ thí nghiệm\n\n", encoding="utf-8")
    with open(path, "a", encoding="utf-8") as f:
        f.write(text + "\n")


def features_through(nhom_bien, stop_group):
    cols = []
    for name, group_cols in nhom_bien.items():
        cols.extend(group_cols)
        if name == stop_group:
            return cols
    raise KeyError(f"Không thấy nhóm biến {stop_group}")


def verify_vong1_match(predictions, moc_chinh, vong1_path, tol=1e-6):
    """Kiểm tra dự báo M3 trùng với vòng 1 (lệch không quá 1e-6, ghép theo sid, t, tinh)."""
    v1 = pd.read_csv(vong1_path, usecols=["sid", "t", "tinh", moc_chinh], parse_dates=["t"])
    cur = predictions[["sid", "t", "tinh", moc_chinh]].copy()
    for df in (v1, cur):
        df["sid"] = df["sid"].astype(str)
        df["tinh"] = df["tinh"].astype(str)
        df["t"] = pd.to_datetime(df["t"])
    merged = cur.merge(v1, on=["sid", "t", "tinh"], how="inner", validate="one_to_one", suffixes=("_v3", "_v1"))
    if len(merged) != len(cur) or len(merged) != len(v1):
        raise ValueError(f"Số dòng ghép với vòng 1 không khớp: v3={len(cur)}, v1={len(v1)}, ghep={len(merged)}")
    max_diff = float(np.max(np.abs(merged[f"{moc_chinh}_v3"] - merged[f"{moc_chinh}_v1"])))
    if max_diff > tol:
        raise ValueError(f"Dự báo {moc_chinh} lệch vòng 1 tới {max_diff:.3e} (> {tol:.0e})")
    return max_diff


def by_province_table(predictions, label, model_names):
    """Tổng xác suất, số sự kiện và tỷ số (tổng xác suất / số sự kiện) theo từng tỉnh và mô hình."""
    rows = []
    for tinh, g in predictions.groupby("tinh", sort=True):
        ev = int(g[label].sum())
        for name in model_names:
            prob_sum = float(g[name].sum())
            rows.append({
                "tinh": tinh,
                "mo_hinh": name,
                "so_dong": len(g),
                "su_kien": ev,
                "tong_xac_suat": prob_sum,
                "ty_so": float(prob_sum / ev) if ev > 0 else np.nan,
            })
    return pd.DataFrame(rows)


def low_rain_recall_table(table, predictions, label, model_names, rain_lt=5.0, prob_ge=0.2):
    """Tỷ lệ bắt được (p >= 0,2) khi mua_truoc24_tb < 5 mm."""
    mask = (table["mua_truoc24_tb"] < rain_lt).to_numpy() & (table[label].to_numpy(dtype=int) == 1)
    n_events = int(mask.sum())
    rows = []
    for name in model_names:
        caught = int((predictions.loc[mask, name].to_numpy() >= prob_ge).sum()) if n_events else 0
        rows.append({
            "mo_hinh": name,
            "su_kien_mua_it": n_events,
            "bat_duoc": caught,
            "ty_le_bat": float(caught / n_events) if n_events else np.nan,
        })
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--thu", action="store_true", help="chạy thử trên tập con, ít lần bootstrap")
    parser.add_argument("--cho-phep-chua-commit", action="store_true",
                        help="chạy chính thức khi mã chưa commit; việc này được ghi vào sổ")
    parser.add_argument("--config", default=ROOT / "configs" / "bao.yaml")
    args = parser.parse_args()

    cfg = load_config(args.config)
    h = cfg["huan_luyen"]
    h3 = cfg["huan_luyen_vong3"]
    set_seed(cfg["seed"])
    commit, dirty = git_state()
    if dirty and not (args.thu or args.cho_phep_chua_commit):
        raise SystemExit("Mã hoặc cấu hình chưa commit (tiêu chí A3). Commit trước, hoặc dùng --thu để chạy thử.")

    table_path = ROOT / h3["bang"]
    folds_path = ROOT / h["gan_phan"]
    table = load_training(table_path, folds_path, cfg)
    if args.thu:
        table = subset_for_trial(table, cfg)
    label, main_folds = h["nhan"], h["cach_chia_chinh"]
    assignments = [c for c in pd.read_csv(folds_path, nrows=0).columns if c.startswith("phan_")]
    n_boot = h["chay_thu"]["bootstrap"] if args.thu else h["bootstrap"]
    rule_4_5 = h["nhan_nhom_bien"]["so_cach_chia_tot_hon"]

    run_id = f"{'thu_vong3' if args.thu else 'vong3'}_{datetime.now():%Y%m%d_%H%M%S}"
    base = ROOT / h["thu_muc_ra"]
    out = base / "experiments" / run_id
    out.mkdir(parents=True)
    shutil.copy(args.config, out / "cau_hinh.yaml")
    shutil.copy(folds_path, out / "gan_phan.csv")
    info = {
        "ma_luot": run_id, "chay_thu": args.thu, "commit": commit, "chua_commit": dirty,
        "bang_sha256": sha256(table_path), "gan_phan_sha256": sha256(folds_path), "seed": cfg["seed"],
        "python": platform.python_version(), "sklearn": sklearn.__version__,
        "lightgbm": lightgbm.__version__, "numpy": np.__version__, "pandas": pd.__version__,
        "dong": len(table), "nhom": int(table.nhom.nunique()), "su_kien": int(table[label].sum()),
    }
    (out / "thong_tin.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")

    moc_chinh = h3["moc_chinh"]
    ledger = base / "experiments" / "so_thi_nghiem.md"
    if not args.thu:  # A1: ghi mục tiêu và điều kiện nhận trước khi chạy
        log_line(ledger, f"## {run_id}\n\n"
                         f"- Mục tiêu: vòng 3 — M5 (tần suất tỉnh), M6 (mưa 6 giờ), M7 (trên cao nếu có), "
                         f"LGB2, hiệu chỉnh xác suất và mốc mức nguy cơ.\n"
                         f"- Điều kiện nhận M5, M6, M7: hiệu BSS (so với {h['baseline_chinh']}) trung bình dương "
                         f"và dương ở ít nhất {rule_4_5}/5 cách gán phần.\n"
                         f"- Điều kiện chọn {h3['lightgbm']['ten']}: khoảng tin cậy 95% của hiệu Brier "
                         f"(logistic tốt nhất trừ {h3['lightgbm']['ten']}), bootstrap cặp theo nhóm bão, "
                         f"nằm hoàn toàn trên 0.\n"
                         f"- Điều kiện nhận hiệu chỉnh sigmoid: Brier trung bình giảm và giảm ở ít nhất "
                         f"{h3['hieu_chinh']['so_cach_chia_tot_hon']}/5 cách gán phần.\n"
                         f"- Mã: {commit}{' (còn thay đổi chưa commit)' if dirty else ''}; "
                         f"bảng: {info['bang_sha256'][:12]}.")

    predictions = table[["sid", "t", "tinh", "nhom", "mua_bao", label]].copy()
    cache, runs = {}, []

    def run(spec, column):
        if (spec.name, column) not in cache:
            print(f"  {spec.name} · {column}", flush=True)
            cache[spec.name, column], r = nested_cv(spec, cfg, table, column)
            runs.extend(r)
        return cache[spec.name, column]

    y = table[label].to_numpy(dtype=int)
    grid_c = tuple(h["C"])
    baselines = [Spec(name, None if name == "tan_suat_tinh" else features)
                 for name, features in h["baseline"].items()]
    reference = next(s for s in baselines if s.name == h["baseline_chinh"])
    m3_spec = Spec(moc_chinh, features_through(h["nhom_bien"], moc_chinh), grid_c)
    for column in assignments:
        for spec in baselines + [m3_spec]:
            run(spec, column)

    # Thứ tự: M5 -> M6 -> M7 -> LGB2
    best_logistic = m3_spec
    use_freq = False
    added_rain6 = False
    added_upper = False
    group_decisions = []

    def eval_candidate(new_spec, base_spec, note=""):
        gains = [scores.skill(y, run(new_spec, c), run(reference, c))
                 - scores.skill(y, run(base_spec, c), run(reference, c)) for c in assignments]
        accepted = accept_4_of_5(gains, rule_4_5)
        group_decisions.append({
            "mo_hinh": new_spec.name, "so_voi": base_spec.name, "trang_thai": "chạy",
            "hieu_bss_trung_binh": float(np.mean(gains)),
            "so_cach_chia_tot_hon": sum(g > 0 for g in gains),
            "nhan": accepted, "ghi_chu": note,
            **{f"hieu_{c}": g for c, g in zip(assignments, gains)},
        })
        return accepted

    # 1. M5: M3 + logit tần suất tỉnh
    m5_spec = Spec(h3["m5"]["ten"], list(m3_spec.features), grid_c, kind="b4")
    if eval_candidate(m5_spec, best_logistic):
        best_logistic = m5_spec
        use_freq = True

    # 2. M6: bản tốt nhất sau M5 + mưa 6 giờ
    m6_cols = list(h3["m6"]["bien"])
    m6_spec = Spec(h3["m6"]["ten"], best_logistic.features + m6_cols, grid_c,
                   kind="b4" if use_freq else "auto")
    if eval_candidate(m6_spec, best_logistic):
        best_logistic = m6_spec
        added_rain6 = True

    # 3. M7: bản tốt nhất sau M6 + biến trên cao (nếu có trong bảng)
    m7_cols = list(h3["m7"]["bien"])
    has_upper = all(c in table.columns for c in m7_cols)
    m7_spec = None
    m7_skip_reason = None
    if has_upper:
        m7_spec = Spec(h3["m7"]["ten"], best_logistic.features + m7_cols, grid_c,
                       kind="b4" if use_freq else "auto")
        if eval_candidate(m7_spec, best_logistic):
            best_logistic = m7_spec
            added_upper = True
    else:
        missing_u = [c for c in m7_cols if c not in table.columns]
        m7_skip_reason = f"Chưa có dữ liệu khí quyển trên cao trong bảng ({', '.join(missing_u)})."
        print(f"  Bỏ qua {h3['m7']['ten']}: {m7_skip_reason}", flush=True)
        group_decisions.append({
            "mo_hinh": h3["m7"]["ten"], "so_voi": best_logistic.name, "trang_thai": "bỏ qua",
            "hieu_bss_trung_binh": np.nan, "so_cach_chia_tot_hon": 0,
            "nhan": False, "ghi_chu": m7_skip_reason,
        })

    # 4. LGB2: chỉ chạy khi M5, M6 hoặc M7 được nhận
    lgb_spec = None
    any_accepted = use_freq or added_rain6 or added_upper
    if any_accepted:
        lgb_cols = [c for g in h3["lightgbm"]["nhom_bien"] for c in h["nhom_bien"][g]]
        if added_rain6:
            lgb_cols = lgb_cols + m6_cols
        if added_upper:
            lgb_cols = lgb_cols + m7_cols
        lgb_spec = Spec(h3["lightgbm"]["ten"], lgb_cols, lgbm_grid(cfg),
                        kind="lgb_freq" if use_freq else "lightgbm")
        for column in assignments:
            run(lgb_spec, column)
    else:
        print("  Bỏ qua LGB2 vì không có nhóm nào (M5, M6, M7) được nhận.", flush=True)

    candidates = [m3_spec, m5_spec, m6_spec] + ([m7_spec] if m7_spec else []) + ([lgb_spec] if lgb_spec else [])
    specs = baselines + candidates
    for spec in specs:
        predictions[spec.name] = run(spec, main_folds)
    assert len(predictions) == len(table)

    vong1_diff = None
    if not args.thu:
        vong1_diff = verify_vong1_match(predictions, moc_chinh, ROOT / h3["vong1_du_bao"])
        print(f"  khớp vòng 1 ({moc_chinh}): lệch tối đa {vong1_diff:.3e}", flush=True)

    print("  chỉ số và khoảng tin cậy", flush=True)
    land = table.kc_dat_lien_km == 0
    subsets = {"tat_ca": np.ones(len(table), bool),
               "tinh_gan": (table.kc_tinh_gan_km < h["tinh_gan_km"]).to_numpy(),
               "tam_tren_dat": land.to_numpy(), "tam_ngoai_khoi": (~land).to_numpy(),
               "co_gio_cma": (table.thieu_cma == 0).to_numpy(), "thieu_gio_cma": (table.thieu_cma == 1).to_numpy()}
    ref_names = tuple(dict.fromkeys(["tan_suat_tinh", reference.name, "mua_truoc", moc_chinh, best_logistic.name]))
    metrics, comparisons = [], []
    for subset, mask in subsets.items():
        part = predictions[mask]
        if not part[label].sum():
            continue
        yy, groups = part[label].to_numpy(dtype=int), part.nhom.to_numpy()
        index, counts = scores.group_draws(groups, n_boot, cfg["seed"])
        for spec in specs:
            p = part[spec.name].to_numpy()
            metrics.append({"tap": subset, "mo_hinh": spec.name,
                            **scores.describe(yy, p, groups, index, counts)})
            for ref in ref_names:
                if ref != spec.name:
                    comparisons.append({"tap": subset, "mo_hinh": spec.name, "so_voi": ref,
                                        **scores.compare(yy, p, part[ref].to_numpy(), index, counts)})

    # Chọn mô hình: LGB2 so với best_logistic
    chon_lgb2 = False
    lgb_vs_log = None
    chosen_spec = best_logistic
    if lgb_spec is not None:
        lgb_vs_log = next(c for c in comparisons if c["tap"] == "tat_ca"
                          and c["mo_hinh"] == lgb_spec.name and c["so_voi"] == best_logistic.name)
        chon_lgb2 = choose_lgb2(lgb_vs_log["hieu_brier_thap"])
        if chon_lgb2:
            chosen_spec = lgb_spec

    # 3.6 Hiệu chỉnh xác suất (chỉ cho mô hình được chọn)
    print(f"  hiệu chỉnh xác suất cho {chosen_spec.name}", flush=True)
    eps = float(h3["hieu_chinh"]["ep_logit"])
    cal_cache = {}
    brier_orig, brier_cal = [], []
    for c in assignments:
        raw_c, cal_c = nested_cv_calibrated(chosen_spec, cfg, table, c, eps)
        cal_cache[c] = cal_c
        brier_orig.append(scores.brier(y, run(chosen_spec, c)))
        brier_cal.append(scores.brier(y, cal_c))
    cal_diffs = [o - cal for o, cal in zip(brier_orig, brier_cal)]
    cal_accepted = accept_4_of_5(cal_diffs, h3["hieu_chinh"]["so_cach_chia_tot_hon"])

    p_raw_main = predictions[chosen_spec.name].to_numpy()
    p_cal_main = cal_cache[main_folds]
    p_final_main = p_cal_main if cal_accepted else p_raw_main
    predictions[f"{chosen_spec.name}_hieu_chinh"] = p_cal_main
    predictions["du_bao_cuoi"] = p_final_main

    rel_before = reliability_table(y, p_raw_main).assign(giai_doan="truoc_hieu_chinh")
    rel_after = reliability_table(y, p_cal_main).assign(giai_doan="sau_hieu_chinh")
    pd.concat([rel_before, rel_after], ignore_index=True).to_csv(out / "do_tin_cay.csv", index=False)

    # 3.7 Mốc mức nguy cơ trên dự báo kiểm chứng sau 3.6
    cfg_moc = h3["moc_nguy_co"]
    risk_main = find_risk_thresholds(y, p_final_main, cfg_moc)
    risk_by_assign = {c: find_risk_thresholds(y, cal_cache[c] if cal_accepted else run(chosen_spec, c), cfg_moc)
                      for c in assignments}
    risk_rows = []
    for level in ("trung_binh", "cao", "rat_cao"):
        vals = [risk_by_assign[c][level] for c in assignments if risk_by_assign[c][level] is not None]
        detail = risk_main["chi_tiet"][level]
        risk_rows.append({
            "muc": level,
            "moc": detail["moc"],
            "so_dong": detail["so_dong"],
            "ty_le_su_kien_that": detail["ty_le_su_kien_that"],
            "phan_su_kien_bat_duoc": detail["phan_su_kien_bat_duoc"],
            "min_5_cach_chia": float(min(vals)) if vals else np.nan,
            "max_5_cach_chia": float(max(vals)) if vals else np.nan,
            "std_5_cach_chia": float(np.std(vals)) if vals else np.nan,
            "thoa_tang_dan": risk_main["thoa_tang_dan"],
        })
    pd.DataFrame(risk_rows).to_csv(out / "moc_nguy_co.csv", index=False)

    # Báo cáo thêm: theo tỉnh và mưa < 5 mm
    model_names = [s.name for s in specs]
    by_province_table(predictions, label, model_names).to_csv(out / "theo_tinh.csv", index=False)
    low_rain = low_rain_recall_table(table, predictions, label, model_names,
                                     h3["chan_doan"]["mua_it_mm"], h3["chan_doan"]["moc_bat"])
    low_rain.to_csv(out / "bat_mua_it.csv", index=False)

    # Dao động, theo thời gian, cờ
    spread = [{"cach_chia": c, "mo_hinh": s.name, "brier": scores.brier(y, run(s, c)),
               "bss_khoang_cach": scores.skill(y, run(s, c), run(reference, c))}
              for c in assignments for s in specs]

    timed = []
    last = h["chia_thoi_gian"]["hoc_den_mua"]
    season = table.groupby("nhom").mua_bao.transform("min")
    if table[season <= last][label].sum() and table[season > last][label].sum():
        results = {s.name: time_split(s, cfg, table, main_folds, last) for s in specs}
        rows = results[reference.name][0]
        yy, groups = table.loc[rows, label].to_numpy(dtype=int), table.loc[rows, "nhom"].to_numpy()
        index, counts = scores.group_draws(groups, n_boot, cfg["seed"])
        for name, (_, p, param) in results.items():
            timed.append({"mo_hinh": name, "tham_so": str(param), **scores.describe(yy, p, groups, index, counts),
                          **scores.compare(yy, p, results[reference.name][1], index, counts)})

    limits = h["co_nghi_ngo"]
    runs_table = pd.DataFrame(runs)
    flags = []
    p_ref = predictions[reference.name].to_numpy()
    for spec in candidates:
        p = predictions[spec.name].to_numpy()
        vs_frequency = scores.skill(y, p, predictions.tan_suat_tinh)
        vs_distance = scores.skill(y, p, p_ref)
        pr = next(m["pr_auc"] for m in metrics if m["tap"] == "tat_ca" and m["mo_hinh"] == spec.name)

        def train_brier(name):
            r = runs_table[(runs_table.mo_hinh == name) & (runs_table.cach_chia == main_folds)]
            return float(np.average(r.brier_phan_hoc, weights=r.so_dong_hoc))

        gap = (1 - train_brier(spec.name) / train_brier(reference.name)) - vs_distance
        flags += [
            {"ma": "D5", "mo_hinh": spec.name, "dat": bool(vs_frequency > 0)},
            {"ma": "D6", "mo_hinh": spec.name,
             "dat": bool(pr <= limits["pr_auc_tren"] and vs_distance <= limits["bss_khoang_cach_tren"])},
            {"ma": "D7", "mo_hinh": spec.name, "dat": bool(gap <= limits["chenh_hoc_kiem_chung"])},
        ]
    flags.append({"ma": "hội tụ", "mo_hinh": "mọi lượt", "dat": bool(runs_table.hoi_tu.all())})

    # Lưu mô hình cuối, phép hiệu chỉnh và ba mốc cùng nhau trong models/
    best_param, _ = choose_c(chosen_spec, cfg, table, main_folds)
    _, final_model = predict(chosen_spec, cfg, best_param, table, table.head(1))
    final_calibrator = None
    if cal_accepted:
        oof_full = inner_oof_predictions(chosen_spec, cfg, table, main_folds)
        final_calibrator = fit_sigmoid(oof_full, y, eps)

    model_dir = base / "models" / run_id
    model_dir.mkdir(parents=True)
    joblib.dump({
        "mo_hinh": final_model,
        "ten": chosen_spec.name,
        "bien": chosen_spec.features,
        "cot": chosen_spec.columns,
        "tham_so": best_param if isinstance(best_param, (int, float, np.number)) else best_param.to_dict(),
        "hieu_chinh_duoc_nhan": cal_accepted,
        "hieu_chinh": final_calibrator,
        "moc_nguy_co": {
            "trung_binh": risk_main["trung_binh"],
            "cao": risk_main["cao"],
            "rat_cao": risk_main["rat_cao"],
            "thoa_tang_dan": risk_main["thoa_tang_dan"],
        },
    }, model_dir / "mo_hinh_cuoi.joblib")

    if lgb_spec is not None:
        lgb_param, _ = choose_c(lgb_spec, cfg, table, main_folds)
        _, final_lgb = predict(lgb_spec, cfg, lgb_param, table, table.head(1))
        if lgb_spec.kind == "lgb_freq":
            x_mat = final_lgb[0].transform(table[lgb_spec.columns])
            booster = final_lgb[-1].booster_
            col_names = ["logit_tan_suat_tinh"] + list(lgb_spec.features)
        else:
            x_mat = table[lgb_spec.columns]
            booster = final_lgb.booster_
            col_names = list(lgb_spec.columns)
        contrib = booster.predict(x_mat, pred_contrib=True)
        pd.DataFrame({"bien": col_names, "dong_gop_tb": np.abs(contrib[:, :-1]).mean(axis=0)}) \
            .sort_values("dong_gop_tb", ascending=False).to_csv(out / "dong_gop_bien.csv", index=False)

    decision = {
        "mo_hinh_duoc_chon": chosen_spec.name,
        "logistic_tot_nhat": best_logistic.name,
        "nhan_m5": use_freq,
        "nhan_m6": added_rain6,
        "nhan_m7": added_upper,
        "bo_qua_m7": m7_skip_reason,
        "chon_lgb2": chon_lgb2,
        "hieu_brier_log_tru_lgb2": lgb_vs_log["hieu_brier"] if lgb_vs_log else None,
        "hieu_brier_thap": lgb_vs_log["hieu_brier_thap"] if lgb_vs_log else None,
        "hieu_brier_cao": lgb_vs_log["hieu_brier_cao"] if lgb_vs_log else None,
        "hieu_chinh_duoc_nhan": cal_accepted,
        "giam_brier_hieu_chinh_tb": float(np.mean(cal_diffs)),
        "so_cach_chia_hieu_chinh_tot_hon": sum(d > 0 for d in cal_diffs),
        "moc_nguy_co": {
            "trung_binh": risk_main["trung_binh"],
            "cao": risk_main["cao"],
            "rat_cao": risk_main["rat_cao"],
            "thoa_tang_dan": risk_main["thoa_tang_dan"],
        },
        "lech_toi_da_vong1": vong1_diff,
    }
    (out / "quyet_dinh.json").write_text(json.dumps(decision, ensure_ascii=False, indent=2), encoding="utf-8")

    predictions.to_csv(out / "du_bao_kiem_chung.csv.gz", index=False)
    for name, data in (("chi_so", metrics), ("so_sanh", comparisons), ("nhom_bien", group_decisions),
                       ("cach_chia", spread), ("theo_thoi_gian", timed), ("co", flags)):
        pd.DataFrame(data).to_csv(out / f"{name}.csv", index=False)
    runs_table.to_csv(out / "tung_luot.csv", index=False)

    failed = [f"{f['ma']} {f['mo_hinh']}" for f in flags if not f["dat"]]
    if not args.thu:
        main_cmp = next(c for c in comparisons if c["tap"] == "tat_ca"
                        and c["mo_hinh"] == chosen_spec.name and c["so_voi"] == reference.name)
        log_line(ledger, f"- Chọn: {chosen_spec.name} (logistic tốt nhất: {best_logistic.name}). "
                         f"BSS so với {reference.name}: {main_cmp['bss']:.3f} "
                         f"[{main_cmp['bss_thap']:.3f}; {main_cmp['bss_cao']:.3f}].\n"
                         f"- M7: {m7_skip_reason or ('nhận' if added_upper else 'không nhận')}.\n"
                         f"- Hiệu chỉnh sigmoid: {'nhận' if cal_accepted else 'giữ gốc'} "
                         f"(giảm Brier TB {np.mean(cal_diffs):.6f}, {sum(d > 0 for d in cal_diffs)}/5 cách chia).\n"
                         f"- Mốc nguy cơ: TB={risk_main['trung_binh']}, Cao={risk_main['cao']}, "
                         f"Rất cao={risk_main['rat_cao']} (tăng dần: {risk_main['thoa_tang_dan']}).\n"
                         f"- Cờ không đạt: {', '.join(failed) or 'không'}.\n- Nhận xét: (điền tay)\n")
    print(f"\nXong. Mô hình được chọn: {chosen_spec.name}. Kết quả: {out}")
    print(f"Cờ không đạt: {', '.join(failed) or 'không'}")
    if args.thu:
        print("Đây là lượt chạy thử trên tập con: con số không dùng để kết luận.")


if __name__ == "__main__":
    main()
