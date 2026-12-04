"""Danh sách ngày cần tải, dùng chung cho các script kéo dữ liệu bổ sung."""
from datetime import timedelta
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
MOC = ROOT / "data" / "interim" / "moc_du_bao.csv"
VUNG_RONG = {"lon": (100.0, 120.0), "lat": (5.0, 35.0)}  # phủ phía biển Đông và phía bắc


def moc_du_bao(mua_test=False, path=MOC):
    """Thời điểm dự báo của mùa học, hoặc của mùa test khi được yêu cầu rõ (chỉ để tải dữ liệu gốc)."""
    t = pd.read_csv(path, usecols=["SEASON", "t"], parse_dates=["t"])
    keep = t.SEASON.between(2020, 2025) if mua_test else t.SEASON.between(1998, 2019)
    return sorted(set(t.loc[keep, "t"]))


def ngay_quan_trac(times, lui_gio=12):
    """Ngày chứa t và t trừ lui_gio giờ (để tính xu hướng). Không lấy ngày nào sau t."""
    return sorted({d.date() for t in times for d in (t, t - timedelta(hours=lui_gio))})


def ngay_phat_du_bao(times, tre_gio=6, tu_nam=2000):
    """Ngày phát bản dự báo 00 UTC mới nhất đã có tại t, giả định phát hành trễ tre_gio giờ."""
    days = {(t - timedelta(hours=tre_gio)).date() for t in times}
    return sorted(d for d in days if d.year >= tu_nam)
