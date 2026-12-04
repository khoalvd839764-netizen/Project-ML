"""Kiểm tra chất lượng bảng mẫu và khảo sát dữ liệu (EDA) trên phần học."""
from datetime import timedelta

import numpy as np
import pandas as pd

from .table import KEYS, label_columns, past_columns


# Lược đồ bảng mẫu (B1): cột -> (đơn vị, nhỏ nhất, lớn nhất). None là không xét khoảng.
SCHEMA = {
    "sid": ("mã", None, None), "ten": ("chữ", None, None), "mua_bao": ("năm", 1998, 2025),
    "nhom": ("mã", 1, 10000), "t": ("UTC", None, None), "tinh": ("chữ", None, None),
    "bao_lat": ("độ", 0, 35), "bao_lon": ("độ", 90, 135), "cma_gio_kt": ("kt", 0, 200),
    "cma_khi_ap_mb": ("mb", 850, 1050), "thieu_cma": ("0/1", 0, 1), "toc_do_kmh": ("km/h", 0, 150),
    "huong_do": ("độ", 0, 360), "huong_sin": ("", -1, 1), "huong_cos": ("", -1, 1),
    "gio_doi_6h_kt": ("kt", -100, 100), "gio_trong_vung": ("giờ", 0, 1000),
    "kc_dat_lien_km": ("km", 0, 500), "thang": ("tháng", 1, 12),
    "kc_tinh_gan_km": ("km", 0, 3000), "kc_tam_tinh_km": ("km", 0, 3000),
    "tinh_phuong_vi_sin": ("", -1, 1), "tinh_phuong_vi_cos": ("", -1, 1),
    "tinh_so_huong_di_sin": ("", -1, 1), "tinh_so_huong_di_cos": ("", -1, 1),
    **{f"mua_truoc24_{s}": ("mm", 0, 3000) for s in ("tb", "p90", "max")},
    **{f"mua_{w}h_{s}": ("mm", 0, 6000) for w in (24, 48, 72) for s in ("tb", "p90", "max")},
    "nhan_tb_24h": ("0/1", 0, 1), "nhan_p90_24h": ("0/1", 0, 1),
    "kq_diem_suong_c": ("°C", -30, 35), "kq_khi_ap_hpa": ("hPa", 900, 1060),
    "kq_gio_u_ms": ("m/s", -80, 80), "kq_gio_v_ms": ("m/s", -80, 80), "kq_gio_tb_kmh": ("km/h", 0, 250),
    **{f"dat_am_lop{k}": ("m³/m³", 0, 1) for k in (1, 2, 3, 4)},
    "dh_cao_tb_m": ("m", -200, 3200), "dh_cao_max_m": ("m", -200, 3200), "dh_do_doc_tb_do": ("độ", 0, 60),
    "dh_ty_le_tren_500m": ("tỷ lệ", 0, 1), "kc_bo_tb_km": ("km", 0, 1000), "kc_bo_min_km": ("km", 0, 1000),
}


def schema_problems(table):
    unknown = [c for c in table.columns if c not in SCHEMA]
    out = []
    for c in table.columns:
        _, low, high = SCHEMA.get(c, (None, None, None))
        if low is not None:
            v = table[c].dropna().astype(float)
            n = int(((v < low - 1e-6) | (v > high + 1e-6)).sum())
            if n:
                out.append(f"{c}: {n} giá trị ngoài [{low}; {high}]")
    return [f"cột lạ: {c}" for c in unknown] + out


def checks(table, provinces, cfg):
    """Danh sách (mã, mô tả, đạt hay không, chi tiết). Mã theo docs/06_quy_trinh/tieu_chi_chay.md."""
    label, q = cfg["nhan"], cfg["nhan"]["phan_vi_phu"]
    rain_cols = past_columns(q) + [c for w in label["cua_so_gio"] for c in label_columns(w, q)]
    dup = int(table.duplicated(KEYS).sum()) + int(table[KEYS].isna().any(axis=1).sum())
    per_time = table.groupby(["sid", "t"]).size()
    negative = int((table[rain_cols] < 0).sum().sum() + (table[["kc_dat_lien_km", "kc_tinh_gan_km"]] < 0).sum().sum())
    broken = 0
    windows = label["cua_so_gio"]
    for short, long in zip(windows, windows[1:]):
        for a, b in zip(label_columns(short, q), label_columns(long, q)):
            broken += int((table[a] > table[b] + 1e-6).sum())
    seasons = cfg["mau"]["mua_hoc"]
    outside = int((~table.mua_bao.between(*seasons)).sum())
    heavy = int((table[f"mua_{windows[0]}h_tb"] > 1000).sum())
    missing_labels = int(table[label_columns(windows[0], q)].isna().any(axis=1).sum())
    problems = schema_problems(table)
    sparse = [f"{c} {100 * v:.1f}%" for c, v in table.isna().mean().items() if v > 0.2]
    return [
        ("B1", "Mọi cột có lược đồ và nằm trong khoảng hợp lệ", not problems, "; ".join(problems[:5]) or "0 lỗi"),
        ("B7", "Không cột nào thiếu trên 20% (cờ)", not sparse, "; ".join(sparse) or "0 cột"),
        ("B2", "Khóa (sid, t, tỉnh) không trùng, không thiếu", dup == 0, f"{dup} dòng lỗi"),
        ("B3", f"Mỗi (sid, t) đủ {len(provinces.names)} tỉnh", bool((per_time == len(provinces.names)).all()),
         f"{int((per_time != len(provinces.names)).sum())} thời điểm lỗi"),
        ("B4", "Mưa và khoảng cách không âm", negative == 0, f"{negative} giá trị âm"),
        ("B5", "Mưa trung bình tỉnh 24 giờ không quá 1.000 mm (cờ)", heavy == 0, f"{heavy} dòng cần xem"),
        ("B6", "Cửa sổ nhãn 24 giờ đủ ảnh", missing_labels == 0, f"{missing_labels} dòng thiếu nhãn"),
        ("NH", "Mưa cửa sổ dài không nhỏ hơn cửa sổ ngắn", broken == 0, f"{broken} giá trị sai"),
        ("C5", f"Chỉ có mùa {seasons[0]}–{seasons[1]}", outside == 0, f"{outside} dòng ngoài phạm vi"),
    ]


