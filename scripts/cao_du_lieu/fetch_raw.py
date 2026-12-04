"""Kéo toàn bộ dữ liệu thô của dự án về data/raw/, có thanh tiến độ phần trăm.

Chạy từ thư mục gốc:
    .venv/bin/python scripts/cao_du_lieu/fetch_raw.py              # tất cả (chạy thử Kajiki trước)
    .venv/bin/python scripts/cao_du_lieu/fetch_raw.py --pilot      # chỉ chạy thử Kajiki
    .venv/bin/python scripts/cao_du_lieu/fetch_raw.py --status     # xem tiến độ từ tiến trình khác

Chạy lại sẽ bỏ qua tệp đã có. Dữ liệu lưới lấy nguyên giá trị từng ô (không nội suy),
thời gian UTC, ô thiếu ghi -9999.
"""
import argparse
import csv
import hashlib
import io
import json
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import ee
import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
INTERIM = ROOT / "data" / "interim"
PROJECT = os.environ.get("EE_PROJECT", "gen-lang-client-0832930909")
HIGH_VOLUME = "https://earthengine-highvolume.googleapis.com"

LON_MIN, LON_MAX, LAT_MIN, LAT_MAX = 101.5, 111.0, 7.0, 24.0
YEARS = (1998, 2025)
RADIUS_KM = 500
PAD = timedelta(days=3)
FILL = -9999.0
WORKERS = 8
# MB ước tính mỗi việc, để phần trăm tổng phản ánh dung lượng thay vì số việc
MB_MOI_VIEC = {"Địa hình": 5.5, "IMERG": 0.38, "ERA5": 0.95, "ERA5-Land": 0.38, "Trạm NOAA": 0.1}

IBTRACS = RAW / "ibtracs" / "ibtracs.WP.list.v04r01.csv"
ERA5_BANDS = [
    "u_component_of_wind_10m",
    "v_component_of_wind_10m",
    "instantaneous_10m_wind_gust",
    "wind_gust_since_previous_post_processing_10m",
    "dewpoint_temperature_2m",
    "mean_sea_level_pressure",
]
LAND_BANDS = [f"volumetric_soil_water_layer_{k}" for k in (1, 2, 3, 4)]
DEM_ID = "COPERNICUS/DEM/GLO30_2024_1"
NOAA = "https://www.ncei.noaa.gov/pub/data"


def make_grid(step, lon0, lon1, lat0, lat1):
    """Lưới có tâm ô nằm đúng trên tâm ô gốc; lon0/lat1 là mép trái/mép trên."""
    width, height = round((lon1 - lon0) / step), round((lat1 - lat0) / step)
    return {
        "dimensions": {"width": width, "height": height},
        "affineTransform": {"scaleX": step, "shearX": 0, "translateX": lon0,
                            "shearY": 0, "scaleY": -step, "translateY": lat1},
        "crsCode": "EPSG:4326",
    }


def grid_centers(grid):
    t, d = grid["affineTransform"], grid["dimensions"]
    lon = t["translateX"] + t["scaleX"] * (np.arange(d["width"]) + 0.5)
    lat = t["translateY"] + t["scaleY"] * (np.arange(d["height"]) + 0.5)
    return lon, lat


GRID_IMERG = make_grid(0.1, 101.5, 111.0, 7.0, 24.0)
GRID_ERA5 = make_grid(0.25, 101.375, 111.125, 6.875, 24.125)
GRID_LAND = make_grid(0.1, 101.45, 111.05, 6.95, 24.05)


# ---------------------------------------------------------------- tiện ích
lock = threading.Lock()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def record(path, source):
    """Ghi một dòng vào danh mục tệp đã tải."""
    manifest = RAW / "manifest.csv"
    row = [path.relative_to(ROOT).as_posix(), source,
           datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), path.stat().st_size, sha256(path)]
    with lock:
        new = not manifest.exists()
        with open(manifest, "a", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            if new:
                w.writerow(["tep", "nguon", "luc_tai_utc", "byte", "sha256"])
            w.writerow(row)


def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".part")
    tmp.write_bytes(data)
    tmp.replace(path)


