"""Quỹ đạo bão: sinh thời điểm dự báo t, gộp nhóm, đặc trưng bão tại t."""
from datetime import timedelta

import numpy as np
import pandas as pd

from .geo import bearing_deg, distance_km

COLUMNS = ["SID", "SEASON", "NAME", "ISO_TIME", "LAT", "LON", "TRACK_TYPE", "CMA_WIND", "CMA_PRES"]


def load_tracks(path, seasons):
    """Quỹ đạo IBTrACS của các mùa cần dùng, bỏ nhánh phụ."""
    d = pd.read_csv(path, skiprows=[1], usecols=COLUMNS, low_memory=False,
                    keep_default_na=False, na_values=["", " "])
    d = d[d.SEASON.between(*seasons) & ~d.TRACK_TYPE.str.contains("spur")
          & d.LAT.between(0, 35) & d.LON.between(90, 135)].copy()
    d["t"] = pd.to_datetime(d.ISO_TIME)
    return d.sort_values(["SID", "t"]).reset_index(drop=True)


def assign_groups(times, gap_hours):
    """Mã nhóm cho từng cơn: các cơn có thời điểm dự báo cách nhau không quá gap_hours chung nhóm."""
    span = times.groupby("SID").t.agg(["min", "max"]).sort_values("min")
    groups, group, end = {}, 0, None
    for sid, row in span.iterrows():
        if end is None or row["min"] - end > timedelta(hours=gap_hours):
            group, end = group + 1, row["max"]
        else:
            end = max(end, row["max"])
        groups[sid] = group
    return groups


def forecast_times(tracks, provinces, radius_km, gap_hours, step=None):
    """Mốc 6 giờ có tâm bão cách đất liền Việt Nam dưới radius_km, kèm mã nhóm."""
    synoptic = tracks[(tracks.t.dt.hour % 6 == 0) & (tracks.t.dt.minute == 0)]
    km = []
    for i, (lat, lon) in enumerate(zip(synoptic.LAT, synoptic.LON)):
        km.append(provinces.distance_to_vertices(lat, lon))
        if step and (i % 200 == 0 or i + 1 == len(synoptic)):
            step(i + 1, len(synoptic))
    out = synoptic.assign(km_ranh_gioi=km)
    out = out[out.km_ranh_gioi < radius_km].copy()
    out["nhom"] = out.SID.map(assign_groups(out, gap_hours))
    return out.reset_index(drop=True)


def storm_features(tracks_by_sid, row, first_in_zone, provinces):
    """Đặc trưng bão tại t. Chỉ dùng điểm quỹ đạo tại hoặc trước t."""
    track = tracks_by_sid[row.SID]
    past = track[track.t <= row.t]
    before = past[past.t == row.t - timedelta(hours=6)]
    speed = direction = wind_change = np.nan
    if len(before):
        b = before.iloc[-1]
        moved = float(distance_km(b.LAT, b.LON, row.LAT, row.LON))
        speed = moved / 6
        if moved > 0:
            direction = float(bearing_deg(b.LAT, b.LON, row.LAT, row.LON))
        wind_change = row.CMA_WIND - b.CMA_WIND
    on_land = provinces.contains_point(row.LAT, row.LON)
    return {
        "bao_lat": row.LAT,
        "bao_lon": row.LON,
        "cma_gio_kt": row.CMA_WIND,
        "cma_khi_ap_mb": row.CMA_PRES,
        "thieu_cma": int(pd.isna(row.CMA_WIND)),
        "toc_do_kmh": speed,
        "huong_do": direction,
        "huong_sin": np.sin(np.radians(direction)),
        "huong_cos": np.cos(np.radians(direction)),
        "gio_doi_6h_kt": wind_change,
        "gio_trong_vung": (row.t - first_in_zone).total_seconds() / 3600,
        "kc_dat_lien_km": 0.0 if on_land else row.km_ranh_gioi,
        "thang": row.t.month,
    }


def relation_features(provinces, lat, lon, direction):
    """Quan hệ giữa tâm bão và từng tỉnh."""
    azimuth = bearing_deg(lat, lon, provinces.centroid_lat, provinces.centroid_lon)
    relative = np.radians(azimuth - direction)
    return {
        "kc_tinh_gan_km": provinces.distance_to_cells(lat, lon),
        "kc_tam_tinh_km": distance_km(lat, lon, provinces.centroid_lat, provinces.centroid_lon),
        "tinh_phuong_vi_sin": np.sin(np.radians(azimuth)),
        "tinh_phuong_vi_cos": np.cos(np.radians(azimuth)),
        "tinh_so_huong_di_sin": np.sin(relative),
        "tinh_so_huong_di_cos": np.cos(relative),
    }
