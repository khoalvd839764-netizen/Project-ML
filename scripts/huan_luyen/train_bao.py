"""Vòng huấn luyện 1: ba baseline và logistic regression thêm dần nhóm biến, chỉ trên mùa học.

Chạy từ thư mục gốc:
    .venv/bin/python scripts/huan_luyen/train_bao.py --thu     # chạy thử trên tập con, chỉ để bắt lỗi
    .venv/bin/python scripts/huan_luyen/train_bao.py           # chạy chính thức (mã phải đã commit)

Kết quả ghi vào experiments/<mã lượt chạy>/; lượt chính thức ghi thêm một dòng vào experiments/so_thi_nghiem.md.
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
import numpy as np
import pandas as pd
import sklearn

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from forecasting.bao import scores  # noqa: E402
from forecasting.bao.cv import Spec, choose_c, nested_cv, predict, time_split  # noqa: E402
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


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--thu", action="store_true", help="chạy thử trên tập con, ít lần bootstrap")
    parser.add_argument("--cho-phep-chua-commit", action="store_true",
                        help="chạy chính thức khi mã chưa commit; việc này được ghi vào sổ")
    parser.add_argument("--config", default=ROOT / "configs" / "bao.yaml")
    args = parser.parse_args()

    cfg = load_config(args.config)
    h = cfg["huan_luyen"]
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

    run_id = f"{'thu' if args.thu else 'vong1'}_{datetime.now():%Y%m%d_%H%M%S}"
    base = ROOT / h["thu_muc_ra"]
    out = base / "experiments" / run_id
    out.mkdir(parents=True)
    shutil.copy(args.config, out / "cau_hinh.yaml")
    shutil.copy(folds_path, out / "gan_phan.csv")
    info = {"ma_luot": run_id, "chay_thu": args.thu, "commit": commit, "chua_commit": dirty,
            "bang_sha256": sha256(table_path), "gan_phan_sha256": sha256(folds_path), "seed": cfg["seed"],
            "python": platform.python_version(), "sklearn": sklearn.__version__,
            "numpy": np.__version__, "pandas": pd.__version__,
            "dong": len(table), "nhom": int(table.nhom.nunique()), "su_kien": int(table[label].sum())}
    (out / "thong_tin.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")

    ledger = base / "experiments" / "so_thi_nghiem.md"
    rule = h["nhan_nhom_bien"]["so_cach_chia_tot_hon"]
    if not args.thu:  # A1: mục tiêu và điều kiện nhận ghi trước khi chạy
        log_line(ledger, f"## {run_id}\n\n- Mục tiêu: ba baseline và logistic; nhóm biến nào có ích.\n"
                         f"- Điều kiện nhận nhóm biến: hiệu BSS trung bình dương và dương ở ít nhất "
                         f"{rule}/{len(assignments)} cách gán phần.\n"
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
    baselines = [Spec(name, None if name == "tan_suat_tinh" else features)
                 for name, features in h["baseline"].items()]
    reference = next(s for s in baselines if s.name == h["baseline_chinh"])
    for column in assignments:
        for spec in baselines:
            run(spec, column)

    # Thêm dần nhóm biến: nhóm chỉ được giữ khi đạt điều kiện nhận
    grid = tuple(h["C"])
    names = list(h["nhom_bien"])
    best = Spec(names[0], list(h["nhom_bien"][names[0]]), grid)
    candidates, decisions = [best], []
    for column in assignments:
        run(best, column)
    for name in names[1:]:
        new = Spec(name, best.features + h["nhom_bien"][name], grid)
        candidates.append(new)
        gains = [scores.skill(y, run(new, c), run(reference, c)) - scores.skill(y, run(best, c), run(reference, c))
                 for c in assignments]
        accepted = bool(np.mean(gains) > 0 and sum(g > 0 for g in gains) >= rule)
        decisions.append({"nhom_bien": name, "so_voi": best.name, "hieu_bss_trung_binh": float(np.mean(gains)),
                          "so_cach_chia_tot_hon": sum(g > 0 for g in gains), "nhan": accepted,
                          **{f"hieu_{c}": g for c, g in zip(assignments, gains)}})
        if accepted:
            best = new

    specs = baselines + candidates
    for spec in specs:
        predictions[spec.name] = run(spec, main_folds)
    assert len(predictions) == len(table)  # D3

    print("  chỉ số và khoảng tin cậy", flush=True)
    land = table.kc_dat_lien_km == 0
    subsets = {"tat_ca": np.ones(len(table), bool),
               "tinh_gan": (table.kc_tinh_gan_km < h["tinh_gan_km"]).to_numpy(),
               "tam_tren_dat": land.to_numpy(), "tam_ngoai_khoi": (~land).to_numpy(),
               "co_gio_cma": (table.thieu_cma == 0).to_numpy(), "thieu_gio_cma": (table.thieu_cma == 1).to_numpy()}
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
            for ref in ("tan_suat_tinh", reference.name, "mua_truoc", best.name):
                if ref != spec.name:
                    comparisons.append({"tap": subset, "mo_hinh": spec.name, "so_voi": ref,
                                        **scores.compare(yy, p, part[ref].to_numpy(), index, counts)})

    # D8: dao động giữa các cách gán phần
    spread = [{"cach_chia": c, "mo_hinh": s.name, "brier": scores.brier(y, run(s, c)),
               "bss_khoang_cach": scores.skill(y, run(s, c), run(reference, c))}
              for c in assignments for s in specs]

    # S5: học mùa trước, chấm mùa sau
    timed = []
    last = h["chia_thoi_gian"]["hoc_den_mua"]
    season = table.groupby("nhom").mua_bao.transform("min")
    if table[season <= last][label].sum() and table[season > last][label].sum():
        results = {s.name: time_split(s, cfg, table, main_folds, last) for s in baselines + [best]}
        rows = results[reference.name][0]
        yy, groups = table.loc[rows, label].to_numpy(dtype=int), table.loc[rows, "nhom"].to_numpy()
        index, counts = scores.group_draws(groups, n_boot, cfg["seed"])
        for name, (_, p, C) in results.items():
            timed.append({"mo_hinh": name, "C": C, **scores.describe(yy, p, groups, index, counts),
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

    # Mô hình được giữ: dò C trên toàn bộ tập, học lại, lưu cùng hệ số
    C, _ = choose_c(best, cfg, table, main_folds)
    _, final = predict(best, cfg, C, table, table.head(1))
    model_dir = base / "models" / run_id
    model_dir.mkdir(parents=True)
    joblib.dump({"mo_hinh": final, "bien": best.features, "ten": best.name, "C": C}, model_dir / "logistic.joblib")
    columns = [n.split("__", 1)[1] for n in final[0].get_feature_names_out()]
    pd.DataFrame({"bien": columns, "he_so_chuan_hoa": final[-1].coef_[0]}).to_csv(out / "he_so.csv", index=False)

    predictions.to_csv(out / "du_bao_kiem_chung.csv.gz", index=False)
    for name, data in (("chi_so", metrics), ("so_sanh", comparisons), ("nhom_bien", decisions),
                       ("cach_chia", spread), ("theo_thoi_gian", timed), ("co", flags)):
        pd.DataFrame(data).to_csv(out / f"{name}.csv", index=False)
    runs_table.to_csv(out / "tung_luot.csv", index=False)

    failed = [f"{f['ma']} {f['mo_hinh']}" for f in flags if not f["dat"]]
    if not args.thu:
        main_row = next(c for c in comparisons if c["tap"] == "tat_ca" and c["mo_hinh"] == best.name
                        and c["so_voi"] == reference.name)
        log_line(ledger, f"- Giữ: {best.name} (C = {C}). BSS so với {reference.name}: {main_row['bss']:.3f} "
                         f"[{main_row['bss_thap']:.3f}; {main_row['bss_cao']:.3f}].\n"
                         f"- Cờ không đạt: {', '.join(failed) or 'không'}.\n- Nhận xét: (điền tay)\n")
    print(f"\nXong. Kết quả: {out}")
    print(f"Cờ không đạt: {', '.join(failed) or 'không'}")
    if args.thu:
        print("Đây là lượt chạy thử trên tập con: con số không dùng để kết luận.")


if __name__ == "__main__":
    main()