def save_npz(path, source, **arrays):
    buf = io.BytesIO()
    np.savez_compressed(buf, **arrays)
    atomic_write(path, buf.getvalue())
    record(path, source)


def retry(fn, tries=6):
    for i in range(tries):
        try:
            return fn()
        except FileNotFoundError:
            raise
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(min(60, 3 * 2 ** i))


def pixels(image, grid):
    """Trả mảng (băng, hàng, cột) float32."""
    res = retry(lambda: ee.data.computePixels({
        "expression": image.unmask(FILL, False).toFloat(),
        "fileFormat": "NUMPY_NDARRAY",
        "grid": grid,
    }))
    return np.stack([res[n] for n in res.dtype.names]).astype("float32")


# ---------------------------------------------------------------- tiến độ
class Progress:
    def __init__(self, totals):
        self.totals = totals                      # {giai đoạn: số việc}
        self.done = {k: 0 for k in totals}
        self.failed = []
        self.start = time.time()
        self.stage, self.stage_start, self.fetched = None, 0.0, 0   # đo tốc độ riêng từng giai đoạn
        self.tty = sys.stdout.isatty()
        self.last_print = 0.0

    def step(self, stage, skipped=False, error=None):
        self.done[stage] += 1
        if stage != self.stage:
            self.stage, self.stage_start, self.fetched = stage, time.time(), 0
        if not skipped:
            self.fetched += 1
        if error:
            self.failed.append(f"{stage}: {error}")
            self.line(f"LỖI {stage}: {error}")
        self.show(stage)

    def line(self, text):
        sys.stdout.write(("\r\033[K" if self.tty else "") + text + "\n")
        sys.stdout.flush()

    def show(self, stage):
        n, total = sum(self.done.values()), sum(self.totals.values())
        weight = {k: MB_MOI_VIEC.get(k, 1.0) for k in self.totals}
        pct = 100 * sum(self.done[k] * weight[k] for k in weight) / sum(self.totals[k] * weight[k] for k in weight)
        elapsed = time.time() - self.start
        left = self.totals[stage] - self.done[stage]
        eta = (time.time() - self.stage_start) / self.fetched * left if self.fetched else 0
        bar = "#" * int(pct / 4) + "-" * (25 - int(pct / 4))
        s = (f"[{bar}] {pct:5.1f}% tổng | {stage} {self.done[stage]}/{self.totals[stage]} "
             f"({100 * self.done[stage] / self.totals[stage]:.0f}%) | đã chạy {fmt(elapsed)} "
             f"| giai đoạn này còn {fmt(eta)} | lỗi {len(self.failed)}")
        now = time.time()
        end = self.done[stage] == self.totals[stage]
        if self.tty:
            sys.stdout.write("\r\033[K" + s[:200] + ("\n" if end else ""))
            sys.stdout.flush()
        elif end or now - self.last_print > 10:
            print(s, flush=True)
            self.last_print = now
        if end or now - getattr(self, "last_json", 0) > 2:
            self.last_json = now
            (RAW / "progress.json").write_text(json.dumps({
                "phan_tram": round(pct, 1), "xong": n, "tong": total, "giai_doan": stage,
                "chi_tiet": {k: f"{self.done[k]}/{self.totals[k]}" for k in self.totals},
                "giai_doan_con_lai_giay": round(eta), "loi": len(self.failed),
                "cap_nhat": datetime.now().isoformat(timespec="seconds"),
            }, ensure_ascii=False, indent=2), encoding="utf-8")


def fmt(sec):
    h, r = divmod(int(sec), 3600)
    return f"{h}g{r // 60:02d}p" if h else f"{r // 60}p{r % 60:02d}s"


