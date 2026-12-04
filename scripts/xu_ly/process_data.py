"""Xử lý dữ liệu gốc thành bảng mẫu (cơn bão, thời điểm dự báo, tỉnh), kiểm tra chất lượng và EDA.

Chạy từ thư mục gốc:
    .venv/bin/python scripts/xu_ly/process_data.py --thu        # chạy thử khoảng 20 cơn
    .venv/bin/python scripts/xu_ly/process_data.py              # toàn bộ mùa học 1998–2019
    .venv/bin/python scripts/xu_ly/process_data.py --theo-doi   # xem tiến độ từ terminal khác

Chỉ tạo bảng cho mùa học; mã chặn đọc mưa của mùa test (xem read_limit).
"""
import argparse
import hashlib
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from forecasting.bao import quality  # noqa: E402
from forecasting.bao.atmosphere import Atmosphere, DailyGrid, SoilMoisture  # noqa: E402
from forecasting.bao.split import fold_table  # noqa: E402
from forecasting.bao.terrain import province_terrain  # noqa: E402
from forecasting.bao.geo import Provinces  # noqa: E402
from forecasting.bao.progress import Progress, watch  # noqa: E402
from forecasting.bao.rain import RainStore  # noqa: E402
from forecasting.bao.storms import forecast_times, load_tracks  # noqa: E402
from forecasting.bao.table import build_table  # noqa: E402
from forecasting.utils import load_config  # noqa: E402

RAW = ROOT / "data" / "raw"
STATUS = Path("data") / "interim" / "tien_do_xu_ly.json"
IBTRACS = RAW / "ibtracs" / "ibtracs.WP.list.v04r01.csv"


def load_provinces(cfg, grid, version=None, name_field=None):
    b = cfg["ranh_gioi"]
    return Provinces(RAW / "ranh_gioi" / f"gaul{version or b['ban']}_vietnam_tinh.geojson",
                     name_field or b["cot_ten"], *grid, b["kinh_do_toi_da"], b["thua_dinh"],
                     (b["dao_xa_nam"]["vi_do_duoi"], b["dao_xa_nam"]["kinh_do_tren"]))


def kajiki_check(cfg):
    """Đối chiếu cách gộp theo tỉnh với mẫu Kajiki (ranh giới 2015). Chỉ so số, không dùng để học."""
    rain = RainStore(RAW / "imerg_luoi")
    old = load_provinces(cfg, rain.grid(), 2015, "ADM1_NAME")
    ref = pd.read_csv(RAW / "imerg" / "kajiki_2025_imerg_tinh.csv")
    ref = ref[ref.moc_gio == 24]
    values = old.stats(rain.window(datetime(2025, 8, 25, 9), 24), cfg["nhan"]["phan_vi_phu"])
    worst = 0.0
    for r in ref.itertuples():
        mean = values[old.names.index(r.tinh), 0]
        if abs(mean - r.mua_tb_mm) > max(5, 0.15 * r.mua_tb_mm):
            raise SystemExit(f"Đối chiếu Kajiki lệch ở {r.tinh}: mẫu {r.mua_tb_mm}, tính lại {mean:.1f}")
        worst = max(worst, abs(mean - r.mua_tb_mm))
    return f"{len(ref)} tỉnh khớp, lệch lớn nhất {worst:.1f} mm"


def read_limit(cfg):
    """Mốc chặn đọc mưa: đầu năm test cộng cửa sổ nhãn dài nhất.

    Cơn cuối tháng 12 của mùa học có nhãn kéo sang đầu năm sau; mẫu test sớm nhất ở giữa năm.
    """
    return datetime(cfg["mau"]["mua_test"][0], 1, 1) + timedelta(hours=max(cfg["nhan"]["cua_so_gio"]))


