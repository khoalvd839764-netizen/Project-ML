"""Khí quyển (ERA5) tại t và độ ẩm đất (ERA5-Land) ở mốc trước t, gộp theo tỉnh.

ERA5 là số liệu tái phân tích: giá trị tại t được dựng lại sau, có dùng quan trắc quanh t.
Đây là giới hạn của nghiên cứu hồi cứu, cần nêu khi báo cáo.
"""
from collections import OrderedDict
from datetime import datetime, timedelta

import numpy as np

FILL = -9999.0
SOIL_HOURS = 6


class DailyGrid:
    """Đọc tệp ngày dạng <root>/<năm>/<prefix>_YYYYMMDD.npz, có chặn đọc giai đoạn test."""

    def __init__(self, root, prefix, before=None, cache_days=20):
        self.root, self.prefix, self.before = root, prefix, before
        self.cache, self.cache_days = OrderedDict(), cache_days

    def day(self, day):
        if self.before is not None and datetime(day.year, day.month, day.day) >= self.before:
            raise PermissionError(f"Không được đọc {self.prefix} ngày {day} (thuộc giai đoạn test)")
        if day not in self.cache:
            with np.load(self.root / str(day.year) / f"{self.prefix}_{day:%Y%m%d}.npz") as z:
                self.cache[day] = {k: z[k] for k in z.files}
            if len(self.cache) > self.cache_days:
                self.cache.popitem(last=False)
        self.cache.move_to_end(day)
        return self.cache[day]

    def grid(self):
        with np.load(next(iter(sorted(self.root.glob("*/*.npz"))))) as z:
            return z["lat"], z["lon"]

    def at(self, t):
        """Các biến tại đúng giờ t: mảng (biến, lat, lon) và tên biến."""
        z = self.day(t.date())
        k = list(z["gio_utc"]).index(t.hour)
        return z["gia_tri"][k], [str(b) for b in z["bien"]]


def _province_mean(layer, masks):
    out = np.full(len(masks), np.nan)
    for i, mask in enumerate(masks):
        v = layer[mask]
        v = v[v != FILL]
        if v.size:
            out[i] = v.mean()
    return out


class Atmosphere:
    """Đặc trưng khí quyển tại t."""

    def __init__(self, store, provinces):
        self.store = store
        self.masks = provinces.masks(*store.grid())
        empty = [n for n, m in zip(provinces.names, self.masks) if not m.any()]
        if empty:
            raise ValueError(f"Tỉnh không có ô ERA5: {empty}")

    def features(self, t):
        values, names = self.store.at(t)
        band = lambda name: np.where(values[names.index(name)] == FILL, np.nan, values[names.index(name)])
        u, v = band("u_component_of_wind_10m"), band("v_component_of_wind_10m")
        mean = lambda grid: _province_mean(np.nan_to_num(grid, nan=FILL), self.masks)
        return {
            "kq_diem_suong_c": mean(band("dewpoint_temperature_2m") - 273.15),
            "kq_khi_ap_hpa": mean(band("mean_sea_level_pressure") / 100),
            "kq_gio_u_ms": mean(u),
            "kq_gio_v_ms": mean(v),
            "kq_gio_tb_kmh": mean(np.hypot(u, v) * 3.6),
        }


class UpperAtmosphere:
    """Đặc trưng khí quyển trên cao (850 và 700 hPa) tại t."""

    def __init__(self, store, provinces):
        self.store = store
        self.masks = provinces.masks(*store.grid())
        empty = [n for n, m in zip(provinces.names, self.masks) if not m.any()]
        if empty:
            raise ValueError(f"Tỉnh không có ô ERA5 trên cao: {empty}")

    def features(self, t):
        values, names = self.store.at(t)
        band = lambda name: np.where(values[names.index(name)] == FILL, np.nan, values[names.index(name)])
        mean = lambda grid: _province_mean(np.nan_to_num(grid, nan=FILL), self.masks)
        return {
            "kq_am_850": mean(band("relative_humidity_850hPa")),
            "kq_gio_u_850": mean(band("u_component_of_wind_850hPa")),
            "kq_gio_v_850": mean(band("v_component_of_wind_850hPa")),
            "kq_am_700": mean(band("relative_humidity_700hPa")),
            "kq_gio_u_700": mean(band("u_component_of_wind_700hPa")),
            "kq_gio_v_700": mean(band("v_component_of_wind_700hPa")),
        }


class SoilMoisture:
    """Độ ẩm đất ở mốc 6 giờ gần nhất TRƯỚC t."""

    def __init__(self, store, provinces):
        self.store = store
        self.masks = provinces.masks(*store.grid())

    @staticmethod
    def time_before(t):
        previous = t - timedelta(seconds=1)
        return previous.replace(hour=previous.hour // SOIL_HOURS * SOIL_HOURS, minute=0, second=0, microsecond=0)

    def features(self, t):
        values, _ = self.store.at(self.time_before(t))
        return {f"dat_am_lop{k + 1}": _province_mean(values[k], self.masks) for k in range(values.shape[0])}