def run_stage(prog, stage, jobs, workers=WORKERS):
    """jobs: danh sách (nhãn, đường dẫn, hàm tải)."""
    todo = []
    for label, path, fn in jobs:
        if path.exists():
            prog.step(stage, skipped=True)
        else:
            todo.append((label, fn))
    if not todo:
        return
    pool = ThreadPoolExecutor(workers)
    futures = {pool.submit(fn): label for label, fn in todo}
    try:
        for f in as_completed(futures):
            err = f.exception()
            prog.step(stage, error=f"{futures[f]}: {str(err)[:200]}" if err else None)
    except KeyboardInterrupt:
        pool.shutdown(wait=False, cancel_futures=True)
        print("\nĐã dừng. Chạy lại lệnh để tải tiếp.")
        os._exit(130)
    pool.shutdown()


# ---------------------------------------------------------------- danh sách bão, ngày
def vietnam(version):
    prop, name = ("ADM0_NAME", "Viet Nam") if version == 2015 else ("ISO3_CODE", "VNM")
    return ee.FeatureCollection(f"FAO/GAUL/{version}/level1").filter(ee.Filter.eq(prop, name))


def boundary_path(version):
    return RAW / "ranh_gioi" / f"gaul{version}_vietnam_tinh.geojson"


def fetch_boundary(version):
    fc = vietnam(version)
    ids = retry(lambda: fc.aggregate_array("system:index").getInfo())
    feats = []
    for i in ids:
        feats.append(retry(lambda: ee.Feature(fc.filter(ee.Filter.eq("system:index", i)).first()).getInfo()))
    data = json.dumps({"type": "FeatureCollection", "features": feats}, ensure_ascii=False)
    atomic_write(boundary_path(version), data.encode())
    record(boundary_path(version), f"FAO/GAUL/{version}/level1")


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


def storm_days():
    """Danh sách bão từng đến cách đất liền Việt Nam dưới RADIUS_KM và các ngày cần tải.

    Đã có danh_sach_bao.csv thì dùng lại; xóa tệp đó nếu đổi bán kính, giai đoạn hoặc số ngày đệm.
    """
    out = INTERIM / "danh_sach_bao.csv"
    if out.exists():
        s = pd.read_csv(out, parse_dates=["tu_ngay", "den_ngay"])
        return len(s), days_between(s.tu_ngay.dt.date, s.den_ngay.dt.date)
    gj = json.loads(boundary_path(2025).read_text(encoding="utf-8"))
    pts = np.array([p for f in gj["features"] for poly in rings(f["geometry"]) for p in poly[0]])
    pts = pts[pts[:, 0] <= 110.5][::5]            # bỏ đảo xa bờ khỏi phép đo, thưa bớt đỉnh
    plon, plat = np.radians(pts[:, 0]), np.radians(pts[:, 1])

    d = pd.read_csv(IBTRACS, skiprows=[1], low_memory=False, keep_default_na=False, na_values=["", " "])
    d = d[d.SEASON.between(*YEARS) & ~d.TRACK_TYPE.str.contains("spur")
          & d.LAT.between(0, 35) & d.LON.between(90, 135)].copy()
    km = []
    for la, lo in zip(np.radians(d.LAT), np.radians(d.LON)):
        a = np.sin((plat - la) / 2) ** 2 + np.cos(la) * np.cos(plat) * np.sin((plon - lo) / 2) ** 2
        km.append(12742 * np.arcsin(np.sqrt(a.min())))
    d["km"] = km
    near = d[d.km <= RADIUS_KM].copy()
    near["t"] = pd.to_datetime(near.ISO_TIME)
    s = near.groupby("SID").agg(NAME=("NAME", "first"), SEASON=("SEASON", "first"),
                                vao=("t", "min"), ra=("t", "max"), km_gan_nhat=("km", "min"))
    s["tu_ngay"] = (s.vao - PAD).dt.date
    s["den_ngay"] = (s.ra + PAD).dt.date
    INTERIM.mkdir(parents=True, exist_ok=True)
    s.sort_values("vao").round({"km_gan_nhat": 0}).to_csv(out)
    return len(s), days_between(s.tu_ngay, s.den_ngay)