def write_folds(table, cfg, path, prog):
    """Tệp gán nhóm vào phần: tạo một lần rồi giữ cố định; nhóm bão đổi thì dừng để người dùng quyết định."""
    c = cfg["chia_phan"]
    folds = fold_table(table, "nhan_tb_24h", c["so_phan"], c["so_cach_chia"], cfg["seed"])
    if path.exists():
        old = pd.read_csv(path)
        if set(old.nhom) != set(folds.nhom):
            raise SystemExit(f"Nhóm bão đã đổi so với {path}. Xóa tệp đó nếu muốn chia lại.")
        prog.log(f"   Giữ tệp gán phần có sẵn: {path.name}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    folds.to_csv(path, index=False)
    prog.log(f"   Đã ghi tệp gán phần: {path.name}")


def pick_pilot(times, cfg):
    sids = np.sort(times.SID.unique())
    rng = np.random.default_rng(cfg["seed"])
    return times[times.SID.isin(rng.choice(sids, cfg["mau"]["so_con_chay_thu"], replace=False))]


def markdown(frame):
    head = "| " + " | ".join(map(str, frame.columns)) + " |\n|" + "---|" * len(frame.columns)
    return head + "\n" + "\n".join("| " + " | ".join(map(str, r)) + " |" for r in frame.itertuples(index=False))


def report(table, provinces, cfg, results, station, kajiki, summary):
    """Ghi bảng CSV và một báo cáo markdown. Trả về danh sách kiểm tra."""
    results.mkdir(parents=True, exist_ok=True)
    w = cfg["nhan"]["cua_so_gio"][0]
    checked = quality.checks(table, provinces, cfg)
    band = pd.cut(table.kc_dat_lien_km, [-1, 0, 200, 500], labels=["trên đất liền", "dưới 200 km", "200–500 km"])
    near = pd.cut(table.kc_tinh_gan_km, [-1, 100, 200, 300, 500, 800, 1e5],
                  labels=["0–100", "100–200", "200–300", "300–500", "500–800", "trên 800"])
    parts = {
        "thieu_du_lieu": quality.missing(table),
        "su_kien": quality.events(table, cfg),
        "theo_mua": quality.breakdown(table, cfg, "mua_bao"),
        "theo_thang": quality.breakdown(table, cfg, "thang"),
        "theo_tinh": quality.breakdown(table, cfg, "tinh"),
        "theo_vi_tri_tam": quality.breakdown(table.assign(vi_tri_tam=band), cfg, "vi_tri_tam"),
        "theo_khoang_cach_tinh_km": quality.breakdown(table.assign(kc_tinh=near), cfg, "kc_tinh"),
    }
    for name, frame in parts.items():
        frame.to_csv(results / f"{name}.csv", index=False)
    checks_frame = pd.DataFrame(checked, columns=["ma", "tieu_chi", "dat", "chi_tiet"])
    checks_frame["dat"] = np.where(checks_frame.dat, "đạt", "KHÔNG ĐẠT")
    corr = table[["mua_truoc24_tb", f"mua_{w}h_tb"]].corr().iloc[0, 1]
    text = ["# Báo cáo chất lượng dữ liệu và EDA", "",
            f"Tạo tự động bởi `scripts/xu_ly/process_data.py` lúc {datetime.now():%Y-%m-%d %H:%M}.", "",
            "## Tóm tắt", "", markdown(pd.DataFrame(summary.items(), columns=["muc", "gia_tri"])), "",
            f"Đối chiếu mẫu Kajiki: {kajiki}.", "",
            "## Kiểm tra", "", markdown(checks_frame), "",
            "## Cột có dữ liệu thiếu", "", markdown(parts["thieu_du_lieu"].query("thieu_phan_tram > 0")), "",
            f"## Sự kiện, cửa sổ {w} giờ", "", markdown(parts["su_kien"].query("cua_so_gio == @w")), "",
            "## Nhãn chính theo vị trí tâm bão", "", markdown(parts["theo_vi_tri_tam"]), "",
            "## Nhãn chính theo khoảng cách tâm bão tới tỉnh (km)", "", markdown(parts["theo_khoang_cach_tinh_km"]), "",
            "## Nhãn chính theo tháng", "", markdown(parts["theo_thang"]), "",
            f"Tương quan mưa 24 giờ trước và {w} giờ sau (trung bình tỉnh): {corr:.2f}.", "",
            "## Đối chiếu IMERG với trạm GHCN-Daily", "",
            markdown(pd.DataFrame(station.items(), columns=["muc", "gia_tri"])), ""]
    (results / "bao_cao.md").write_text("\n".join(text), encoding="utf-8")
    return checked


def run(args, cfg):
    base = Path(args.ra).resolve() if args.ra else ROOT
    interim, processed = base / "data" / "interim", base / "data" / "processed"
    tag = "thu" if args.thu else "{}_{}".format(*cfg["mau"]["mua_hoc"])
    results = base / "results" / "tables" / f"du_lieu_{tag}"
    prog = Progress([("đối chiếu Kajiki", 5), ("sinh thời điểm dự báo", 15), ("địa hình", 15),
                     ("tạo bảng mẫu", 50), ("đối chiếu trạm mưa", 10), ("kiểm tra, chia phần, EDA", 5)],
                    base / STATUS)
    try:
        prog.begin("đối chiếu Kajiki")
        kajiki = kajiki_check(cfg)
        prog.step(1, 1)

        prog.begin("sinh thời điểm dự báo")
        m = cfg["mau"]
        rain = RainStore(RAW / "imerg_luoi", before=read_limit(cfg))
        provinces = load_provinces(cfg, rain.grid())
        tracks = load_tracks(IBTRACS, m["mua_bao"])
        times = forecast_times(tracks, provinces, m["ban_kinh_km"], m["gop_nhom_gio"], prog.step)
        interim.mkdir(parents=True, exist_ok=True)
        keep = ["SID", "NAME", "SEASON", "nhom", "t", "LAT", "LON", "CMA_WIND", "CMA_PRES", "km_ranh_gioi"]
        times[keep].to_csv(interim / "moc_du_bao.csv", index=False)
        pd.DataFrame({"tinh": provinces.names, "so_o": [len(c) for c in provinces.cells],
                      "tam_lat": provinces.centroid_lat.round(3), "tam_lon": provinces.centroid_lon.round(3)}
                     ).to_csv(interim / "tinh.csv", index=False)
        train = times[times.SEASON.between(*m["mua_hoc"])]
        count = lambda x: f"{x.SID.nunique()} cơn, {len(x)} mốc, {x.nhom.nunique()} nhóm"
        prog.log(f"   Cả giai đoạn: {count(times)} | mùa học: {count(train)} | {len(provinces.names)} tỉnh")
        if args.thu:
            train = pick_pilot(train, cfg)

        prog.begin("địa hình")
        land_file = next(iter(sorted((RAW / "era5land_luoi").glob("*/*.npz"))))
        terrain = province_terrain(RAW / "dem_90m", land_file, provinces, prog.step)
        terrain.to_csv(interim / "dia_hinh_tinh.csv", index=False, float_format="%.4f")

        prog.begin("tạo bảng mẫu")
        sources = (Atmosphere(DailyGrid(RAW / "era5_luoi", "era5", read_limit(cfg)), provinces),
                   SoilMoisture(DailyGrid(RAW / "era5land_luoi", "era5land", read_limit(cfg)), provinces))
        table = build_table(train, tracks, provinces, rain, cfg, prog.step, sources, terrain)
        processed.mkdir(parents=True, exist_ok=True)
        out = processed / f"bang_mau_{tag}.csv.gz"
        tmp = out.with_name(out.name + ".part")
        table.to_csv(tmp, index=False, float_format="%.4f", compression={"method": "gzip", "mtime": 0})
        tmp.replace(out)

        summary = {"bảng": out.name, "số dòng": len(table), "số cột": table.shape[1],
                   "số cơn": table.sid.nunique(), "số mốc t": len(table[["sid", "t"]].drop_duplicates()),
                   "số nhóm": table.nhom.nunique(), "số tỉnh": table.tinh.nunique(),
                   "mã băm sha256": hashlib.sha256(out.read_bytes()).hexdigest()}
        prog.begin("đối chiếu trạm mưa")
        station = quality.station_check(RAW / "ghcn_daily", rain, m["mua_hoc"], prog.step)
        prog.begin("kiểm tra, chia phần, EDA")
        if not args.thu:
            write_folds(table, cfg, base / "configs" / "gan_phan.csv", prog)
        checked = report(table, provinces, cfg, results, station, kajiki, summary)
        meta = {**summary, "ca_giai_doan": count(times), "cau_hinh": cfg,
                "kiem_tra": {c[0]: bool(c[2]) for c in checked}, "tao_luc": datetime.now().isoformat(timespec="seconds")}
        (processed / f"bang_mau_{tag}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        prog.step(1, 1)
    except BaseException as e:
        prog.write("lỗi" if not isinstance(e, KeyboardInterrupt) else "đã dừng", f"{type(e).__name__}: {e}")
        raise

    prog.log("")
    for code, what, ok, detail in checked:
        prog.log(f"  [{'đạt' if ok else 'KHÔNG ĐẠT'}] {code} {what} ({detail})")
    blocked = [c for c in checked if not c[2] and c[0] not in ("B5", "B7")]
    prog.log(f"\nBảng mẫu : {out}\nBáo cáo  : {results / 'bao_cao.md'}\nSố dòng  : {len(table):,}")
    prog.write("lỗi" if blocked else "xong", f"{len(table):,} dòng, {len(blocked)} kiểm tra chặn không đạt")
    return 1 if blocked else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--thu", action="store_true", help="chạy thử trên một số ít cơn")
    ap.add_argument("--theo-doi", action="store_true", help="xem tiến độ của lượt đang chạy")
    ap.add_argument("--config", default=str(ROOT / "configs" / "bao.yaml"))
    ap.add_argument("--ra", help="thư mục gốc để ghi kết quả (mặc định: gốc dự án)")
    args = ap.parse_args()
    if args.theo_doi:
        watch((Path(args.ra).resolve() if args.ra else ROOT) / STATUS)
        return 0
    try:
        return run(args, load_config(args.config))
    except KeyboardInterrupt:
        print("\nĐã dừng. Chạy lại lệnh để làm lại từ đầu.")
        return 130


if __name__ == "__main__":
    sys.exit(main())
