"""Kiểm thử huấn luyện hướng 2: danh sách biến, không rò rỉ dự báo và mốc riêng, và chạy thử toàn bộ."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts" / "huan_luyen"))

from forecasting.bao.cv import LGBMParams, Spec, nested_cv  # noqa: E402
from forecasting.bao.dataset import derive  # noqa: E402
from forecasting.bao.huong2 import CONTROL, FEATURES as H2_FEATURES  # noqa: E402
from forecasting.utils import load_config  # noqa: E402
from train_huong2 import (  # noqa: E402
    build_huong2_specs,
    evaluate_alarm_levels,
    nested_cv_group_thresholds,
)

CFG = load_config(ROOT / "configs" / "bao.yaml")
H = CFG["huan_luyen"]
H2 = CFG["huan_luyen_huong2"]
BASE_FEATURES = sorted({c for group in H["nhom_bien"].values() for c in group})
DERIVED = {"log_kc_tinh_gan", "log_mua_truoc24_tb", "log_mua_truoc24_max",
           "log_mua_truoc6_tb", "log_mua_truoc6_max", "thang_sin", "thang_cos",
           "thieu_huong", "thieu_gio_doi"}


def fake_table_v3(groups=50, per_group=40, seed=7):
    """Bảng giả hướng 2 có đủ biến v2, 9 biến h2_* và 6 biến h2c_*."""
    rng = np.random.default_rng(seed)
    n = groups * per_group
    group = np.repeat(np.arange(1, groups + 1), per_group)
    raw = [c for c in BASE_FEATURES if c not in DERIVED]
    d = pd.DataFrame({c: rng.normal(size=n) for c in raw})
    d["kc_tinh_gan_km"] = rng.uniform(10, 900, n)
    d["mua_truoc24_tb"] = rng.gamma(1, 15, n)
    d["mua_truoc24_max"] = d.mua_truoc24_tb * 2
    d["mua_truoc6_tb"] = d.mua_truoc24_tb * rng.uniform(0.1, 0.5, n)
    d["mua_truoc6_max"] = d.mua_truoc6_tb * 1.5
    d["thang"] = rng.integers(1, 13, n)
    d["kc_dat_lien_km"] = np.where(rng.random(n) < 0.1, 0.0, 100.0)
    d["thieu_cma"] = (rng.random(n) < 0.2).astype(int)
    d.loc[d.thieu_cma == 1, ["cma_gio_kt", "cma_khi_ap_mb"]] = np.nan
    d.loc[rng.random(n) < 0.2, "gio_doi_6h_kt"] = np.nan
    d.loc[rng.random(n) < 0.05, ["huong_sin", "huong_cos", "tinh_so_huong_di_sin", "tinh_so_huong_di_cos"]] = np.nan
    for col in H2["bien_h2"] + H2["bien_h2c"]:
        d[col] = rng.normal(size=n)
    d["nhom"], d["sid"] = group, group.astype(str)
    d["mua_bao"] = 1998 + (group - 1) * 22 // groups
    d["t"] = pd.Timestamp("2000-09-01")
    d["tinh"] = np.array(["A", "B", "C", "D"])[np.arange(n) % 4]
    logit = -1.0 - d.kc_tinh_gan_km / 400 + 0.5 * d["h2_am_300"] + 0.3 * np.log1p(d.mua_truoc6_tb)
    d[H["nhan"]] = (rng.random(n) < 1.0 / (1.0 + np.exp(-logit))).astype(int)
    folds = pd.DataFrame({"nhom": np.arange(1, groups + 1)})
    for k in range(5):
        folds[f"phan_{k + 1}"] = (np.arange(groups) + k * (np.arange(groups) // 5)) % 5 + 1
    return d, folds


def merged_v3():
    d, folds = fake_table_v3()
    return derive(d).merge(folds, on="nhom")


def test_feature_lists_match_config():
    """Danh sách biến của LGB2, LGB3, M8, LGB3c khớp cấu hình và huong2.py."""
    assert list(H2["bien_h2"]) == list(H2_FEATURES)
    assert list(H2["bien_h2c"]) == list(CONTROL)
    _, candidates = build_huong2_specs(CFG)
    by_name = {s.name: s for s in candidates}

    assert set(by_name) == {"M6", "M8", "LGB2", "LGB3", "LGB3c"}
    assert by_name["M8"].kind == "b4"
    assert by_name["M8"].features == by_name["M6"].features + list(H2_FEATURES)

    assert by_name["LGB2"].kind == "lgb_freq"
    assert by_name["LGB3"].kind == "lgb_freq"
    assert by_name["LGB3"].features == by_name["LGB2"].features + list(H2_FEATURES)

    assert by_name["LGB3c"].kind == "lgb_freq"
    assert by_name["LGB3c"].features == by_name["LGB2"].features + list(CONTROL)
    assert not any(c.endswith("_d12") for c in H2["bien_h2c"])


def _small_specs():
    _, candidates = build_huong2_specs(CFG)
    by_name = {s.name: s for s in candidates}
    small_lgb = (LGBMParams(7, 20, 20), LGBMParams(15, 20, 30))
    return [
        Spec("M8", by_name["M8"].features, (0.1, 1.0), kind="b4"),
        Spec("LGB3", by_name["LGB3"].features, small_lgb, kind="lgb_freq"),
        Spec("LGB3c", by_name["LGB3c"].features, small_lgb, kind="lgb_freq"),
    ]


@pytest.mark.parametrize("spec", _small_specs(), ids=lambda s: s.name)
def test_huong2_models_no_leakage_and_deterministic(spec):
    """Đổi nhãn phần đang chấm thì dự báo M8, LGB3, LGB3c cho phần đó không đổi; chạy 2 lần ra y hệt."""
    table = merged_v3()
    p, _ = nested_cv(spec, CFG, table, "phan_1")
    changed = table.copy()
    fold = (changed.phan_1 == 1).to_numpy()
    changed.loc[fold, H["nhan"]] = 1 - changed.loc[fold, H["nhan"]]
    q, _ = nested_cv(spec, CFG, changed, "phan_1")
    assert np.array_equal(p[fold], q[fold])
    assert np.array_equal(p, nested_cv(spec, CFG, table, "phan_1")[0])


def test_group_thresholds_no_leakage_and_both_groups_take_min():
    """Đổi nhãn phần đang chấm thì mốc riêng phần đó không đổi; dòng thuộc cả hai nhóm lấy mốc thấp hơn."""
    table = merged_v3()
    _, candidates = build_huong2_specs(CFG)
    lgb3 = next(s for s in candidates if s.name == "LGB3")
    small_spec = Spec("LGB3", lgb3.features, (LGBMParams(7, 20, 20),), kind="lgb_freq")

    thr1, fold_df1 = nested_cv_group_thresholds(small_spec, CFG, table, "phan_1")
    changed = table.copy()
    fold = (changed.phan_1 == 1).to_numpy()
    changed.loc[fold, H["nhan"]] = 1 - changed.loc[fold, H["nhan"]]
    thr2, fold_df2 = nested_cv_group_thresholds(small_spec, CFG, changed, "phan_1")

    assert np.array_equal(thr1[fold], thr2[fold])
    assert fold_df1.loc[fold_df1.phan == 1, ["moc_tinh_xa", "moc_mua_it"]].equals(
        fold_df2.loc[fold_df2.phan == 1, ["moc_tinh_xa", "moc_mua_it"]]
    )

    # Kiểm tra quy tắc gán mốc trên phần 1: thuộc cả hai nhóm lấy min, không thuộc nhóm nào lấy 0,2
    row_f1 = fold_df1.loc[fold_df1.phan == 1].iloc[0]
    far = (table["kc_tinh_gan_km"] > H2["ba_muc"]["tinh_xa_km"]).to_numpy()
    dry = (table["mua_truoc24_tb"] < H2["ba_muc"]["mua_it_mm"]).to_numpy()
    both = fold & far & dry
    neither = fold & ~far & ~dry
    if both.any():
        assert np.allclose(thr1[both], min(row_f1["moc_tinh_xa"], row_f1["moc_mua_it"]))
    if neither.any():
        assert np.allclose(thr1[neither], H2["ba_muc"]["moc_canh_bao"])


def test_evaluate_alarm_levels():
    """Tính đúng số bắt được, báo nhầm và cờ đạt ba mức."""
    table = pd.DataFrame({
        "kc_tinh_gan_km": [600, 600, 100, 100, 600, 100],
        "mua_truoc24_tb": [10.0, 10.0, 2.0, 2.0, 2.0, 10.0],
        "nhan_tb_24h": [1, 1, 1, 0, 0, 0],
    })
    alarm = np.array([True, False, True, False, True, False])
    res = evaluate_alarm_levels(table, alarm, "nhan_tb_24h", H2["ba_muc"])
    assert res["su_kien_tinh_xa"] == 2
    assert res["bat_tinh_xa"] == 1
    assert np.isclose(res["ty_le_bat_tinh_xa"], 0.5)
    assert res["su_kien_mua_it"] == 1
    assert res["bat_mua_it"] == 1
    assert res["so_canh_bao"] == 3
    assert res["bao_nham"] == 1
    assert np.isclose(res["ty_le_canh_bao_dung"], 2 / 3)
    assert res["dat_ca_ba_muc"] is True


def test_whole_huong2_pipeline_on_fake_data(tmp_path):
    """Chạy hết script train_huong2.py --thu trên bảng giả."""
    d, folds = fake_table_v3()
    d.to_csv(tmp_path / "b.csv", index=False)
    folds.to_csv(tmp_path / "f.csv", index=False)
    cfg = yaml.safe_load((ROOT / "configs" / "bao.yaml").read_text(encoding="utf-8"))
    cfg["huan_luyen"].update(gan_phan=str(tmp_path / "f.csv"), thu_muc_ra=str(tmp_path), C=[0.01, 1.0])
    cfg["huan_luyen_vong2"]["lightgbm"]["luoi"] = {
        "num_leaves": [7], "min_child_samples": [20], "n_estimators": [20],
    }
    cfg["huan_luyen_huong2"]["bang"] = str(tmp_path / "b.csv")
    (tmp_path / "c.yaml").write_text(yaml.safe_dump(cfg, allow_unicode=True), encoding="utf-8")

    subprocess.run([sys.executable, str(ROOT / "scripts" / "huan_luyen" / "train_huong2.py"), "--thu",
                    "--config", str(tmp_path / "c.yaml")], check=True, capture_output=True, text=True)

    out = next((tmp_path / "experiments").glob("thu_huong2_*"))
    for name in ("chi_so", "so_sanh", "hieu_5_cach_chia", "ba_muc", "ba_muc_5_cach_chia",
                 "moc_rieng_phu", "moc_rieng_phu_tung_luot", "theo_khoang_cach", "theo_tinh",
                 "co", "theo_thoi_gian", "dong_gop_bien", "cach_chia", "tung_luot"):
        assert (out / f"{name}.csv").exists()
    assert (out / "du_bao_kiem_chung.csv.gz").exists()
    decision = json.loads((out / "quyet_dinh.json").read_text(encoding="utf-8"))
    assert decision["mo_hinh_duoc_chon"] in ("LGB2", "LGB3")
    assert list((tmp_path / "models").glob("thu_huong2_*/mo_hinh_cuoi.joblib"))
