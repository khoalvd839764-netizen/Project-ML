"""Bảng mẫu (cơn bão, thời điểm dự báo t, tỉnh): đặc trưng tại t và nhãn sau t."""
from datetime import timedelta

import numpy as np
import pandas as pd

from .storms import relation_features, storm_features

KEYS = ["sid", "t", "tinh"]


def past_columns(percentile):
    return ["mua_truoc24_tb", f"mua_truoc24_p{percentile}", "mua_truoc24_max"]


def label_columns(window, percentile):
    return [f"mua_{window}h_tb", f"mua_{window}h_p{percentile}", f"mua_{window}h_max"]


def build_rows(row, tracks_by_sid, first_in_zone, provinces, rain, cfg, sources=(), static=None):
    """Các dòng của một (cơn bão, t): mỗi tỉnh một dòng."""
    label = cfg["nhan"]
    q, t = label["phan_vi_phu"], row.t.to_pydatetime()
    n = len(provinces.names)
    storm = storm_features(tracks_by_sid, row, first_in_zone, provinces)
    data = {"sid": row.SID, "ten": row.NAME, "mua_bao": row.SEASON, "nhom": row.nhom,
            "t": row.t, "tinh": provinces.names, **storm,
            **relation_features(provinces, row.LAT, row.LON, storm["huong_do"])}

    def aggregate(columns, start, hours):
        grid = rain.window(start, hours)
        values = np.full((n, 3), np.nan) if grid is None else provinces.stats(grid, q)
        for j, name in enumerate(columns):
            data[name] = values[:, j]

    # Đặc trưng: chỉ các giờ trước t
    aggregate(past_columns(q), t - timedelta(hours=24), 24)
    # Nhãn: các giờ từ t trở đi
    for w in label["cua_so_gio"]:
        aggregate(label_columns(w, q), t, w)

    # Đặc trưng đợt 2: khí quyển tại t, đất trước t, địa hình cố định theo tỉnh
    for source in sources:
        data.update(source.features(t))
    if static is not None:
        data.update({c: static[c].to_numpy() for c in static.columns if c != "tinh"})

    frame = pd.DataFrame(data)
    first = label["cua_so_gio"][0]
    for source, target in ((f"mua_{first}h_tb", f"nhan_tb_{first}h"),
                           (f"mua_{first}h_p{q}", f"nhan_p{q}_{first}h")):
        frame[target] = (frame[source] > label["nguong_mm"]).astype("Int8").where(frame[source].notna())
    return frame


def build_table(times, tracks, provinces, rain, cfg, step=None, sources=(), static=None):
    if static is not None and list(static.tinh) != list(provinces.names):
        raise ValueError("Bảng địa hình không cùng thứ tự tỉnh")
    tracks_by_sid = {sid: g for sid, g in tracks[tracks.SID.isin(times.SID)].groupby("SID")}
    first = times.groupby("SID").t.min()
    times = times.sort_values(["t", "SID"]).reset_index(drop=True)
    frames = []
    for i, row in enumerate(times.itertuples()):
        frames.append(build_rows(row, tracks_by_sid, first[row.SID], provinces, rain, cfg, sources, static))
        if step:
            step(i + 1, len(times), f"{row.NAME} {row.t:%Y-%m-%d %Hh}")
    table = pd.concat(frames, ignore_index=True)
    return table.sort_values(["sid", "t", "tinh"]).reset_index(drop=True)