def days_between(starts, ends):
    days = set()
    for a, b in zip(starts, ends):
        days.update(a + timedelta(n) for n in range((b - a).days + 1))
    return sorted(x for x in days if x >= date(YEARS[0], 1, 1))


# ---------------------------------------------------------------- dữ liệu lưới
def day_path(kind, d):
    return RAW / f"{kind}_luoi" / str(d.year) / f"{kind}_{d:%Y%m%d}.npz"


def save_day(kind, d, source, grid, **arrays):
    lon, lat = grid_centers(grid)
    save_npz(day_path(kind, d), source, lon=lon, lat=lat, **arrays)


def fetch_imerg(d):
    """Mưa cộng theo giờ (mm) từ hai ảnh 30 phút; kèm số ảnh và số ảnh bản cuối mỗi giờ."""
    base = ee.ImageCollection("NASA/GPM_L3/IMERG_V07")
    empty = ee.ImageCollection([ee.Image(0).toFloat().updateMask(0).rename("precipitation")])
    bands = []
    for h in range(24):
        start = ee.Date(f"{d}T{h:02d}:00:00")
        c = base.filterDate(start, start.advance(1, "hour"))
        rain = c.select("precipitation").map(lambda i: i.toFloat()).merge(empty).sum().multiply(0.5)
        bands += [rain.rename(f"mua{h:02d}"),
                  ee.Image.constant(c.size()).rename(f"anh{h:02d}"),
                  ee.Image.constant(c.filter(ee.Filter.eq("status", "permanent")).size()).rename(f"cuoi{h:02d}")]
    a = pixels(ee.Image.cat(bands), GRID_IMERG)
    n = a[1::3, 0, 0].astype("int8")
    mm = a[0::3]
    mm[n == 0] = FILL
    save_day("imerg", d, "NASA/GPM_L3/IMERG_V07 precipitation", GRID_IMERG,
             mua_mm=mm, so_anh=n, so_anh_ban_cuoi=a[2::3, 0, 0].astype("int8"))


def fetch_hourly(kind, d, collection, bands, grid, hours):
    base = ee.ImageCollection(collection)
    imgs = []
    for h in hours:
        start = ee.Date(f"{d}T{h:02d}:00:00")
        img = ee.Image(base.filterDate(start, start.advance(1, "hour")).first()).select(bands)
        imgs.append(img.rename([f"b{k}_{h:02d}" for k in range(len(bands))]))
    a = pixels(ee.Image.cat(imgs), grid)
    a = a.reshape(len(hours), len(bands), *a.shape[1:])
    save_day(kind, d, collection, grid, gia_tri=a, bien=np.array(bands), gio_utc=np.array(hours, "int8"))


def fetch_era5(d):
    fetch_hourly("era5", d, "ECMWF/ERA5/HOURLY", ERA5_BANDS, GRID_ERA5, list(range(24)))


def fetch_land(d):
    fetch_hourly("era5land", d, "ECMWF/ERA5_LAND/HOURLY", LAND_BANDS, GRID_LAND, [0, 6, 12, 18])


def dem_path(lon, lat):
    return RAW / "dem_90m" / f"dem_N{lat:02d}E{lon:03d}.npz"


def fetch_dem(lon, lat):
    """Một ô 1 độ ở khoảng 90 m: độ cao trung bình và lớn nhất của các điểm 30 m."""
    col = ee.ImageCollection(DEM_ID).select("DEM")
    proj = col.filterBounds(ee.Geometry.Point(105.5, 18.5)).first().projection()
    mosaic = col.mosaic().setDefaultProjection(proj)
    reducer = ee.Reducer.mean().combine(ee.Reducer.max(), sharedInputs=True)
    grid = make_grid(1 / 1200, lon, lon + 1, lat, lat + 1)
    img = mosaic.reduceResolution(reducer, maxPixels=64).rename(["tb", "max"])
    a = pixels(img, grid)
    glon, glat = grid_centers(grid)
    save_npz(dem_path(lon, lat), DEM_ID, lon=glon, lat=glat, do_cao_tb_m=a[0], do_cao_max_m=a[1])


