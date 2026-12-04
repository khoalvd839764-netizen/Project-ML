"""Kiểm thử cho phần xử lý dữ liệu bão. Phần dùng dữ liệu thật tự bỏ qua nếu chưa có bảng."""
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from forecasting.bao.atmosphere import DailyGrid, SoilMoisture  # noqa: E402
from forecasting.bao.geo import distance_km, inside  # noqa: E402
from forecasting.bao.rain import RainStore  # noqa: E402
from forecasting.bao.split import fold_table  # noqa: E402
from forecasting.bao.storms import assign_groups, storm_features  # noqa: E402
from forecasting.bao.table import KEYS, build_rows, label_columns, past_columns  # noqa: E402
from forecasting.utils import load_config  # noqa: E402

CFG = load_config(ROOT / "configs" / "bao.yaml")
T = datetime(2000, 9, 10, 6)


class FakeProvinces:
    names = ["A", "B"]
    centroid_lat = np.array([16.0, 21.0])
    centroid_lon = np.array([108.0, 105.0])

    def contains_point(self, lat, lon):
        return False

    def distance_to_cells(self, lat, lon):
        return distance_km(lat, lon, self.centroid_lat, self.centroid_lon)

    def stats(self, grid, percentile):
        return np.array([[grid[0, 0]] * 3, [grid[0, 1]] * 3])


def write_rain(root, after=1.0, before=1.0, split=T):
    """Mưa giả: mỗi giờ `before` mm trước split và `after` mm từ split trở đi."""
    for k in range(-2, 5):
        d = split.date() + timedelta(days=k)
        value = np.array([before if datetime(d.year, d.month, d.day, h) < split else after for h in range(24)])
        path = root / str(d.year) / f"imerg_{d:%Y%m%d}.npz"
        path.parent.mkdir(parents=True, exist_ok=True)
        np.savez(path, mua_mm=value[:, None, None] * np.ones((24, 1, 2)), so_anh=np.full(24, 2))


def track(extra_future=False):
    times = [T - timedelta(hours=6), T] + ([T + timedelta(hours=6)] if extra_future else [])
    return pd.DataFrame({"SID": "X", "SEASON": 2000, "NAME": "X", "t": times,
                         "LAT": [15.0, 15.5, 30.0][:len(times)], "LON": [112.0, 111.0, 90.0][:len(times)],
                         "CMA_WIND": [40.0, 50.0, 200.0][:len(times)], "CMA_PRES": [990.0, 980.0, 800.0][:len(times)]})


def rows(tmp_path, tr, **rain):
    write_rain(tmp_path, **rain)
    t = track()
    row = next(t[t.t == T].assign(km_ranh_gioi=300.0, nhom=1).itertuples())
    return build_rows(row, {"X": tr}, pd.Timestamp(T), FakeProvinces(), RainStore(tmp_path), CFG)


def test_window_covers_exact_hours(tmp_path):
    write_rain(tmp_path, before=0.0, after=1.0)
    store = RainStore(tmp_path)
    assert store.window(T - timedelta(hours=24), 24)[0, 0] == 0
    assert store.window(T, 24)[0, 0] == 24
    assert store.window(T - timedelta(hours=1), 2)[0, 0] == 1


def test_features_ignore_future(tmp_path):
    """C1: đổi mưa và quỹ đạo sau t thì đặc trưng không đổi, nhãn thì đổi."""
    a = rows(tmp_path / "a", track(), before=2.0, after=1.0)
    b = rows(tmp_path / "b", track(extra_future=True), before=2.0, after=9.0)
    labels = [c for w in CFG["nhan"]["cua_so_gio"] for c in label_columns(w, 90)]
    features = [c for c in a.columns if c not in labels and not c.startswith("nhan_")]
    pd.testing.assert_frame_equal(a[features], b[features])
    assert a[past_columns(90)[0]].iloc[0] == 48
    assert a["mua_24h_tb"].iloc[0] == 24 and b["mua_24h_tb"].iloc[0] == 216
    assert list(a.nhan_tb_24h) == [0, 0] and list(b.nhan_tb_24h) == [1, 1]


