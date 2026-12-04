"""Hướng 2: độ ẩm và gió xung quanh tỉnh, từ ERA5 mặt đất vùng rộng (docs/analyst-after-train/06_bien_huong_2.md).

Chỉ đọc đúng hai mốc giờ: t và t trừ 12 giờ. Không học tham số nào từ dữ liệu.
q tính từ điểm sương và khí áp mực biển, nên trên đất cao bị thấp hơn thực.
"""
from datetime import timedelta

import numpy as np

from .geo import bearing_deg, distance_km
from .terrain import METERS_PER_DEGREE, tile_summary

LAG_HOURS = 12
SECONDS_PER_DAY = 86400.0
NOW = ["h2_am_300", "h2_vao_dong", "h2_vao_nam", "h2_vao_tay", "h2_hoi_tu_300", "h2_leo_nui"]
CHANGE = ["h2_am_300_d12", "h2_vao_d12", "h2_hoi_tu_300_d12"]
FEATURES = ["h2_am_300", "h2_am_300_d12", "h2_vao_dong", "h2_vao_nam", "h2_vao_tay", "h2_vao_d12",
            "h2_hoi_tu_300", "h2_hoi_tu_300_d12", "h2_leo_nui"]
# Bản đối chứng: cùng đại lượng nhưng lấy hoàn toàn tại t - 12 giờ
CONTROL = [name.replace("h2_", "h2c_", 1) for name in NOW]


def specific_humidity(dewpoint_c, pressure_hpa):
    """Độ ẩm riêng (g/kg) từ điểm sương (°C) và khí áp (hPa)."""
    e = 6.112 * np.exp(17.67 * dewpoint_c / (dewpoint_c + 243.5))
    return 1000.0 * 0.622 * e / (pressure_hpa - 0.378 * e)


def convergence_per_day(flux_u, flux_v, lat, lon):
    """Trừ độ phân kỳ của (flux_u, flux_v) trên lưới kinh vĩ độ; đơn vị của flux nhân 1/m, đổi ra mỗi ngày."""
    dx = np.gradient(flux_u, lon, axis=1) / (METERS_PER_DEGREE * np.cos(np.radians(lat))[:, None])
    dy = np.gradient(flux_v, lat, axis=0) / METERS_PER_DEGREE   # lat giảm dần: np.gradient giữ đúng dấu
    return -(dx + dy) * SECONDS_PER_DAY


def terrain_on_grid(dem_dir, lat, lon):
    """Độ cao trung bình (m) trong ô quanh từng điểm lưới; NaN ở ô không có dữ liệu DEM."""
    step_lat, step_lon = abs(lat[1] - lat[0]), abs(lon[1] - lon[0])
    total, count = np.zeros((lat.size, lon.size)), np.zeros((lat.size, lon.size))
    for path in sorted(dem_dir.glob("dem_*.npz")):
        blat, blon, s = tile_summary(path)
        iy = np.round((blat - lat[0]) / (lat[1] - lat[0])).astype(int)
        ix = np.round((blon - lon[0]) / step_lon).astype(int)
        oy = (iy >= 0) & (iy < lat.size) & (np.abs(lat[np.clip(iy, 0, lat.size - 1)] - blat) <= step_lat)
        ox = (ix >= 0) & (ix < lon.size) & (np.abs(lon[np.clip(ix, 0, lon.size - 1)] - blon) <= step_lon)
        rows, cols = np.ix_(iy[oy], ix[ox])
        np.add.at(total, (rows, cols), s["h"][np.ix_(oy, ox)])
        np.add.at(count, (rows, cols), s["n"][np.ix_(oy, ox)])
    return np.where(count > 0, total / np.maximum(count, 1), np.nan)


def slope_on_grid(height, lat, lon):
    """Đạo hàm độ cao theo hướng đông và hướng bắc (m/m)."""
    dx = np.gradient(height, lon, axis=1) / (METERS_PER_DEGREE * np.cos(np.radians(lat))[:, None])
    dy = np.gradient(height, lat, axis=0) / METERS_PER_DEGREE
    return dx, dy