# ---------------------------------------------------------------- trạm NOAA
def http(url, path, source):
    def go():
        r = requests.get(url, timeout=120, headers={"User-Agent": "research-data-fetch/1.0"})
        if r.status_code == 404:
            raise FileNotFoundError(url)
        r.raise_for_status()
        return r.content
    try:
        data = retry(go)
    except FileNotFoundError:
        atomic_write(path.with_name(path.name + ".404"), url.encode())
        return
    atomic_write(path, data)
    record(path, source)


def station_jobs():
    ghcn, isd = RAW / "ghcn_daily", RAW / "isd"
    for url, path in [(f"{NOAA}/ghcn/daily/ghcnd-stations.txt", ghcn / "ghcnd-stations.txt"),
                      (f"{NOAA}/noaa/isd-history.csv", isd / "isd-history.csv")]:
        if not path.exists():
            http(url, path, url)
    jobs = []

    def job(url, path):
        done = path.with_name(path.name + ".404")
        jobs.append((path.name, done if done.exists() else path, lambda: http(url, path, url)))

    for line in (ghcn / "ghcnd-stations.txt").read_text().splitlines():
        if line.startswith("VM"):
            sid = line.split()[0]
            job(f"{NOAA}/ghcn/daily/by_station/{sid}.csv.gz", ghcn / f"{sid}.csv.gz")
    h = pd.read_csv(isd / "isd-history.csv", dtype=str)
    for r in h[h.CTRY == "VM"].itertuples():
        for y in range(max(YEARS[0], int(r.BEGIN[:4])), min(YEARS[1], int(r.END[:4])) + 1):
            name = f"{r.USAF}-{r.WBAN}-{y}.gz"
            job(f"{NOAA}/noaa/{y}/{name}", isd / str(y) / name)
    return jobs


# ---------------------------------------------------------------- chạy thử Kajiki
def inside(poly, lon, lat):
    """Tâm ô nằm trong đa giác (quy tắc chẵn lẻ, tính cả lỗ)."""
    x, y = np.meshgrid(lon, lat)
    res = np.zeros(x.shape, bool)
    for ring in poly:
        p = np.asarray(ring)
        for (x1, y1), (x2, y2) in zip(p[:-1], p[1:]):
            if y1 != y2:
                res ^= ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1) + x1)
    return res


def pilot_check():
    """So mưa 24 giờ gộp từ lưới vừa tải với CSV mẫu đã có. Trả True nếu khớp."""
    sample = RAW / "imerg" / "kajiki_2025_imerg_tinh.csv"
    if not sample.exists():
        print("Không có CSV mẫu, bỏ qua đối chiếu.")
        return True
    t0 = datetime(2025, 8, 25, 9)
    total, lon, lat = 0, None, None
    for h in range(24):
        t = t0 + timedelta(hours=h)
        z = np.load(day_path("imerg", t.date()))
        total, lon, lat = total + z["mua_mm"][t.hour], z["lon"], z["lat"]
    gj = json.loads(boundary_path(2015).read_text(encoding="utf-8"))
    ref = pd.read_csv(sample)
    ref = ref[ref.moc_gio == 24]
    ok = True
    print("\nĐối chiếu Kajiki, mưa 24 giờ (mẫu cũ -> tính từ lưới):")
    for r in ref.itertuples():
        mask = np.zeros(total.shape, bool)
        for f in gj["features"]:
            if f["properties"]["ADM1_NAME"] == r.tinh:
                for poly in rings(f["geometry"]):
                    mask |= inside(poly, lon, lat)
        mean, mx = float(total[mask].mean()), float(total[mask].max())
        good = abs(mean - r.mua_tb_mm) <= max(5, 0.15 * r.mua_tb_mm)
        ok &= good
        print(f"  {r.tinh:18s} TB {r.mua_tb_mm:6.1f} -> {mean:6.1f} | max {r.mua_max_mm:6.1f} -> {mx:6.1f}"
              f" | {'khớp' if good else 'LỆCH'}")
    return ok


