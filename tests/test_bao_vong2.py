"""Kiểm thử vòng 2 (B4 và LightGBM). Chỉ dùng dữ liệu giả."""
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from forecasting.bao.cv import LGBMParams, Spec, lgbm_grid, nested_cv  # noqa: E402
from forecasting.bao.dataset import derive  # noqa: E402
from forecasting.bao.models import lightgbm_model  # noqa: E402
from forecasting.utils import load_config  # noqa: E402

CFG = load_config(ROOT / "configs" / "bao.yaml")
H = CFG["huan_luyen"]
H2 = CFG["huan_luyen_vong2"]
FEATURES = sorted({c for group in H["nhom_bien"].values() for c in group})
DERIVED = {"log_kc_tinh_gan", "log_mua_truoc24_tb", "log_mua_truoc24_max", "thang_sin", "thang_cos",
           "thieu_huong", "thieu_gio_doi"}


def fake_table(groups=50, per_group=40, seed=0):
    """Bảng giả có giá trị thiếu để kiểm thử luồng vòng 2."""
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


def _vong2_specs():
    b4_cfg, lgb_cfg = H2["b4"], H2["lightgbm"]
    lgb_features = [c for g in lgb_cfg["nhom_bien"] for c in H["nhom_bien"][g]]
    return [
        Spec(b4_cfg["ten"], list(b4_cfg["bien"]), (float(b4_cfg["C"]),), kind="b4"),
        Spec(lgb_cfg["ten"], lgb_features, (LGBMParams(7, 20, 20), LGBMParams(15, 20, 30)), kind="lightgbm"),
    ]


@pytest.mark.parametrize("spec", _vong2_specs(), ids=lambda s: s.name)
def test_vong2_no_leakage_and_deterministic(spec):
    """C3, C4, D1: đổi nhãn phần đang chấm thì dự báo B4 và LightGBM không đổi; chạy 2 lần ra y hệt."""
    table = merged()
    p, runs = nested_cv(spec, CFG, table, "phan_1")
    changed = table.copy()
    fold = (changed.phan_1 == 1).to_numpy()
    changed.loc[fold, H["nhan"]] = 1 - changed.loc[fold, H["nhan"]]
    q, _ = nested_cv(spec, CFG, changed, "phan_1")
    assert np.array_equal(p[fold], q[fold]) and len(runs) == 5
    assert np.array_equal(p, nested_cv(spec, CFG, table, "phan_1")[0])


def test_lightgbm_accepts_nan():
    """LightGBM nhận trực tiếp giá trị NaN mà không cần điền thiếu."""
    table = merged()
    lgb_features = [c for g in H2["lightgbm"]["nhom_bien"] for c in H["nhom_bien"][g]]
    assert table[lgb_features].isna().any().any()
    model = lightgbm_model(CFG, LGBMParams(7, 20, 20))
    model.fit(table[lgb_features], table[H["nhan"]])
    probs = model.predict_proba(table[lgb_features])[:, 1]
    assert np.isfinite(probs).all() and (probs >= 0).all() and (probs <= 1).all()


def test_vong2_features_are_not_labels_or_keys():
    """C1: danh sách biến vòng 2 không chứa nhãn, mưa sau t, hay khóa."""
    lgb_features = [c for g in H2["lightgbm"]["nhom_bien"] for c in H["nhom_bien"][g]]
    b4_features = list(H2["b4"]["bien"])
    banned_prefixes = ("mua_24h", "mua_48h", "mua_72h", "nhan", "phan_")
    banned_exact = {"sid", "t", "mua_bao"}
    for name, cols in (("lightgbm", lgb_features), ("b4", b4_features)):
        bad = [c for c in cols if c.startswith(banned_prefixes) or c in banned_exact or c == "tinh"]
        assert not bad, f"{name} chứa biến cấm: {bad}"
    assert "tinh" not in lgb_features


def test_lgbm_grid_ordered_by_simplicity():
    grid = lgbm_grid(CFG)
    assert grid[0] == LGBMParams(7, 1000, 100)
    assert grid[-1] == LGBMParams(15, 200, 300)


def test_whole_vong2_pipeline_on_fake_data(tmp_path):
    """D2: một lệnh đi hết script train_vong2.py trên bảng giả."""
    d, folds = fake_table()
    d.to_csv(tmp_path / "b.csv", index=False)
    folds.to_csv(tmp_path / "f.csv", index=False)
    cfg = yaml.safe_load((ROOT / "configs" / "bao.yaml").read_text(encoding="utf-8"))
    cfg["huan_luyen"].update(bang=str(tmp_path / "b.csv"), gan_phan=str(tmp_path / "f.csv"),
                             thu_muc_ra=str(tmp_path), C=[0.01, 1.0])
    cfg["huan_luyen_vong2"]["lightgbm"]["luoi"] = {
        "num_leaves": [7], "min_child_samples": [20], "n_estimators": [20, 40],
    }
    (tmp_path / "c.yaml").write_text(yaml.safe_dump(cfg, allow_unicode=True), encoding="utf-8")
    subprocess.run([sys.executable, str(ROOT / "scripts" / "huan_luyen" / "train_vong2.py"), "--thu",
                    "--config", str(tmp_path / "c.yaml")], check=True, capture_output=True, text=True)
    out = next((tmp_path / "experiments").glob("thu_vong2_*"))
    for name in ("chi_so", "so_sanh", "cach_chia", "theo_thoi_gian", "co", "tung_luot", "dong_gop_bien"):
        assert len(pd.read_csv(out / f"{name}.csv"))
    assert (out / "quyet_dinh.json").exists()
    assert not (tmp_path / "experiments" / "so_thi_nghiem.md").exists()
    assert list((tmp_path / "models").glob("thu_vong2_*/lightgbm.joblib"))
