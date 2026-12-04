"""Kiểm thử phần huấn luyện cho bài toán mưa cực đoan. Chỉ dùng dữ liệu giả."""
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from forecasting.bao import scores  # noqa: E402
from forecasting.bao.cv import Spec, nested_cv  # noqa: E402
from forecasting.bao.dataset import derive, load_training, subset_for_trial  # noqa: E402
from forecasting.bao.models import ProvinceFrequency, logistic  # noqa: E402
from forecasting.utils import load_config  # noqa: E402

CFG = load_config(ROOT / "configs" / "bao.yaml")
H = CFG["huan_luyen"]
FEATURES = sorted({c for group in H["nhom_bien"].values() for c in group})
DERIVED = {"log_kc_tinh_gan", "log_mua_truoc24_tb", "log_mua_truoc24_max", "thang_sin", "thang_cos",
           "thieu_huong", "thieu_gio_doi"}


def fake_table(groups=50, per_group=40, seed=0):
    """Bảng giả: nhãn phụ thuộc khoảng cách, có giá trị thiếu, mỗi nhóm một mùa."""
    rng = np.random.default_rng(seed)
    n = groups * per_group
    group = np.repeat(np.arange(1, groups + 1), per_group)
    raw = [c for c in FEATURES if c not in DERIVED]
    d = pd.DataFrame({c: rng.normal(size=n) for c in raw})
    d["kc_tinh_gan_km"] = rng.uniform(10, 1500, n)
    d["mua_truoc24_tb"] = rng.gamma(1, 20, n)
    d["mua_truoc24_max"] = d.mua_truoc24_tb * 2
    d["thang"] = rng.integers(1, 13, n)
    d["kc_dat_lien_km"] = np.where(rng.random(n) < 0.1, 0.0, 100.0)
    d["thieu_cma"] = (rng.random(n) < 0.2).astype(int)
    d.loc[d.thieu_cma == 1, ["cma_gio_kt", "cma_khi_ap_mb"]] = np.nan
    d.loc[rng.random(n) < 0.2, "gio_doi_6h_kt"] = np.nan
    d.loc[rng.random(n) < 0.05, ["huong_sin", "huong_cos", "tinh_so_huong_di_sin", "tinh_so_huong_di_cos"]] = np.nan
    d["nhom"], d["sid"] = group, group.astype(str)
    d["mua_bao"] = 1998 + (group - 1) * 22 // groups
    d["t"] = pd.Timestamp("2000-09-01")
    d["tinh"] = np.array(["A", "B", "C", "D"])[np.arange(n) % 4]
    d[H["nhan"]] = (rng.random(n) < 0.5 * np.exp(-d.kc_tinh_gan_km / 300)).astype(int)
    folds = pd.DataFrame({"nhom": np.arange(1, groups + 1)})
    for k in range(5):
        folds[f"phan_{k + 1}"] = (np.arange(groups) + k * (np.arange(groups) // 5)) % 5 + 1
    return d, folds


def merged():
    d, folds = fake_table()
    return derive(d).merge(folds, on="nhom")


def test_loader_refuses_test_seasons(tmp_path):
    """C5."""
    d, folds = fake_table()
    d.loc[0, "mua_bao"] = 2020
    d.to_csv(tmp_path / "b.csv", index=False)
    folds.to_csv(tmp_path / "f.csv", index=False)
    with pytest.raises(PermissionError):
        load_training(tmp_path / "b.csv", tmp_path / "f.csv", CFG)


def test_filling_learns_from_training_only():
    """C3: trung vị lấy từ phần học; cột điền 0 luôn là 0."""
    table = merged()
    columns = ["cma_gio_kt", "gio_doi_6h_kt"]
    train, test = table[table.phan_1 != 1], table[table.phan_1 == 1].copy()
    model = logistic(columns, CFG, 1.0).fit(train[columns], train[H["nhan"]])
    test.loc[:, columns] = np.nan
    filled = model[0].transform(test[columns])
    assert np.allclose(filled[:, 0], train.cma_gio_kt.median()) and np.allclose(filled[:, 1], 0)


def test_unexpected_missing_value_fails():
    table = merged()
    table.loc[0, "kc_dat_lien_km"] = np.nan
    with pytest.raises(ValueError):
        logistic(["kc_dat_lien_km"], CFG, 1.0).fit(table[["kc_dat_lien_km"]], table[H["nhan"]])


def test_province_frequency_shrinks_to_base_rate():
    X = pd.DataFrame({"tinh": ["A"] * 100 + ["B"] * 100})
    y = np.r_[np.ones(20), np.zeros(180)]
    p = ProvinceFrequency(m=100).fit(X, y).predict_proba(pd.DataFrame({"tinh": ["A", "B", "Z"]}))[:, 1]
    assert np.allclose(p, [(20 + 10) / 200, 10 / 200, 0.1])


@pytest.mark.parametrize("features", [None, ["kc_tinh_gan_km", "log_kc_tinh_gan"], FEATURES])
def test_predictions_do_not_use_scored_fold_labels(features):
    """C3, C4: đổi nhãn của phần đang chấm thì dự báo cho phần đó không đổi; chạy lại ra y hệt (D1)."""
    table = merged()
    spec = Spec("m", features, (0.01, 1.0) if features == FEATURES else (np.inf,))
    p, runs = nested_cv(spec, CFG, table, "phan_1")
    changed = table.copy()
    fold = (changed.phan_1 == 1).to_numpy()
    changed.loc[fold, H["nhan"]] = 1 - changed.loc[fold, H["nhan"]]
    q, _ = nested_cv(spec, CFG, changed, "phan_1")
    assert np.array_equal(p[fold], q[fold]) and len(runs) == 5
    assert np.array_equal(p, nested_cv(spec, CFG, table, "phan_1")[0])


def test_scores_and_group_bootstrap():
    y = np.array([1, 0, 0, 1, 0, 0])
    groups = np.array([1, 1, 2, 2, 3, 3])
    reference = np.full(6, 1 / 3)
    index, counts = scores.group_draws(groups, 200, 1)
    assert (counts.sum(axis=1) == 3).all()
    assert scores.skill(y, y, reference) == 1 and scores.skill(y, reference, reference) == 0
    same = scores.compare(y, reference, reference, index, counts)
    assert same["bss"] == same["bss_thap"] == same["bss_cao"] == 0
    expanded = np.concatenate([np.flatnonzero(groups == g) for g in (1, 2, 3) for _ in range(counts[0, g - 1])])
    assert np.isclose(scores.bootstrap_brier(y, reference, index, counts)[0],
                      scores.brier(y[expanded], reference[expanded]))
    assert scores.event_level(y, groups) == (2, 2, "chỉ mô tả")


def test_trial_subset_keeps_whole_groups():
    table = merged()
    small = subset_for_trial(table, CFG)
    assert len(small) < len(table)
    assert (small.groupby("nhom").size() == table.groupby("nhom").size()[small.nhom.unique()].sort_index()).all()


def test_whole_pipeline_on_fake_data(tmp_path):
    """D2: một lệnh đi từ bảng đến mọi tệp kết quả."""
    d, folds = fake_table()
    d.to_csv(tmp_path / "b.csv", index=False)
    folds.to_csv(tmp_path / "f.csv", index=False)
    cfg = yaml.safe_load((ROOT / "configs" / "bao.yaml").read_text(encoding="utf-8"))
    cfg["huan_luyen"].update(bang=str(tmp_path / "b.csv"), gan_phan=str(tmp_path / "f.csv"),
                             thu_muc_ra=str(tmp_path), C=[0.01, 1.0])
    (tmp_path / "c.yaml").write_text(yaml.safe_dump(cfg, allow_unicode=True), encoding="utf-8")
    subprocess.run([sys.executable, str(ROOT / "scripts" / "huan_luyen" / "train_bao.py"), "--thu",
                    "--config", str(tmp_path / "c.yaml")], check=True, capture_output=True, text=True)
    out = next((tmp_path / "experiments").glob("thu_*"))
    for name in ("chi_so", "so_sanh", "nhom_bien", "cach_chia", "theo_thoi_gian", "co", "tung_luot", "he_so"):
        assert len(pd.read_csv(out / f"{name}.csv"))
    assert not (tmp_path / "experiments" / "so_thi_nghiem.md").exists()
    assert list((tmp_path / "models").glob("thu_*/logistic.joblib"))


def test_config_features_are_not_labels_or_keys():
    """C1: không biến đầu vào nào là mưa sau t, nhãn, hay khóa dùng để chia."""
    used = set(FEATURES) | {c for f in H["baseline"].values() for c in f}
    banned = ("mua_24h", "mua_48h", "mua_72h", "log_mua_24h", "nhan", "phan_")
    assert not [c for c in used if c.startswith(banned) or c in ("sid", "ten", "mua_bao", "t", "tinh")]
