"""Kiểm thử biến hướng 2: công thức, dấu và không dùng dữ liệu sau t."""
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from forecasting.bao.atmosphere import DailyGrid  # noqa: E402
from forecasting.bao.geo import distance_km  # noqa: E402
from forecasting.bao.huong2 import (CONTROL, FEATURES, Surroundings, convergence_per_day,  # noqa: E402
                                    slope_on_grid, specific_humidity)
from forecasting.utils import load_config  # noqa: E402

CFG = load_config(ROOT / "configs" / "bao.yaml")["huong2"]
LAT = np.arange(25, 6.99, -0.5)
LON = np.arange(98, 118.01, 0.5)
BANDS = ["u_component_of_wind_10m", "v_component_of_wind_10m", "dewpoint_temperature_2m",
         "temperature_2m", "mean_sea_level_pressure"]
HOURS = [0, 6, 12, 18]


class OneProvince:
    names = ["A"]
    centroid_lat = np.array([16.0])
    centroid_lon = np.array([108.0])

    def masks(self, lat, lon):
        gx, gy = np.meshgrid(lon, lat)
        return [distance_km(16.0, 108.0, gy, gx) < 120]


def write(root, u=0.0, v=0.0, spoil_after=None, only=None):
    """Hai ngày giả. spoil_after: làm hỏng mọi giờ sau mốc này; only: làm hỏng mọi giờ ngoài các mốc này."""
    shape = (LAT.size, LON.size)
    for day in (datetime(2000, 9, 9), datetime(2000, 9, 10), datetime(2000, 9, 11)):
        data = np.zeros((4, 5, *shape), "float32")
        for k, hour in enumerate(HOURS):
            when = day.replace(hour=hour)
            data[k] = np.stack([np.full(shape, u), np.full(shape, v), np.full(shape, 297.0),
                                np.full(shape, 300.0), np.full(shape, 100000.0)])
            spoiled = (spoil_after is not None and when > spoil_after) or (only is not None and when not in only)
            if spoiled:
                data[k] = -9999.0
        path = root / str(day.year) / f"era5rong_{day:%Y%m%d}.npz"
        path.parent.mkdir(parents=True, exist_ok=True)
        np.savez(path, gia_tri=data, bien=np.array(BANDS), gio_utc=np.array(HOURS), lat=LAT, lon=LON)


def source(root, height=None):
    store = DailyGrid(root, "era5rong")
    height = np.zeros((LAT.size, LON.size)) if height is None else height
    return Surroundings(store, OneProvince(), LAT, LON, height, CFG)


def test_specific_humidity_known_value():
    assert specific_humidity(20.0, 1000.0) == pytest.approx(14.7, abs=0.1)


@pytest.mark.parametrize("hour", HOURS)
def test_reads_only_t_and_t_minus_12(tmp_path, hour):
    t = datetime(2000, 9, 10, hour)
    write(tmp_path / "sach", u=-5.0)
    write(tmp_path / "hong", u=-5.0, spoil_after=t)
    write(tmp_path / "chi", u=-5.0, only={t, t - timedelta(hours=12)})
    clean = source(tmp_path / "sach").features(t)
    for other in ("hong", "chi"):
        got = source(tmp_path / other).features(t)
        for name in FEATURES + CONTROL:
            np.testing.assert_allclose(got[name], clean[name])


def test_east_wind_flows_in_from_east_and_out_to_west(tmp_path):
    write(tmp_path, u=-5.0)
    f = source(tmp_path).features(datetime(2000, 9, 10, 12))
    assert f["h2_vao_dong"][0] > 0 > f["h2_vao_tay"][0]
    assert abs(f["h2_vao_nam"][0]) < f["h2_vao_dong"][0]
    assert f["h2_am_300_d12"][0] == pytest.approx(0.0)


def test_convergence_sign():
    gx, gy = np.meshgrid(LON, LAT)
    inward = convergence_per_day(-(gx - 108.0), -(gy - 16.0), LAT, LON)
    assert (inward > 0).all()


def test_upslope_sign(tmp_path):
    gx, _ = np.meshgrid(LON, LAT)
    rising_westward = (118.0 - gx) * 100.0
    dx, dy = slope_on_grid(rising_westward, LAT, LON)
    assert (dx < 0).all() and np.allclose(dy, 0)
    write(tmp_path, u=-5.0)
    assert source(tmp_path, rising_westward).features(datetime(2000, 9, 10, 12))["h2_leo_nui"][0] > 0


def test_blocks_test_season(tmp_path):
    write(tmp_path)
    store = DailyGrid(tmp_path, "era5rong", before=datetime(2000, 9, 10))
    with pytest.raises(PermissionError):
        store.at(datetime(2000, 9, 10, 0))