class Surroundings:
    """Biến hướng 2 cho mọi tỉnh. Hình học (vành, cung, ô của tỉnh) tính một lần."""

    def __init__(self, store, provinces, lat, lon, height, cfg):
        self.store, self.lat, self.lon = store, lat, lon
        gx, gy = np.meshgrid(lon, lat)
        weight = np.cos(np.radians(gy)).ravel()
        inner, outer = cfg["vanh_km"]
        self.cells = provinces.masks(lat, lon)
        self.slope_x, self.slope_y = slope_on_grid(height, lat, lon)
        self.near, self.sectors, self.all_sectors = [], {k: [] for k in cfg["cung_do"]}, []
        nx, ny = [], []
        for i, (clat, clon) in enumerate(zip(provinces.centroid_lat, provinces.centroid_lon)):
            dist = distance_km(clat, clon, gy, gx).ravel()
            from_center = bearing_deg(clat, clon, gy, gx).ravel()
            self.near.append(self._weights(dist <= cfg["ban_kinh_km"], weight, "vùng gần", i))
            ring = (dist >= inner) & (dist <= outer)
            union = np.zeros(ring.shape, bool)
            for name, (low, high) in cfg["cung_do"].items():
                mask = ring & (from_center >= low) & (from_center < high)
                union |= mask
                self.sectors[name].append(self._weights(mask, weight, f"cung {name}", i))
            self.all_sectors.append(self._weights(union, weight, "cả cung", i))
            toward = np.radians(bearing_deg(gy, gx, clat, clon).ravel())
            nx.append(np.sin(toward))
            ny.append(np.cos(toward))
        self.near = np.array(self.near)
        self.sectors = {k: np.array(v) for k, v in self.sectors.items()}
        self.all_sectors = np.array(self.all_sectors)
        self.nx, self.ny = np.array(nx), np.array(ny)

    @staticmethod
    def _weights(mask, weight, label, province):
        w = np.where(mask, weight, 0.0)
        if w.sum() == 0:
            raise ValueError(f"Tỉnh thứ {province}: {label} không có ô lưới nào")
        return w / w.sum()

    def state(self, t):
        """Các đại lượng tại đúng giờ t: {tên: mảng theo tỉnh}."""
        values, names = self.store.at(t)
        band = lambda name: values[names.index(name)].astype("float64")
        u, v = band("u_component_of_wind_10m"), band("v_component_of_wind_10m")
        td, p = band("dewpoint_temperature_2m"), band("mean_sea_level_pressure")
        for field in (u, v, td, p):
            if (field == -9999.0).any() or not np.isfinite(field).all():
                raise ValueError(f"ERA5 vùng rộng có ô thiếu tại {t}")
        q = specific_humidity(td - 273.15, p / 100.0)
        qu, qv = q * u, q * v
        flat_u, flat_v = qu.ravel(), qv.ravel()
        inward = self.nx * flat_u + self.ny * flat_v                       # (tỉnh, ô)
        converge = convergence_per_day(qu, qv, self.lat, self.lon).ravel()
        climb = qu * self.slope_x + qv * self.slope_y
        upslope = []
        for mask in self.cells:
            v_ok = climb[mask][np.isfinite(climb[mask])]
            upslope.append(v_ok.mean() if v_ok.size else np.nan)
        out = {"h2_am_300": self.near @ q.ravel(), "h2_hoi_tu_300": self.near @ converge,
               "h2_leo_nui": np.array(upslope), "_vao_cung": (self.all_sectors * inward).sum(1)}
        for name, w in self.sectors.items():
            out[f"h2_vao_{name}"] = (w * inward).sum(1)
        return out

    def features(self, t):
        now, before = self.state(t), self.state(t - timedelta(hours=LAG_HOURS))
        out = {name: now[name] for name in NOW}
        out["h2_am_300_d12"] = now["h2_am_300"] - before["h2_am_300"]
        out["h2_vao_d12"] = now["_vao_cung"] - before["_vao_cung"]
        out["h2_hoi_tu_300_d12"] = now["h2_hoi_tu_300"] - before["h2_hoi_tu_300"]
        out.update({control: before[name] for name, control in zip(NOW, CONTROL)})
        return {name: out[name] for name in FEATURES + CONTROL}