def events(table, cfg):
    """Số dòng, nhóm bão có sự kiện theo cách lấy mưa, cửa sổ và ngưỡng, kèm mức theo mục E."""
    q = cfg["nhan"]["phan_vi_phu"]
    rows = []
    for w in cfg["nhan"]["cua_so_gio"]:
        for method, col in zip(("trung bình", f"phân vị {q}", "ô lớn nhất"), label_columns(w, q)):
            for threshold in (50, 100, 200, 400):
                e = table[table[col] > threshold]
                n, g = len(e), e.nhom.nunique()
                level = "kết luận" if n >= 200 and g >= 20 else "chỉ mô tả" if n < 100 or g < 10 else "kèm cảnh báo"
                rows.append({"cua_so_gio": w, "cach_lay": method, "nguong_mm": threshold, "dong": n,
                             "ty_le_phan_tram": round(100 * n / table[col].notna().sum(), 2),
                             "nhom_bao": g, "con_bao": e.sid.nunique(), "tinh": e.tinh.nunique(), "muc_E": level})
    return pd.DataFrame(rows)


def breakdown(table, cfg, key):
    """Tỷ lệ sự kiện của nhãn chính theo một cách chia nhóm."""
    w = cfg["nhan"]["cua_so_gio"][0]
    y = table[f"nhan_tb_{w}h"].astype("float")
    g = table.assign(y=y, nhom_su_kien=table.nhom.where(y == 1)).groupby(key, observed=True)
    out = g.agg(dong=("y", "size"), su_kien=("y", "sum"), nhom_bao=("nhom", "nunique"),
                nhom_co_su_kien=("nhom_su_kien", "nunique"))
    out["su_kien"] = out.su_kien.astype(int)
    out["ty_le_phan_tram"] = (100 * out.su_kien / out.dong).round(2)
    return out.reset_index()


def missing(table):
    share = (100 * table.isna().mean()).round(2)
    num = table.select_dtypes("number")
    return pd.DataFrame({"cot": table.columns, "thieu_phan_tram": share.values,
                         "nho_nhat": [num[c].min() if c in num else "" for c in table.columns],
                         "lon_nhat": [num[c].max() if c in num else "" for c in table.columns]})


def station_check(ghcn_dir, rain, seasons, step=None):
    """So mưa ngày của trạm GHCN với ô IMERG chứa trạm; ngày trạm D = 24 giờ kết thúc 12 UTC ngày D."""
    stations = {}
    for line in (ghcn_dir / "ghcnd-stations.txt").read_text().splitlines():
        if line.startswith("VM"):
            stations[line.split()[0]] = float(line[12:20]), float(line[21:30])
    frames = []
    for sid in stations:
        p = ghcn_dir / f"{sid}.csv.gz"
        if p.exists():
            d = pd.read_csv(p, header=None, usecols=[0, 1, 2, 3, 5], names=["tram", "ngay", "yeu_to", "gia_tri", "co"],
                            dtype={"ngay": str}, low_memory=False)
            d = d[(d.yeu_to == "PRCP") & d.ngay.str[:4].between(str(seasons[0]), str(seasons[1]))
                  & d.co.isna() & (d.gia_tri >= 0)]
            frames.append(d.assign(mm=d.gia_tri / 10))
    obs = pd.concat(frames)
    lat, lon = rain.grid()
    ids = [s for s in obs.tram.unique() if lat.min() < stations[s][0] < lat.max()
           and lon.min() < stations[s][1] < lon.max()]
    iy = [np.abs(lat - stations[s][0]).argmin() for s in ids]
    ix = [np.abs(lon - stations[s][1]).argmin() for s in ids]
    days = sorted(pd.to_datetime(p.stem[-8:]) for p in rain.root.glob("*/*.npz")
                  if seasons[0] <= int(p.stem[-8:-4]) <= seasons[1])
    have, rows = set(days), []
    for i, day in enumerate(days):
        if day - timedelta(days=1) in have:
            grid = rain.window((day - timedelta(hours=12)).to_pydatetime(), 24)
            if grid is not None:
                rows += [(s, f"{day:%Y%m%d}", v) for s, v in zip(ids, grid[iy, ix])]
        if step:
            step(i + 1, len(days))
    pairs = obs.merge(pd.DataFrame(rows, columns=["tram", "ngay", "imerg"]), on=["tram", "ngay"])
    out = {"so_cap": len(pairs), "so_tram": pairs.tram.nunique(),
           "tuong_quan": round(pairs.mm.corr(pairs.imerg), 3),
           "tb_tram_mm": round(pairs.mm.mean(), 2), "tb_imerg_mm": round(pairs.imerg.mean(), 2)}
    for th in (50, 100):
        a, b = pairs.mm > th, pairs.imerg > th
        out.update({f"tram_tren_{th}": int(a.sum()), f"imerg_tren_{th}": int(b.sum()),
                    f"ca_hai_tren_{th}": int((a & b).sum())})
    return out
