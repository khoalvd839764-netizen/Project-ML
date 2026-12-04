"""Huấn luyện hướng 2: LGB2 (kiểm khớp vòng 3), LGB3 (9 biến h2_*), M8 (logistic) và LGB3c (đối chứng h2c_*).

Chạy từ thư mục gốc:
    .venv/bin/python scripts/huan_luyen/train_huong2.py --thu     # chạy thử trên tập con, chỉ để bắt lỗi
    .venv/bin/python scripts/huan_luyen/train_huong2.py           # chạy chính thức (mã phải đã commit)

Kết quả ghi vào experiments/huong2_<thời gian>/; lượt chính thức ghi thêm vào experiments/so_thi_nghiem.md.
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
from forecasting.bao.vong3 import accept_4_of_5, inner_oof_predictions  # noqa: E402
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


def build_huong2_specs(cfg):
    """Tạo danh sách các mô hình chuẩn của vòng hướng 2 từ cấu hình."""
    h = cfg["huan_luyen"]
    h3 = cfg["huan_luyen_vong3"]
    h2 = cfg["huan_luyen_huong2"]
    grid_c = tuple(h["C"])
    grid_lgb = lgbm_grid(cfg)

    m3_cols = features_through(h["nhom_bien"], h3["moc_chinh"])
    m6_cols = m3_cols + list(h3["m6"]["bien"])
    lgb2_cols = [c for g in h3["lightgbm"]["nhom_bien"] for c in h["nhom_bien"][g]] + list(h3["m6"]["bien"])
    h2_cols = list(h2["bien_h2"])
    h2c_cols = list(h2["bien_h2c"])

    baselines = [Spec(name, None if name == "tan_suat_tinh" else features)
                 for name, features in h["baseline"].items()]
    m6_spec = Spec(h3["m6"]["ten"], m6_cols, grid_c, kind="b4")
    m8_spec = Spec("M8", m6_cols + h2_cols, grid_c, kind="b4")
    lgb2_spec = Spec(h3["lightgbm"]["ten"], lgb2_cols, grid_lgb, kind="lgb_freq")
    lgb3_spec = Spec("LGB3", lgb2_cols + h2_cols, grid_lgb, kind="lgb_freq")
    lgb3c_spec = Spec("LGB3c", lgb2_cols + h2c_cols, grid_lgb, kind="lgb_freq")
    return baselines, [m6_spec, m8_spec, lgb2_spec, lgb3_spec, lgb3c_spec]


def verify_vong3_match(predictions, model_name, vong3_path, tol=1e-6):
    """Kiểm tra dự báo mô hình trùng với vòng 3 (lệch không quá tol, ghép theo sid, t, tinh)."""
    v3 = pd.read_csv(vong3_path, usecols=["sid", "t", "tinh", model_name], parse_dates=["t"])
    cur = predictions[["sid", "t", "tinh", model_name]].copy()
    for df in (v3, cur):
        df["sid"] = df["sid"].astype(str)
        df["tinh"] = df["tinh"].astype(str)
        df["t"] = pd.to_datetime(df["t"])
    merged = cur.merge(v3, on=["sid", "t", "tinh"], how="inner", validate="one_to_one", suffixes=("_h2", "_v3"))
    if len(merged) != len(cur) or len(merged) != len(v3):
        raise ValueError(f"Số dòng ghép với vòng 3 không khớp: h2={len(cur)}, v3={len(v3)}, ghep={len(merged)}")
    max_diff = float(np.max(np.abs(merged[f"{model_name}_h2"] - merged[f"{model_name}_v3"])))
    if max_diff > tol:
        raise ValueError(f"Dự báo {model_name} lệch vòng 3 tới {max_diff:.3e} (> {tol:.0e})")
    return max_diff


def evaluate_alarm_levels(table, alarm, label, cfg_ba_muc):
    """Đánh giá ba mức đạt mục tiêu trên một mảng cờ cảnh báo (True/False)."""
    y = table[label].to_numpy(dtype=int)
    alarm = np.asarray(alarm, dtype=bool)
    far_mask = (table["kc_tinh_gan_km"] > cfg_ba_muc["tinh_xa_km"]).to_numpy()
    dry_mask = (table["mua_truoc24_tb"] < cfg_ba_muc["mua_it_mm"]).to_numpy()

    ev_far = far_mask & (y == 1)
    ev_dry = dry_mask & (y == 1)
    n_far, n_dry = int(ev_far.sum()), int(ev_dry.sum())
    caught_far = int(alarm[ev_far].sum()) if n_far else 0
    caught_dry = int(alarm[ev_dry].sum()) if n_dry else 0
    rec_far = float(caught_far / n_far) if n_far else np.nan
    rec_dry = float(caught_dry / n_dry) if n_dry else np.nan

    n_alarm = int(alarm.sum())
    tp = int((alarm & (y == 1)).sum())
    fp = int((alarm & (y == 0)).sum())
    prec = float(tp / n_alarm) if n_alarm else np.nan
    total_ev = int(y.sum())
    rec_all = float(tp / total_ev) if total_ev else np.nan

    ok_far = bool(rec_far >= cfg_ba_muc["bat_tinh_xa_it_nhat"]) if n_far else False
    ok_dry = bool(rec_dry >= cfg_ba_muc["bat_mua_it_it_nhat"]) if n_dry else False
    ok_prec = bool(prec >= cfg_ba_muc["canh_bao_dung_it_nhat"]) if n_alarm else False
    return {
        "su_kien_tinh_xa": n_far,
        "bat_tinh_xa": caught_far,
        "ty_le_bat_tinh_xa": rec_far,
        "dat_tinh_xa": ok_far,
        "su_kien_mua_it": n_dry,
        "bat_mua_it": caught_dry,
        "ty_le_bat_mua_it": rec_dry,
        "dat_mua_it": ok_dry,
        "so_canh_bao": n_alarm,
        "canh_bao_dung_so": tp,
        "bao_nham": fp,
        "ty_le_canh_bao_dung": prec,
        "dat_canh_bao_dung": ok_prec,
        "tong_su_kien": total_ev,
        "ty_le_bat_toan_bo": rec_all,
        "dat_ca_ba_muc": bool(ok_far and ok_dry and ok_prec),
    }


def _largest_threshold_for_recall(p_events, min_recall, grid):
    """Mốc lớn nhất trên lưới đạt tỷ lệ bắt ít nhất min_recall trên các dòng sự kiện."""
    if len(p_events) == 0:
        return None
    valid = [float(t) for t in grid if float((p_events >= t).mean()) >= min_recall]
    return max(valid) if valid else 0.0


def nested_cv_group_thresholds(spec, cfg, table, fold_column):
    """Phương án phụ: chọn mốc riêng cho tỉnh xa và mưa ít bên trong phần học của từng lượt vòng ngoài.

    Dòng thuộc cả hai nhóm lấy mốc thấp hơn; dòng khác giữ mốc mặc định (0,2).
    """
    h = cfg["huan_luyen"]
    h2 = cfg["huan_luyen_huong2"]
    bm = h2["ba_muc"]
    label = h["nhan"]
    step = float(h2["moc_rieng_phu"]["buoc"])
    grid = np.round(np.arange(0.0, 1.0, step), 2)
    default_thr = float(bm["moc_canh_bao"])

    folds = table[fold_column].to_numpy()
    thresholds = np.full(len(table), np.nan)
    fold_rows = []
    for f in np.unique(folds):
        train, test = table[folds != f], table[folds == f]
        p_inner = inner_oof_predictions(spec, cfg, train, fold_column)
        y_tr = train[label].to_numpy(dtype=int)

        far_tr = (train["kc_tinh_gan_km"] > bm["tinh_xa_km"]).to_numpy() & (y_tr == 1)
        dry_tr = (train["mua_truoc24_tb"] < bm["mua_it_mm"]).to_numpy() & (y_tr == 1)

        t_far = _largest_threshold_for_recall(p_inner[far_tr], bm["bat_tinh_xa_it_nhat"], grid)
        t_dry = _largest_threshold_for_recall(p_inner[dry_tr], bm["bat_mua_it_it_nhat"], grid)
        t_far_val = default_thr if t_far is None else t_far
        t_dry_val = default_thr if t_dry is None else t_dry

        is_far = (test["kc_tinh_gan_km"] > bm["tinh_xa_km"]).to_numpy()
        is_dry = (test["mua_truoc24_tb"] < bm["mua_it_mm"]).to_numpy()
        thr = np.full(len(test), default_thr, dtype=float)
        thr = np.where(is_far & ~is_dry, t_far_val, thr)
        thr = np.where(~is_far & is_dry, t_dry_val, thr)
        thr = np.where(is_far & is_dry, min(t_far_val, t_dry_val), thr)
        thresholds[folds == f] = thr

        fold_rows.append({
            "mo_hinh": spec.name,
            "cach_chia": fold_column,
            "phan": int(f),
            "moc_tinh_xa": t_far_val,
            "moc_mua_it": t_dry_val,
            "moc_mac_dinh": default_thr,
        })
    return thresholds, pd.DataFrame(fold_rows)


def distance_bins_table(table, predictions, label, model_names, prob_ge=0.2):
    """Tỷ lệ bắt và số sự kiện theo 5 dải khoảng cách tâm bão tới tỉnh."""
    bins = [
        ("duoi_200", -np.inf, 200.0, False),
        ("200_300", 200.0, 300.0, False),
        ("300_500", 300.0, 500.0, False),
        ("500_800", 500.0, 800.0, True),
        ("tren_800", 800.0, np.inf, True),
    ]
    dist = table["kc_tinh_gan_km"].to_numpy()
    y = table[label].to_numpy(dtype=int)
    rows = []
    for bin_name, lo, hi, closed_hi in bins:
        if closed_hi and np.isfinite(hi):
            mask = (dist > lo) & (dist <= hi)
        elif np.isinf(lo):
            mask = dist < hi
        elif np.isinf(hi):
            mask = dist > lo
        else:
            mask = (dist >= lo) & (dist <= hi)
        ev_mask = mask & (y == 1)
        n_rows = int(mask.sum())
        n_ev = int(ev_mask.sum())
        for name in model_names:
            p = predictions[name].to_numpy()
            caught = int((p[ev_mask] >= prob_ge).sum()) if n_ev else 0
            n_alarm = int((p[mask] >= prob_ge).sum())
            fp = int(((p[mask] >= prob_ge) & (y[mask] == 0)).sum())
            rows.append({
                "dai_khoang_cach": bin_name,
                "mo_hinh": name,
                "so_dong": n_rows,
                "su_kien": n_ev,
                "bat_duoc": caught,
                "ty_le_bat": float(caught / n_ev) if n_ev else np.nan,
                "so_canh_bao": n_alarm,
                "bao_nham": fp,
                "ty_le_canh_bao_dung": float(caught / n_alarm) if n_alarm else np.nan,
            })
    return pd.DataFrame(rows)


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


def feature_contributions(spec, cfg, table, main_folds):
    """Đóng góp trung bình tuyệt đối từng biến của mô hình LightGBM trên toàn bộ mùa học."""
    param, _ = choose_c(spec, cfg, table, main_folds)
    _, fitted = predict(spec, cfg, param, table, table.head(1))
    if spec.kind == "lgb_freq":
        x_mat = fitted[0].transform(table[spec.columns])
        booster = fitted[-1].booster_
        col_names = ["logit_tan_suat_tinh"] + list(spec.features)
    else:
        x_mat = table[spec.columns]
        booster = fitted.booster_
        col_names = list(spec.columns)
    contrib = booster.predict(x_mat, pred_contrib=True)
    return (
        pd.DataFrame({
            "mo_hinh": spec.name,
            "bien": col_names,
            "dong_gop_tb": np.abs(contrib[:, :-1]).mean(axis=0),
        })
        .sort_values("dong_gop_tb", ascending=False)
        .reset_index(drop=True)
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--thu", action="store_true", help="chạy thử trên tập con, ít lần bootstrap")
    parser.add_argument("--cho-phep-chua-commit", action="store_true",
                        help="chạy chính thức khi mã chưa commit; việc này được ghi vào sổ")
    parser.add_argument("--config", default=ROOT / "configs" / "bao.yaml")
    args = parser.parse_args()

    cfg = load_config(args.config)
    h = cfg["huan_luyen"]
    h2 = cfg["huan_luyen_huong2"]
    set_seed(cfg["seed"])
    commit, dirty = git_state()
    if dirty and not (args.thu or args.cho_phep_chua_commit):
        raise SystemExit("Mã hoặc cấu hình chưa commit (tiêu chí A3). Commit trước, hoặc dùng --thu để chạy thử.")

    table_path = ROOT / h2["bang"]
    folds_path = ROOT / h["gan_phan"]
    table = load_training(table_path, folds_path, cfg)
    if args.thu:
        table = subset_for_trial(table, cfg)
    label, main_folds = h["nhan"], h["cach_chia_chinh"]
    assignments = [c for c in pd.read_csv(folds_path, nrows=0).columns if c.startswith("phan_")]
    n_boot = h["chay_thu"]["bootstrap"] if args.thu else h["bootstrap"]
    rule_4_5 = int(h2["nhan_lgb3"]["so_cach_chia_tot_hon"])

    run_id = f"{'thu_huong2' if args.thu else 'huong2'}_{datetime.now():%Y%m%d_%H%M%S}"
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

    ledger = base / "experiments" / "so_thi_nghiem.md"
    bm = h2["ba_muc"]
    if not args.thu:  # A1: ghi mục tiêu và điều kiện nhận trước khi chạy
        log_line(ledger, f"## {run_id}\n\n"
                         f"- Mục tiêu: hướng 2 — LGB2 (kiểm khớp vòng 3), LGB3 (9 biến h2_*), "
                         f"M8 (M6 thêm 9 biến h2_*), LGB3c (đối chứng 6 biến h2c_* tại t - 12 giờ).\n"
                         f"- Điều kiện nhận LGB3: hiệu BSS (LGB3 trừ LGB2, so với {h['baseline_chinh']}) "
                         f"trung bình dương và dương ở ít nhất {rule_4_5}/5 cách gán phần.\n"
                         f"- Ba mức ở mốc {bm['moc_canh_bao']} trên {main_folds}: "
                         f"tỉnh cách tâm trên {bm['tinh_xa_km']} km bắt từ {bm['bat_tinh_xa_it_nhat']:.0%}; "
                         f"mưa 24 giờ trước dưới {bm['mua_it_mm']} mm bắt từ {bm['bat_mua_it_it_nhat']:.0%}; "
                         f"cảnh báo đúng toàn bộ không dưới {bm['canh_bao_dung_it_nhat']:.0%}.\n"
                         f"- Mã: {commit}{' (còn thay đổi chưa commit)' if dirty else ''}; "
                         f"bảng: {info['bang_sha256'][:12]}.")

    baselines, candidates = build_huong2_specs(cfg)
    specs = baselines + candidates
    reference = next(s for s in baselines if s.name == h["baseline_chinh"])
    spec_by_name = {s.name: s for s in specs}

    predictions = table[["sid", "t", "tinh", "nhom", "mua_bao", label]].copy()
    cache, runs = {}, []

    def run(spec, column):
        if (spec.name, column) not in cache:
            print(f"  {spec.name} · {column}", flush=True)
            cache[spec.name, column], r = nested_cv(spec, cfg, table, column)
            runs.extend(r)
        return cache[spec.name, column]

    for column in assignments:
        for spec in specs:
            run(spec, column)
    for spec in specs:
        predictions[spec.name] = run(spec, main_folds)
    assert len(predictions) == len(table)

    vong3_lgb2_diff = None
    vong3_m6_diff = None
    if not args.thu:
        vong3_path = ROOT / h2["vong3_du_bao"]
        vong3_lgb2_diff = verify_vong3_match(predictions, "LGB2", vong3_path)
        vong3_m6_diff = verify_vong3_match(predictions, "M6", vong3_path)
        print(f"  khớp vòng 3: LGB2 lệch tối đa {vong3_lgb2_diff:.3e}, M6 lệch {vong3_m6_diff:.3e}", flush=True)

    y = table[label].to_numpy(dtype=int)

    # So sánh theo 5 cách gán phần
    pairs = [("LGB3", "LGB2"), ("M8", "M6"), ("LGB3c", "LGB2"), ("LGB3c", "LGB3")]
    gain_rows = []
    for new_name, base_name in pairs:
        gains = [scores.skill(y, run(spec_by_name[new_name], c), run(reference, c))
                 - scores.skill(y, run(spec_by_name[base_name], c), run(reference, c)) for c in assignments]
        gain_rows.append({
            "mo_hinh": new_name,
            "so_voi": base_name,
            "hieu_bss_trung_binh": float(np.mean(gains)),
            "so_cach_chia_tot_hon": sum(g > 0 for g in gains),
            "dat_4_5": accept_4_of_5(gains, rule_4_5),
            **{f"hieu_{c}": g for c, g in zip(assignments, gains)},
        })
    pd.DataFrame(gain_rows).to_csv(out / "hieu_5_cach_chia.csv", index=False)

    lgb3_decision_row = next(r for r in gain_rows if r["mo_hinh"] == "LGB3" and r["so_voi"] == "LGB2")
    nhan_lgb3 = bool(lgb3_decision_row["dat_4_5"])
    chosen_spec = spec_by_name["LGB3"] if nhan_lgb3 else spec_by_name["LGB2"]

    # Chỉ số và khoảng tin cậy bootstrap trên các tập con
    print("  chỉ số và khoảng tin cậy", flush=True)
    land = table.kc_dat_lien_km == 0
    subsets = {
        "tat_ca": np.ones(len(table), bool),
        "tinh_gan": (table.kc_tinh_gan_km < h["tinh_gan_km"]).to_numpy(),
        "tinh_xa": (table.kc_tinh_gan_km > bm["tinh_xa_km"]).to_numpy(),
        "mua_it": (table.mua_truoc24_tb < bm["mua_it_mm"]).to_numpy(),
        "tam_tren_dat": land.to_numpy(),
        "tam_ngoai_khoi": (~land).to_numpy(),
        "co_gio_cma": (table.thieu_cma == 0).to_numpy(),
        "thieu_gio_cma": (table.thieu_cma == 1).to_numpy(),
    }
    ref_names = (reference.name, "M6", "LGB2", "LGB3")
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

    # Ba mức ở mốc 0,2 (chính trên phan_1, kèm dao động trên 5 cách chia)
    cand_names = [s.name for s in candidates]
    ba_muc_main = []
    for name in cand_names:
        alarm = predictions[name].to_numpy() >= bm["moc_canh_bao"]
        ba_muc_main.append({"mo_hinh": name, "cach_chia": main_folds,
                            **evaluate_alarm_levels(table, alarm, label, bm)})
    pd.DataFrame(ba_muc_main).to_csv(out / "ba_muc.csv", index=False)

    ba_muc_all = []
    for c in assignments:
        for name in cand_names:
            alarm = run(spec_by_name[name], c) >= bm["moc_canh_bao"]
            ba_muc_all.append({"mo_hinh": name, "cach_chia": c,
                               **evaluate_alarm_levels(table, alarm, label, bm)})
    pd.DataFrame(ba_muc_all).to_csv(out / "ba_muc_5_cach_chia.csv", index=False)

    # Phương án phụ: mốc riêng theo nhóm chọn bên trong phần học
    print("  phương án phụ: mốc riêng theo nhóm", flush=True)
    aux_rows, aux_fold_rows = [], []
    for name in ("LGB2", "LGB3"):
        sp = spec_by_name[name]
        thr, fold_df = nested_cv_group_thresholds(sp, cfg, table, main_folds)
        aux_fold_rows.append(fold_df)
        predictions[f"{name}_moc_phu"] = thr
        alarm_aux = predictions[name].to_numpy() >= thr
        aux_rows.append({"mo_hinh": name, "cach_chia": main_folds,
                         **evaluate_alarm_levels(table, alarm_aux, label, bm)})
    pd.DataFrame(aux_rows).to_csv(out / "moc_rieng_phu.csv", index=False)
    pd.concat(aux_fold_rows, ignore_index=True).to_csv(out / "moc_rieng_phu_tung_luot.csv", index=False)

    # Theo khoảng cách và theo tỉnh
    distance_bins_table(table, predictions, label, cand_names, bm["moc_canh_bao"]) \
        .to_csv(out / "theo_khoang_cach.csv", index=False)
    by_province_table(predictions, label, [s.name for s in specs]).to_csv(out / "theo_tinh.csv", index=False)

    # Dao động 5 cách chia, chia theo thời gian, cờ nghi ngờ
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

    # Đóng góp biến và lưu mô hình cuối
    pd.concat([feature_contributions(spec_by_name[n], cfg, table, main_folds) for n in ("LGB2", "LGB3")],
              ignore_index=True).to_csv(out / "dong_gop_bien.csv", index=False)

    best_param, _ = choose_c(chosen_spec, cfg, table, main_folds)
    _, final_model = predict(chosen_spec, cfg, best_param, table, table.head(1))
    model_dir = base / "models" / run_id
    model_dir.mkdir(parents=True)
    joblib.dump({
        "mo_hinh": final_model,
        "ten": chosen_spec.name,
        "bien": chosen_spec.features,
        "cot": chosen_spec.columns,
        "tham_so": best_param if isinstance(best_param, (int, float, np.number)) else best_param.to_dict(),
    }, model_dir / "mo_hinh_cuoi.joblib")

    lgb3_vs_lgb2 = next(c for c in comparisons if c["tap"] == "tat_ca"
                        and c["mo_hinh"] == "LGB3" and c["so_voi"] == "LGB2")
    lgb3_ba_muc = next(r for r in ba_muc_main if r["mo_hinh"] == "LGB3")
    chosen_ba_muc = next(r for r in ba_muc_main if r["mo_hinh"] == chosen_spec.name)
    chosen_aux = next(r for r in aux_rows if r["mo_hinh"] == chosen_spec.name)

    decision = {
        "mo_hinh_duoc_chon": chosen_spec.name,
        "nhan_lgb3": nhan_lgb3,
        "hieu_bss_lgb3_tru_lgb2_tb": lgb3_decision_row["hieu_bss_trung_binh"],
        "so_cach_chia_lgb3_tot_hon": int(lgb3_decision_row["so_cach_chia_tot_hon"]),
        "hieu_brier_lgb2_tru_lgb3": lgb3_vs_lgb2["hieu_brier"],
        "hieu_brier_thap": lgb3_vs_lgb2["hieu_brier_thap"],
        "hieu_brier_cao": lgb3_vs_lgb2["hieu_brier_cao"],
        "dat_ba_muc_chinh": bool(chosen_ba_muc["dat_ca_ba_muc"]),
        "lgb3_dat_ba_muc_chinh": bool(lgb3_ba_muc["dat_ca_ba_muc"]),
        "dat_ba_muc_phu": bool(chosen_aux["dat_ca_ba_muc"]),
        "lech_toi_da_vong3_lgb2": vong3_lgb2_diff,
        "lech_toi_da_vong3_m6": vong3_m6_diff,
    }
    (out / "quyet_dinh.json").write_text(json.dumps(decision, ensure_ascii=False, indent=2), encoding="utf-8")

    predictions.to_csv(out / "du_bao_kiem_chung.csv.gz", index=False)
    for name, data in (("chi_so", metrics), ("so_sanh", comparisons), ("cach_chia", spread),
                       ("theo_thoi_gian", timed), ("co", flags)):
        pd.DataFrame(data).to_csv(out / f"{name}.csv", index=False)
    runs_table.to_csv(out / "tung_luot.csv", index=False)

    failed = [f"{f['ma']} {f['mo_hinh']}" for f in flags if not f["dat"]]
    if not args.thu:
        main_cmp = next(c for c in comparisons if c["tap"] == "tat_ca"
                        and c["mo_hinh"] == chosen_spec.name and c["so_voi"] == reference.name)
        log_line(ledger, f"- Chọn: {chosen_spec.name} (nhận LGB3: {'có' if nhan_lgb3 else 'không'}). "
                         f"BSS so với {reference.name}: {main_cmp['bss']:.3f} "
                         f"[{main_cmp['bss_thap']:.3f}; {main_cmp['bss_cao']:.3f}].\n"
                         f"- Hiệu BSS (LGB3 − LGB2) TB: {lgb3_decision_row['hieu_bss_trung_binh']:.4f}, "
                         f"tốt hơn ở {int(lgb3_decision_row['so_cach_chia_tot_hon'])}/5 cách chia; "
                         f"hiệu Brier (LGB2 − LGB3): {lgb3_vs_lgb2['hieu_brier']:.6f} "
                         f"[{lgb3_vs_lgb2['hieu_brier_thap']:.6f}; {lgb3_vs_lgb2['hieu_brier_cao']:.6f}].\n"
                         f"- Ba mức ở mốc {bm['moc_canh_bao']} ({chosen_spec.name}): "
                         f"tỉnh xa={chosen_ba_muc['ty_le_bat_tinh_xa']:.1%}, "
                         f"mưa ít={chosen_ba_muc['ty_le_bat_mua_it']:.1%}, "
                         f"cảnh báo đúng={chosen_ba_muc['ty_le_canh_bao_dung']:.1%} "
                         f"(đạt cả ba: {chosen_ba_muc['dat_ca_ba_muc']}).\n"
                         f"- Cờ không đạt: {', '.join(failed) or 'không'}.\n- Nhận xét: (điền tay)\n")
    print(f"\nXong. Mô hình được chọn: {chosen_spec.name} (nhận LGB3: {nhan_lgb3}). Kết quả: {out}")
    print(f"Cờ không đạt: {', '.join(failed) or 'không'}")
    if args.thu:
        print("Đây là lượt chạy thử trên tập con: con số không dùng để kết luận.")


if __name__ == "__main__":
    main()