def test_storm_motion():
    row = next(track()[lambda d: d.t == T].assign(km_ranh_gioi=300.0).itertuples())
    f = storm_features({"X": track()}, row, pd.Timestamp(T), FakeProvinces())
    assert f["gio_doi_6h_kt"] == 10 and 270 < f["huong_do"] < 360 and f["gio_trong_vung"] == 0


def test_groups():
    times = pd.DataFrame({"SID": ["a", "b", "c"],
                          "t": [T, T + timedelta(hours=96), T + timedelta(hours=96 + 97)]})
    assert assign_groups(times, 96) == {"a": 1, "b": 1, "c": 2}


def test_test_period_is_blocked(tmp_path):
    with pytest.raises(PermissionError):
        RainStore(tmp_path, before=datetime(2020, 1, 1)).day(date(2020, 1, 1))


def test_point_in_polygon():
    square = [[[0, 0], [2, 0], [2, 2], [0, 2], [0, 0]]]
    assert list(inside(square, np.array([1.0, 3.0]), np.array([1.0, 1.0]))) == [True, False]


def test_read_limit_allows_label_spillover_only():
    sys.path.insert(0, str(ROOT / "scripts" / "xu_ly"))
    from process_data import read_limit
    assert read_limit(CFG) == datetime(2020, 1, 4)


def test_soil_uses_time_strictly_before_t():
    assert SoilMoisture.time_before(datetime(2000, 9, 10, 6)) == datetime(2000, 9, 10, 0)
    assert SoilMoisture.time_before(datetime(2000, 9, 10, 0)) == datetime(2000, 9, 9, 18)


def test_daily_grid_blocks_test_period(tmp_path):
    with pytest.raises(PermissionError):
        DailyGrid(tmp_path, "era5", before=datetime(2020, 1, 4)).day(date(2020, 1, 4))


def test_folds_keep_groups_together_and_balanced():
    """C2: mỗi nhóm đúng một phần; nhóm có sự kiện chia đều."""
    table = pd.DataFrame({"nhom": np.repeat(np.arange(1, 41), 3), "y": 0})
    table.loc[table.nhom <= 20, "y"] = 1
    folds = fold_table(table, "y", 5, 2, 42)
    assert list(folds.nhom) == list(range(1, 41)) and set(folds.phan_1) == {1, 2, 3, 4, 5}
    assert (folds[folds.nhom <= 20].phan_1.value_counts() == 4).all()
    assert (folds.phan_1.value_counts() == 8).all()
    pd.testing.assert_frame_equal(folds, fold_table(table, "y", 5, 2, 42))


TABLE = ROOT / "data" / "processed" / "bang_mau_1998_2019.csv.gz"
TIMES = ROOT / "data" / "interim" / "moc_du_bao.csv"


@pytest.mark.skipif(not TIMES.exists(), reason="chưa chạy xử lý dữ liệu")
def test_counts_match_documents():
    """B8: số cơn, mốc, nhóm khớp docs/02_du_lieu/chia_tap.md."""
    t = pd.read_csv(TIMES)
    assert (t.SID.nunique(), len(t), t.nhom.nunique()) == (265, 2723, 213)
    train = t[t.SEASON <= 2019]
    assert (train.SID.nunique(), len(train), train.nhom.nunique()) == (203, 2081, 165)
    assert not set(train.nhom) & set(t[t.SEASON >= 2020].nhom)


@pytest.mark.skipif(not TABLE.exists(), reason="chưa chạy xử lý dữ liệu toàn bộ")
def test_real_table():
    d = pd.read_csv(TABLE)
    assert len(d) == 2081 * 34 and not d.duplicated(KEYS).any()
    added = [c for c in d.columns if c.startswith(("kq_", "dat_am_", "dh_", "kc_bo_"))]
    assert len(added) == 15 and not d[added].isna().any().any()
    assert (d.groupby("tinh")[[c for c in added if c.startswith(("dh_", "kc_bo_"))]].nunique() == 1).all().all()
    folds = pd.read_csv(ROOT / "configs" / "gan_phan.csv")
    assert set(folds.nhom) == set(d.nhom) and not folds.nhom.duplicated().any()
    assert d.mua_bao.max() <= 2019
    assert (d.mua_24h_tb <= d.mua_48h_tb + 1e-3).all() and (d.mua_48h_tb <= d.mua_72h_tb + 1e-3).all()
