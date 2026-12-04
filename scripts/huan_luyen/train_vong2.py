"""Vòng huấn luyện 2: baseline phụ B4 và LightGBM, so với M3_khi_quyen của vòng 1.

Chạy từ thư mục gốc:
    .venv/bin/python scripts/huan_luyen/train_vong2.py --thu     # chạy thử trên tập con, chỉ để bắt lỗi
    .venv/bin/python scripts/huan_luyen/train_vong2.py           # chạy chính thức (mã phải đã commit)

Kết quả ghi vào experiments/<mã lượt chạy>/; lượt chính thức ghi thêm vào experiments/so_thi_nghiem.md.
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
    """Gộp biến từ các nhóm đầu đến nhóm stop_group."""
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
    merged = cur.merge(v1, on=["sid", "t", "tinh"], how="inner", validate="one_to_one", suffixes=("_v2", "_v1"))
    if len(merged) != len(cur) or len(merged) != len(v1):
        raise ValueError(f"Số dòng ghép với vòng 1 không khớp: v2={len(cur)}, v1={len(v1)}, ghep={len(merged)}")
    max_diff = float(np.max(np.abs(merged[f"{moc_chinh}_v2"] - merged[f"{moc_chinh}_v1"])))
    if max_diff > tol:
        raise ValueError(f"Dự báo {moc_chinh} lệch vòng 1 tới {max_diff:.3e} (> {tol:.0e})")
    return max_diff


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--thu", action="store_true", help="chạy thử trên tập con, ít lần bootstrap")
    parser.add_argument("--cho-phep-chua-commit", action="store_true",
                        help="chạy chính thức khi mã chưa commit; việc này được ghi vào sổ")
    parser.add_argument("--config", default=ROOT / "configs" / "bao.yaml")
    args = parser.parse_args()

    cfg = load_config(args.config)
    h = cfg["huan_luyen"]
    h2 = cfg["huan_luyen_vong2"]
    set_seed(cfg["seed"])
    commit, dirty = git_state()
    if dirty and not (args.thu or args.cho_phep_chua_commit):
        raise SystemExit("Mã hoặc cấu hình chưa commit (tiêu chí A3). Commit trước, hoặc dùng --thu để chạy thử.")

    table_path, folds_path = ROOT / h["bang"], ROOT / h["gan_phan"]
    table = load_training(table_path, folds_path, cfg)
    if args.thu:
        table = subset_for_trial(table, cfg)
    label, main_folds = h["nhan"], h["cach_chia_chinh"]
    assignments = [c for c in pd.read_csv(folds_path, nrows=0).columns if c.startswith("phan_")]
    n_boot = h["chay_thu"]["bootstrap"] if args.thu else h["bootstrap"]

    run_id = f"{'thu_vong2' if args.thu else 'vong2'}_{datetime.now():%Y%m%d_%H%M%S}"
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

    moc_chinh = h2["moc_chinh"]
    b4_cfg, lgb_cfg = h2["b4"], h2["lightgbm"]
    ledger = base / "experiments" / "so_thi_nghiem.md"
    if not args.thu:  # A1: mục tiêu và điều kiện nhận ghi trước khi chạy
        log_line(ledger, f"## {run_id}\n\n"
                         f"- Mục tiêu: vòng 2 — baseline phụ {b4_cfg['ten']} và {lgb_cfg['ten']}, so với {moc_chinh}.\n"
                         f"- Điều kiện nhận {lgb_cfg['ten']}: khoảng tin cậy 95% của hiệu Brier "
                         f"({moc_chinh} trừ {lgb_cfg['ten']}), bootstrap cặp theo nhóm bão, nằm hoàn toàn trên 0.\n"
                         f"- Mã: {commit}{' (còn thay đổi chưa commit)' if dirty else ''}; "
                         f"bảng: {info['bang_sha256'][:12]}.")

    baselines = [Spec(name, None if name == "tan_suat_tinh" else features)
                 for name, features in h["baseline"].items()]
    reference = next(s for s in baselines if s.name == h["baseline_chinh"])
    b4_spec = Spec(b4_cfg["ten"], list(b4_cfg["bien"]), (float(b4_cfg["C"]),), kind="b4")
    m3_spec = Spec(moc_chinh, features_through(h["nhom_bien"], moc_chinh), tuple(h["C"]))
    lgb_features = [c for g in lgb_cfg["nhom_bien"] for c in h["nhom_bien"][g]]
    lgb_spec = Spec(lgb_cfg["ten"], lgb_features, lgbm_grid(cfg), kind="lightgbm")

    specs = baselines + [b4_spec, m3_spec, lgb_spec]
    candidates = [b4_spec, m3_spec, lgb_spec]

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
    assert len(predictions) == len(table)  # D3

    vong1_diff = None
    if not args.thu:
        vong1_diff = verify_vong1_match(predictions, moc_chinh, ROOT / h2["vong1_du_bao"])
        print(f"  khớp vòng 1 ({moc_chinh}): lệch tối đa {vong1_diff:.3e}", flush=True)

    print("  chỉ số và khoảng tin cậy", flush=True)
    y = table[label].to_numpy(dtype=int)
    land = table.kc_dat_lien_km == 0
    subsets = {"tat_ca": np.ones(len(table), bool),
               "tinh_gan": (table.kc_tinh_gan_km < h["tinh_gan_km"]).to_numpy(),
               "tam_tren_dat": land.to_numpy(), "tam_ngoai_khoi": (~land).to_numpy(),
               "co_gio_cma": (table.thieu_cma == 0).to_numpy(), "thieu_gio_cma": (table.thieu_cma == 1).to_numpy()}
    ref_names = ("tan_suat_tinh", reference.name, "mua_truoc", b4_spec.name, moc_chinh)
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

    # Quy tắc chọn (đã chốt): hiệu Brier (M3 - LightGBM) > 0 toàn bộ khoảng tin cậy 95%
    lgb_vs_m3 = next(c for c in comparisons if c["tap"] == "tat_ca"
                     and c["mo_hinh"] == lgb_spec.name and c["so_voi"] == moc_chinh)
    chon_lgb = bool(lgb_vs_m3["hieu_brier_thap"] > 0)
    chosen_name = lgb_spec.name if chon_lgb else moc_chinh
    decision = {
        "mo_hinh_duoc_chon": chosen_name,
        "chon_lightgbm": chon_lgb,
        "moc_so_sanh": moc_chinh,
        "hieu_brier_m3_tru_lgb": lgb_vs_m3["hieu_brier"],
        "hieu_brier_thap": lgb_vs_m3["hieu_brier_thap"],
        "hieu_brier_cao": lgb_vs_m3["hieu_brier_cao"],
        "lech_toi_da_vong1": vong1_diff,
    }
    (out / "quyet_dinh.json").write_text(json.dumps(decision, ensure_ascii=False, indent=2), encoding="utf-8")

    # D8: dao động giữa các cách gán phần
    spread = [{"cach_chia": c, "mo_hinh": s.name, "brier": scores.brier(y, run(s, c)),
               "bss_khoang_cach": scores.skill(y, run(s, c), run(reference, c))}
              for c in assignments for s in specs]

    # S5: học mùa trước, chấm mùa sau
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

    # Cờ D5, D6, D7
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

    # Mô hình LightGBM cuối: dò lại trên toàn bộ 1998–2019, lưu và tính độ đóng góp biến
    best_lgb_param, _ = choose_c(lgb_spec, cfg, table, main_folds)
    _, final_lgb = predict(lgb_spec, cfg, best_lgb_param, table, table.head(1))
    model_dir = base / "models" / run_id
    model_dir.mkdir(parents=True)
    joblib.dump({"mo_hinh": final_lgb, "bien": lgb_spec.features, "ten": lgb_spec.name,
                 "tham_so": best_lgb_param.to_dict()}, model_dir / "lightgbm.joblib")

    contrib = final_lgb.booster_.predict(table[lgb_spec.columns], pred_contrib=True)
    mean_abs_contrib = np.abs(contrib[:, :-1]).mean(axis=0)
    pd.DataFrame({"bien": lgb_spec.columns, "dong_gop_tb": mean_abs_contrib}) \
        .sort_values("dong_gop_tb", ascending=False) \
        .to_csv(out / "dong_gop_bien.csv", index=False)

    predictions.to_csv(out / "du_bao_kiem_chung.csv.gz", index=False)
    for name, data in (("chi_so", metrics), ("so_sanh", comparisons),
                       ("cach_chia", spread), ("theo_thoi_gian", timed), ("co", flags)):
        pd.DataFrame(data).to_csv(out / f"{name}.csv", index=False)
    runs_table.to_csv(out / "tung_luot.csv", index=False)

    failed = [f"{f['ma']} {f['mo_hinh']}" for f in flags if not f["dat"]]
    if not args.thu:
        lgb_vs_b2 = next(c for c in comparisons if c["tap"] == "tat_ca"
                         and c["mo_hinh"] == lgb_spec.name and c["so_voi"] == reference.name)
        log_line(ledger, f"- Chọn: {chosen_name}. Hiệu Brier ({moc_chinh} − {lgb_spec.name}): "
                         f"{lgb_vs_m3['hieu_brier']:.6f} [{lgb_vs_m3['hieu_brier_thap']:.6f}; "
                         f"{lgb_vs_m3['hieu_brier_cao']:.6f}].\n"
                         f"- BSS {lgb_spec.name} so với {reference.name}: {lgb_vs_b2['bss']:.3f} "
                         f"[{lgb_vs_b2['bss_thap']:.3f}; {lgb_vs_b2['bss_cao']:.3f}].\n"
                         f"- Tham số cuối {lgb_spec.name}: {best_lgb_param.to_dict()}.\n"
                         f"- Cờ không đạt: {', '.join(failed) or 'không'}.\n- Nhận xét: (điền tay)\n")
    print(f"\nXong. Mô hình được chọn: {chosen_name}. Kết quả: {out}")
    print(f"Cờ không đạt: {', '.join(failed) or 'không'}")
    if args.thu:
        print("Đây là lượt chạy thử trên tập con: con số không dùng để kết luận.")


if __name__ == "__main__":
    main()
