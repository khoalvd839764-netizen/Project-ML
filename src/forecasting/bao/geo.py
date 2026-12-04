"""Hình học: khoảng cách, đa giác tỉnh, ô lưới thuộc tỉnh."""
import json

import numpy as np
from matplotlib.path import Path as MplPath

EARTH_KM = 6371.0


def distance_km(lat1, lon1, lat2, lon2):
    """Khoảng cách vòng tròn lớn (km), nhận số hoặc mảng, tính theo độ."""
    la1, lo1, la2, lo2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2
    return 2 * EARTH_KM * np.arcsin(np.sqrt(a))


def bearing_deg(lat1, lon1, lat2, lon2):
    """Phương vị từ điểm 1 tới điểm 2, độ, theo chiều kim đồng hồ từ bắc."""
    la1, lo1, la2, lo2 = map(np.radians, (lat1, lon1, lat2, lon2))
    y = np.sin(lo2 - lo1) * np.cos(la2)
    x = np.cos(la1) * np.sin(la2) - np.sin(la1) * np.cos(la2) * np.cos(lo2 - lo1)
    return np.degrees(np.arctan2(y, x)) % 360


def rings(geom):
    """Các đa giác của một geometry GeoJSON, mỗi đa giác là danh sách vòng."""
    t = geom["type"]
    if t == "Polygon":
        yield geom["coordinates"]
    elif t == "MultiPolygon":
        yield from geom["coordinates"]
    elif t == "GeometryCollection":
        for g in geom["geometries"]:
            yield from rings(g)


def inside(poly, x, y):
    """Điểm nằm trong đa giác (quy tắc chẵn lẻ, tính cả lỗ). x, y là mảng cùng cỡ."""
    res = np.zeros(np.shape(x), bool)
    for ring in poly:
        p = np.asarray(ring)
        for (x1, y1), (x2, y2) in zip(p[:-1], p[1:]):
            if y1 != y2:
                res ^= ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1) + x1)
    return res


class Provinces:
    """Tỉnh của một bản ranh giới, gắn với một lưới (lat, lon) cho trước."""

    def __init__(self, geojson_path, name_field, lat, lon, max_lon, vertex_step, far_south=None):
        """far_south: (vĩ độ, kinh độ); bỏ đảo xa phía nam, tức điểm có lat dưới và lon trên hai mốc này."""
        self.max_lon, self.far_south = max_lon, far_south
        original = json.loads(geojson_path.read_text(encoding="utf-8"))["features"]
        # Đỉnh để đo khoảng cách lấy theo thứ tự trong tệp: lấy thưa theo thứ tự khác sẽ đổi số mốc t
        pts = np.array([p for f in original for poly in rings(f["geometry"]) for p in poly[0]])
        pts = pts[pts[:, 0] <= max_lon][::vertex_step]
        pts = pts[self.keep(pts[:, 1], pts[:, 0])]       # lọc sau khi lấy thưa để các đỉnh còn lại không đổi
        self.vertex_lon, self.vertex_lat = pts[:, 0], pts[:, 1]
        feats = sorted(original, key=lambda f: f["properties"][name_field])
        self.names = [f["properties"][name_field] for f in feats]
        self.polys = [list(rings(f["geometry"])) for f in feats]
        gx, gy = np.meshgrid(lon, lat)
        self.cells, self.cell_lat, self.cell_lon = [], [], []
        for name, polys in zip(self.names, self.polys):
            mask = np.zeros(gx.shape, bool)
            for poly in polys:
                mask |= inside(poly, gx, gy)
            mask &= self.keep(gy, gx)
            if not mask.any():
                raise ValueError(f"Tỉnh {name} không có ô lưới nào")
            self.cells.append(np.flatnonzero(mask.ravel()))
            self.cell_lat.append(gy[mask])
            self.cell_lon.append(gx[mask])
        self.centroid_lat = np.array([a.mean() for a in self.cell_lat])
        self.centroid_lon = np.array([a.mean() for a in self.cell_lon])
        self.edges = []
        for polys in self.polys:
            for poly in polys:
                seg = [np.hstack([np.asarray(r)[:-1, :2], np.asarray(r)[1:, :2]]) for r in poly]
                self.edges.append(tuple(np.vstack(seg).T))

    def keep(self, lat, lon):
        """Điểm được tính là thuộc phần đang xét: không phải đảo xa phía đông hay phía nam."""
        ok = lon <= self.max_lon
        if self.far_south:
            ok &= ~((lat < self.far_south[0]) & (lon > self.far_south[1]))
        return ok

    def overlaps(self, south, north, west, east):
        """Có đa giác nào có khung bao chạm vào khung đã cho không."""
        return any(x1.min() <= east and x1.max() >= west and y1.min() <= north and y1.max() >= south
                   for x1, y1, _, _ in self.edges)

    def masks(self, lat, lon):
        """Mặt nạ ô (theo tâm ô) của từng tỉnh trên một lưới khác, dùng matplotlib cho nhanh."""
        gx, gy = np.meshgrid(lon, lat)
        points = np.column_stack([gx.ravel(), gy.ravel()])
        allowed = self.keep(points[:, 1], points[:, 0])
        out = []
        for polys in self.polys:
            hit = np.zeros(len(points), bool)
            for poly in polys:
                outer = np.asarray(poly[0])[:, :2]
                box = allowed & (points >= outer.min(0)).all(1) & (points <= outer.max(0)).all(1)
                ix = np.flatnonzero(box)
                if ix.size:
                    inner = np.zeros(ix.size, bool)
                    for ring in poly:
                        inner ^= MplPath(np.asarray(ring)[:, :2]).contains_points(points[ix])
                    hit[ix] |= inner
            out.append(hit.reshape(gx.shape))
        return out

    def distance_to_vertices(self, lat, lon):
        """Khoảng cách tới đỉnh ranh giới gần nhất: cách đo dùng để chọn thời điểm t."""
        return float(distance_km(lat, lon, self.vertex_lat, self.vertex_lon).min())

    def contains_point(self, lat, lon):
        """Điểm nằm trong đất liền hoặc đảo của một tỉnh nào đó (tính trên mảng cạnh cho nhanh)."""
        for x1, y1, x2, y2 in self.edges:
            cross = (y1 > lat) != (y2 > lat)
            if cross.any():
                x = (x2[cross] - x1[cross]) * (lat - y1[cross]) / (y2[cross] - y1[cross]) + x1[cross]
                if np.count_nonzero(lon < x) % 2:
                    return True
        return False

    def distance_to_cells(self, lat, lon):
        """Khoảng cách tới ô gần nhất của từng tỉnh (xấp xỉ khoảng cách tới mép tỉnh)."""
        return np.array([distance_km(lat, lon, a, o).min() for a, o in zip(self.cell_lat, self.cell_lon)])

    def stats(self, grid, percentile):
        """Trung bình, phân vị và lớn nhất của một lưới theo từng tỉnh: mảng (tỉnh, 3)."""
        flat = grid.ravel()
        out = np.empty((len(self.names), 3))
        for i, ix in enumerate(self.cells):
            v = flat[ix]
            out[i] = v.mean(), np.percentile(v, percentile), v.max()
        return out
