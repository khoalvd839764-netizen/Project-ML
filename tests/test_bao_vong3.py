"""Kiểm thử vòng 3: mưa 6 giờ, M5/M6/LGB2, quy tắc 4/5, hiệu chỉnh không rò rỉ và mốc nguy cơ. Chỉ dùng dữ liệu giả."""
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts" / "xu_ly"))

from forecasting.bao.cv import LGBMParams, Spec, nested_cv  # noqa: E402
from forecasting.bao.dataset import derive  # noqa: E402
from forecasting.bao.rain import RainStore  # noqa: E402
from forecasting.bao.vong3 import (  # noqa: E402
    accept_4_of_5,
    choose_lgb2,
    find_risk_thresholds,
    nested_cv_calibrated,
)
from forecasting.utils import load_config  # noqa: E402
from them_mua_6h import compute_past_6h  # noqa: E402

CFG = load_config(ROOT / "configs" / "bao.yaml")
H = CFG["huan_luyen"]
H3 = CFG["huan_luyen_vong3"]
FEATURES = sorted({c for group in H["nhom_bien"].values() for c in group})
DERIVED = {"log_kc_tinh_gan", "log_mua_truoc24_tb", "log_mua_truoc24_max",
           "log_mua_truoc6_tb", "log_mua_truoc6_max", "thang_sin", "thang_cos",
           "thieu_huong", "thieu_gio_doi"}


