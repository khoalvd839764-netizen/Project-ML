"""Địa hình theo tỉnh từ Copernicus DEM, và khoảng cách tới bờ biển.

DEM ô khoảng 90 m: độ dốc tính ở 90 m, rồi gộp thành ô 0,01° (12 × 12 điểm) trước khi gán cho tỉnh.
Bờ biển lấy từ mặt nạ biển của ERA5-Land (0,1°), nên khoảng cách tới bờ chỉ là xấp xỉ.
"""
from collections import deque

import numpy as np
import pandas as pd

from .geo import distance_km

FILL = -9999.0
BLOCK = 12
METERS_PER_DEGREE = 111_320.0
HIGH_M = 500


def _blocks(a):
    n = a.shape[0] // BLOCK
    return a.reshape(n, BLOCK, n, BLOCK).swapaxes(1, 2).reshape(n, n, BLOCK * BLOCK)


def tile_summary(path):
    """Gộp một ô DEM 1° thành lưới 100 × 100: số điểm hợp lệ, tổng độ cao, tổng độ dốc, số điểm cao, cao nhất."""
    with np.load(path) as z:
        h = np.where(z["do_cao_tb_m"] == FILL, np.nan, z["do_cao_tb_m"]).astype("float64")
        top = np.where(z["do_cao_max_m"] == FILL, np.nan, z["do_cao_max_m"])
        lat, lon = z["lat"], z["lon"]
    step = abs(lat[1] - lat[0]) * METERS_PER_DEGREE
    dy, dx = np.gradient(h)
    dy, dx = dy / step, dx / (step * np.cos(np.radians(lat))[:, None])
    slope = np.degrees(np.arctan(np.hypot(dx, dy)))
    hb, sb = _blocks(h), _blocks(slope)
    valid = ~np.isnan(hb)
    both = valid & ~np.isnan(sb)
    out = {
        "n": valid.sum(2), "h": np.where(valid, hb, 0).sum(2),
        "n_slope": both.sum(2), "slope": np.where(both, sb, 0).sum(2),
        "high": (valid & (np.nan_to_num(hb) > HIGH_M)).sum(2),
        "top": np.where(np.isnan(_blocks(top)), -np.inf, _blocks(top)).max(2),
    }
    centers = lambda c: c.reshape(-1, BLOCK).mean(1)
    return centers(lat), centers(lon), out


def sea_mask(land_file):
    """Biển: ô thiếu của ERA5-Land nối liền với biển ở mép đông (loại hồ nằm trong đất liền)."""
    with np.load(land_file) as z:
        empty = z["gia_tri"][0, 0] == FILL
        lat, lon = z["lat"], z["lon"]
    sea = np.zeros(empty.shape, bool)
    queue = deque((r, empty.shape[1] - 1) for r in range(empty.shape[0]) if empty[r, -1])
    for cell in queue:
        sea[cell] = True
    while queue:
        r, c = queue.popleft()
        for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= a < sea.shape[0] and 0 <= b < sea.shape[1] and empty[a, b] and not sea[a, b]:
                sea[a, b] = True
                queue.append((a, b))
    return lat, lon, sea


def coast_distance(provinces, land_file):
    """Khoảng cách trung bình và nhỏ nhất từ các ô của tỉnh tới ô biển ven bờ."""
    lat, lon, sea = sea_mask(land_file)
    land = ~sea
    near_land = np.zeros_like(sea)
    near_land[1:] |= land[:-1]
    near_land[:-1] |= land[1:]
    near_land[:, 1:] |= land[:, :-1]
    near_land[:, :-1] |= land[:, 1:]
    r, c = np.nonzero(sea & near_land)
    clat, clon = lat[r], lon[c]
    mean, low = [], []
    for a, o in zip(provinces.cell_lat, provinces.cell_lon):
        d = distance_km(a[:, None], o[:, None], clat[None, :], clon[None, :]).min(1)
        mean.append(d.mean())
        low.append(d.min())
    return np.array(mean), np.array(low)


def province_terrain(dem_dir, land_file, provinces, step=None):
    """Một dòng cho mỗi tỉnh: độ cao, độ dốc, tỷ lệ diện tích cao, khoảng cách tới bờ."""
    n = len(provinces.names)
    total = {k: np.zeros(n) for k in ("n", "h", "n_slope", "slope", "high")}
    top = np.full(n, -np.inf)
    tiles = sorted(dem_dir.glob("dem_*.npz"))
    for i, path in enumerate(tiles):
        south, west = int(path.stem[5:7]), int(path.stem[8:11])
        if provinces.overlaps(south, south + 1, west, west + 1):
            lat, lon, s = tile_summary(path)
            for p, mask in enumerate(provinces.masks(lat, lon)):
                if mask.any():
                    for k in total:
                        total[k][p] += s[k][mask].sum()
                    top[p] = max(top[p], s["top"][mask].max())
        if step:
            step(i + 1, len(tiles), path.stem)
    if (total["n"] == 0).any():
        raise ValueError("Có tỉnh không có ô địa hình nào")
    coast_mean, coast_min = coast_distance(provinces, land_file)
    return pd.DataFrame({
        "tinh": provinces.names,
        "dh_cao_tb_m": total["h"] / total["n"],
        "dh_cao_max_m": top,
        "dh_do_doc_tb_do": total["slope"] / total["n_slope"],
        "dh_ty_le_tren_500m": total["high"] / total["n"],
        "kc_bo_tb_km": coast_mean,
        "kc_bo_min_km": coast_min,
    })
