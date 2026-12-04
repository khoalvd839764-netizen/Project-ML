"""Kiểm thử phần chọn ngày và đọc mục lục của các script kéo dữ liệu bổ sung. Không dùng mạng."""
import sys
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "cao_du_lieu"))

from fetch_cds_tren_cao import cong_viec, thang_da_co, theo_thang, yeu_cau  # noqa: E402
from fetch_gefs_du_bao import byte_cuoi  # noqa: E402
from ngay_tai import moc_du_bao, ngay_phat_du_bao, ngay_quan_trac  # noqa: E402


def test_season_split(tmp_path):
    path = tmp_path / "m.csv"
    path.write_text("SEASON,t\n2019,2019-09-01 00:00:00\n2020,2020-09-01 00:00:00\n")
    assert moc_du_bao(False, path)[0].year == 2019 and len(moc_du_bao(False, path)) == 1
    assert moc_du_bao(True, path)[0].year == 2020


def test_observation_days_never_after_t():
    assert ngay_quan_trac([datetime(2000, 9, 10, 6)]) == [date(2000, 9, 9), date(2000, 9, 10)]


def test_forecast_run_is_available_at_t():
    assert ngay_phat_du_bao([datetime(2001, 9, 10, 0)]) == [date(2001, 9, 9)]
    assert ngay_phat_du_bao([datetime(2001, 9, 10, 6)]) == [date(2001, 9, 10)]
    assert ngay_phat_du_bao([datetime(1999, 9, 10, 6)]) == []


def test_idx_cut_after_48_hours():
    idx = ("1:0:d=x:APCP:surface:0-3 hour acc fcst:c\n2:100:d=x:APCP:surface:42-48 hour acc fcst:c\n"
           "3:250:d=x:APCP:surface:48-51 hour acc fcst:c\n")
    assert byte_cuoi(idx) == 250
    assert byte_cuoi("1:0:d=x:APCP:surface:0-3 hour acc fcst:c\n") is None


def test_cds_request_by_month():
    days = [date(2000, 8, 31), date(2000, 9, 1), date(2000, 9, 2)]
    assert [k for k, _ in theo_thang(days)] == [(2000, 8), (2000, 9)]
    r = yeu_cau(2000, days[1:])
    assert r["day"] == ["01", "02"] and r["area"] == [35.0, 100.0, 5.0, 120.0]


def test_group_by_year_skips_downloaded_months(tmp_path):
    days = [date(2000, 8, 31), date(2000, 9, 1), date(2000, 10, 2), date(2001, 9, 3)]
    jobs = cong_viec(days, {(2000, 8)}, gop_nam=True)
    assert [(y, n) for y, n, _ in jobs] == [(2000, "era5_tren_cao_2000_09-10_gop.nc"),
                                            (2001, "era5_tren_cao_2001_09_gop.nc")]
    r = yeu_cau(2000, jobs[0][2])
    assert r["month"] == ["09", "10"] and r["day"] == ["01", "02"]
    (tmp_path / "2000").mkdir()
    for _, name, _ in jobs[:1]:
        (tmp_path / "2000" / name).write_bytes(b"x")
    (tmp_path / "2000" / "era5_tren_cao_200008.nc").write_bytes(b"x")
    (tmp_path / "2000" / "era5_tren_cao_200011.nc.part").write_bytes(b"x")
    assert thang_da_co(tmp_path) == {(2000, 8), (2000, 9), (2000, 10)}
    assert len(cong_viec(days, thang_da_co(tmp_path))) == 1