# ---------------------------------------------------------------- chính
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true", help="chỉ chạy thử Kajiki")
    ap.add_argument("--status", action="store_true", help="in tiến độ hiện tại rồi thoát")
    args = ap.parse_args()
    if args.status:
        p = RAW / "progress.json"
        print(p.read_text(encoding="utf-8") if p.exists() else "chưa có tiến độ")
        return 0

    ee.Initialize(project=PROJECT, opt_url=HIGH_VOLUME)
    if not IBTRACS.exists():
        sys.exit(f"Thiếu {IBTRACS}")
    manifest = RAW / "manifest.csv"
    if not manifest.exists() or IBTRACS.relative_to(ROOT).as_posix() not in manifest.read_text():
        record(IBTRACS, "IBTrACS v04r01 WP (tải 2026-12-02)")

    print("1. Ranh giới tỉnh", flush=True)
    for v in (2025, 2015):
        if not boundary_path(v).exists():
            fetch_boundary(v)
    print("2. Lập danh sách bão", flush=True)
    n_storms, days = storm_days()
    print(f"   {n_storms} cơn bão, {len(days)} ngày cần tải (data/interim/danh_sach_bao.csv)")

    print("3. Chạy thử bão Kajiki", flush=True)
    kajiki = [date(2025, 8, 25) + timedelta(n) for n in range(4)]
    kinds = [("IMERG", "imerg", fetch_imerg), ("ERA5", "era5", fetch_era5), ("ERA5-Land", "era5land", fetch_land)]

    def grid_jobs(kind, fn, ds):
        return [(str(d), day_path(kind, d), lambda d=d, fn=fn: fn(d)) for d in ds]

    prog = Progress({f"thử {label}": len(kajiki) for label, _, _ in kinds})
    for label, kind, fn in kinds:
        run_stage(prog, f"thử {label}", grid_jobs(kind, fn, kajiki))
    if prog.failed:
        sys.exit("Chạy thử có lỗi, dừng lại.")
    if not pilot_check():
        sys.exit("Số liệu lưới lệch so với mẫu cũ, dừng để kiểm tra.")
    if args.pilot:
        return 0

    print("\n4. Tải toàn bộ (Ctrl+C để dừng, chạy lại để tải tiếp)", flush=True)
    dem = [(f"N{la}E{lo}", dem_path(lo, la), lambda lo=lo, la=la: fetch_dem(lo, la))
           for la in range(8, 24) for lo in range(102, 110)]
    stations = station_jobs()
    stages = {"Địa hình": dem}
    for label, kind, fn in kinds:
        stages[label] = grid_jobs(kind, fn, days)
    stages["Trạm NOAA"] = stations
    prog = Progress({k: len(v) for k, v in stages.items()})
    for name, jobs in stages.items():
        run_stage(prog, name, jobs, workers=4 if name in ("Trạm NOAA", "Địa hình") else WORKERS)

    size = sum(p.stat().st_size for p in RAW.rglob("*") if p.is_file())
    print(f"\nXong. data/raw hiện {size / 1e9:.2f} GB. Số việc lỗi: {len(prog.failed)}")
    if prog.failed:
        (RAW / "loi_tai.txt").write_text("\n".join(prog.failed), encoding="utf-8")
        print("Chi tiết: data/raw/loi_tai.txt. Chạy lại lệnh để thử tiếp các việc lỗi.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