def fake_table(groups=50, per_group=40, seed=0, with_upper=False):
    """Bảng giả vòng 3 có mưa 6 giờ, tùy chọn có biến trên cao."""
    rng = np.random.default_rng(seed)
    n = groups * per_group
    group = np.repeat(np.arange(1, groups + 1), per_group)
    raw = [c for c in FEATURES if c not in DERIVED]
    d = pd.DataFrame({c: rng.normal(size=n) for c in raw})
    d["kc_tinh_gan_km"] = rng.uniform(10, 1500, n)
    d["mua_truoc24_tb"] = rng.gamma(1, 20, n)
    d["mua_truoc24_max"] = d.mua_truoc24_tb * 2
    d["mua_truoc6_tb"] = d.mua_truoc24_tb * rng.uniform(0.1, 0.5, n)
    d["mua_truoc6_max"] = d.mua_truoc6_tb * 1.5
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
    # Tạo tín hiệu phụ thuộc tỉnh và mưa 6 giờ để M5, M6 có thể được nhận
    prov_eff = pd.Series(d["tinh"]).map({"A": 1.2, "B": 0.4, "C": -0.5, "D": -1.2}).to_numpy()
    logit = -1.0 - d.kc_tinh_gan_km / 400 + 0.6 * np.log1p(d.mua_truoc6_tb) + prov_eff
    if with_upper:
        for col in H3["m7"]["bien"]:
            d[col] = rng.normal(size=n)
        logit = logit + 0.4 * d["kq_am_850"]
    prob = 1.0 / (1.0 + np.exp(-logit))
    d[H["nhan"]] = (rng.random(n) < prob).astype(int)
    folds = pd.DataFrame({"nhom": np.arange(1, groups + 1)})
    for k in range(5):
        folds[f"phan_{k + 1}"] = (np.arange(groups) + k * (np.arange(groups) // 5)) % 5 + 1
    return d, folds


def merged(with_upper=False):
    d, folds = fake_table(with_upper=with_upper)
    return derive(d).merge(folds, on="nhom")


def test_rain_6h_only_uses_t_minus_6_to_t_minus_1(tmp_path):
    """Mưa 6 giờ không đổi khi đổi dữ liệu mưa từ t trở đi; đúng 6 giờ [t-6, t)."""
    class FakeProvinces:
        names = ["TinhA"]

        def stats(self, grid, q):
            return np.array([[float(grid.mean()), float(np.percentile(grid, q)), float(grid.max())]])

    def write_day(root, year, month, day, hourly_vals):
        p = root / str(year) / f"imerg_{year}{month:02d}{day:02d}.npz"
        p.parent.mkdir(parents=True, exist_ok=True)
        rain = np.zeros((24, 2, 2), dtype=np.float32)
        for h, v in enumerate(hourly_vals):
            rain[h] = v
        imgs = np.full(24, 2, dtype=np.int32)
        np.savez(p, mua_mm=rain, so_anh=imgs, lat=np.array([10.0, 10.1]), lon=np.array([105.0, 105.1]))

    r1 = tmp_path / "r1"
    r2 = tmp_path / "r2"
    # t = 2000-09-01 12:00 -> t-6..t-1 là các giờ 6..11 (giá trị 10 mm mỗi giờ -> tổng 60 mm)
    vals1 = [1.0] * 6 + [10.0] * 6 + [50.0] * 12
    vals2 = [1.0] * 6 + [10.0] * 6 + [999.0] * 12  # đổi từ t=12h trở đi
    write_day(r1, 2000, 9, 1, vals1)
    write_day(r2, 2000, 9, 1, vals2)

    t = pd.Timestamp("2000-09-01 12:00:00")
    df1 = compute_past_6h([t], FakeProvinces(), RainStore(r1), 90)
    df2 = compute_past_6h([t], FakeProvinces(), RainStore(r2), 90)
    assert np.isclose(df1["mua_truoc6_tb"].iloc[0], 60.0)
    assert np.isclose(df1["mua_truoc6_max"].iloc[0], 60.0)
    assert df1.equals(df2)


def _vong3_specs():
    m3_cols = H["nhom_bien"]["M1_bao_mua"] + H["nhom_bien"]["M2_dia_hinh"] + H["nhom_bien"]["M3_khi_quyen"]
    m6_cols = m3_cols + list(H3["m6"]["bien"])
    lgb_cols = [c for g in H3["lightgbm"]["nhom_bien"] for c in H["nhom_bien"][g]] + list(H3["m6"]["bien"])
    return [
        Spec("M5", m3_cols, (0.1, 1.0), kind="b4"),
        Spec("M6", m6_cols, (0.1, 1.0), kind="b4"),
        Spec("LGB2", lgb_cols, (LGBMParams(7, 20, 20), LGBMParams(15, 20, 30)), kind="lgb_freq"),
    ]


@pytest.mark.parametrize("spec", _vong3_specs(), ids=lambda s: s.name)
def test_vong3_no_leakage_and_deterministic(spec):
    """Đổi nhãn phần đang chấm thì dự báo M5, M6, LGB2 cho phần đó không đổi; chạy 2 lần ra y hệt."""
    table = merged()
    p, _ = nested_cv(spec, CFG, table, "phan_1")
    changed = table.copy()
    fold = (changed.phan_1 == 1).to_numpy()
    changed.loc[fold, H["nhan"]] = 1 - changed.loc[fold, H["nhan"]]
    q, _ = nested_cv(spec, CFG, changed, "phan_1")
    assert np.array_equal(p[fold], q[fold])
    assert np.array_equal(p, nested_cv(spec, CFG, table, "phan_1")[0])


def test_calibrated_no_leakage():
    """Đổi nhãn phần đang chấm thì xác suất đã hiệu chỉnh của phần đó không đổi."""
    table = merged()
    m3_cols = H["nhom_bien"]["M1_bao_mua"] + H["nhom_bien"]["M2_dia_hinh"] + H["nhom_bien"]["M3_khi_quyen"]
    spec = Spec("M5", m3_cols, (0.1, 1.0), kind="b4")
    _, cal1 = nested_cv_calibrated(spec, CFG, table, "phan_1")
    changed = table.copy()
    fold = (changed.phan_1 == 1).to_numpy()
    changed.loc[fold, H["nhan"]] = 1 - changed.loc[fold, H["nhan"]]
    _, cal2 = nested_cv_calibrated(spec, CFG, changed, "phan_1")
    assert np.array_equal(cal1[fold], cal2[fold])


def test_accept_4_of_5_and_choose_lgb2_rules():
    """Quy tắc nhận 4/5 và quy tắc chọn LGB2 đúng trên ca giả."""
    assert accept_4_of_5([0.01, 0.01, 0.01, 0.01, -0.005]) is True
    assert accept_4_of_5([0.01, 0.01, 0.01, -0.001, -0.001]) is False
    assert accept_4_of_5([0.001, 0.001, 0.001, 0.001, -0.01]) is False  # trung bình âm
    assert choose_lgb2(0.0001) is True
    assert choose_lgb2(0.0) is False
    assert choose_lgb2(-0.0001) is False


def test_risk_thresholds_rules():
    """Quy tắc chọn ba mốc đúng trên ca giả."""
    y = np.array([1] * 200 + [0] * 800)
    p = np.concatenate([
        np.linspace(0.80, 0.95, 95),
        np.linspace(0.45, 0.60, 45),
        np.linspace(0.15, 0.30, 60),
        np.linspace(0.80, 0.95, 40),
        np.linspace(0.40, 0.79, 300),
        np.linspace(0.01, 0.20, 460),
    ])
    res = find_risk_thresholds(y, p, H3["moc_nguy_co"])
    assert res["thoa_tang_dan"] is True
    assert res["trung_binh"] < res["cao"] < res["rat_cao"]
    assert res["chi_tiet"]["trung_binh"]["phan_su_kien_bat_duoc"] >= 0.70
    assert res["chi_tiet"]["cao"]["phan_su_kien_bat_duoc"] >= 0.50
    assert res["chi_tiet"]["rat_cao"]["so_dong"] >= 100
    assert res["chi_tiet"]["rat_cao"]["ty_le_su_kien_that"] >= 0.50

    # Ca không thỏa: không có mốc nào đạt >= 50% cảnh báo đúng với >= 100 dòng
    y_bad = np.array([1] * 10 + [0] * 190)
    p_bad = np.linspace(0.01, 0.40, 200)
    res_bad = find_risk_thresholds(y_bad, p_bad, H3["moc_nguy_co"])
    assert res_bad["rat_cao"] is None
    assert res_bad["thoa_tang_dan"] is False


@pytest.mark.parametrize("with_upper", [False, True], ids=["khong_tren_cao", "co_tren_cao"])
def test_whole_vong3_pipeline_on_fake_data(tmp_path, with_upper):
    """Một kiểm thử đi hết script train_vong3.py trên bảng giả, cả khi có và không có biến trên cao."""
    d, folds = fake_table(with_upper=with_upper)
    d.to_csv(tmp_path / "b.csv", index=False)
    folds.to_csv(tmp_path / "f.csv", index=False)
    cfg = yaml.safe_load((ROOT / "configs" / "bao.yaml").read_text(encoding="utf-8"))
    cfg["huan_luyen"].update(gan_phan=str(tmp_path / "f.csv"), thu_muc_ra=str(tmp_path), C=[0.01, 1.0])
    cfg["huan_luyen_vong2"]["lightgbm"]["luoi"] = {
        "num_leaves": [7], "min_child_samples": [20], "n_estimators": [20],
    }
    cfg["huan_luyen_vong3"]["bang"] = str(tmp_path / "b.csv")
    (tmp_path / "c.yaml").write_text(yaml.safe_dump(cfg, allow_unicode=True), encoding="utf-8")

    subprocess.run([sys.executable, str(ROOT / "scripts" / "huan_luyen" / "train_vong3.py"), "--thu",
                    "--config", str(tmp_path / "c.yaml")], check=True, capture_output=True, text=True)

    out = next((tmp_path / "experiments").glob("thu_vong3_*"))
    for name in ("chi_so", "so_sanh", "nhom_bien", "cach_chia", "theo_thoi_gian",
                 "co", "tung_luot", "theo_tinh", "bat_mua_it", "do_tin_cay", "moc_nguy_co"):
        assert (out / f"{name}.csv").exists()
    decision = json.loads((out / "quyet_dinh.json").read_text(encoding="utf-8"))
    if with_upper:
        assert decision["bo_qua_m7"] is None
    else:
        assert decision["bo_qua_m7"] is not None
    assert list((tmp_path / "models").glob("thu_vong3_*/mo_hinh_cuoi.joblib"))
