"""Nạp bảng mẫu mùa học và tạo biến suy ra. Biến suy ra chỉ tính trong từng dòng, không học từ dữ liệu."""
import numpy as np
import pandas as pd


def derive(table):
    t = table.copy()
    t["log_kc_tinh_gan"] = np.log1p(t.kc_tinh_gan_km)
    t["log_mua_truoc24_tb"] = np.log1p(t.mua_truoc24_tb)
    t["log_mua_truoc24_max"] = np.log1p(t.mua_truoc24_max)
    if "mua_truoc6_tb" in t.columns:
        t["log_mua_truoc6_tb"] = np.log1p(t.mua_truoc6_tb)
    if "mua_truoc6_max" in t.columns:
        t["log_mua_truoc6_max"] = np.log1p(t.mua_truoc6_max)
    angle = 2 * np.pi * t.thang / 12
    t["thang_sin"], t["thang_cos"] = np.sin(angle), np.cos(angle)
    t["thieu_huong"] = t.huong_sin.isna().astype(int)
    t["thieu_gio_doi"] = t.gio_doi_6h_kt.isna().astype(int)
    return t


def check_training_only(table, cfg):
    """C5: từ chối bảng có dòng ngoài mùa học."""
    first, last = cfg["mau"]["mua_hoc"]
    outside = ~table.mua_bao.between(first, last)
    if outside.any():
        raise PermissionError(f"Bảng có {int(outside.sum())} dòng ngoài mùa học {first}–{last}")


def load_training(table_path, folds_path, cfg):
    """Bảng mẫu đã ghép tệp gán phần, bỏ dòng thiếu nhãn."""
    table = pd.read_csv(table_path, parse_dates=["t"])
    check_training_only(table, cfg)
    label = cfg["huan_luyen"]["nhan"]
    table = table[table[label].notna()]
    folds = pd.read_csv(folds_path)
    if folds.nhom.duplicated().any():
        raise ValueError("Tệp gán phần có nhóm lặp")
    missing = set(table.nhom) - set(folds.nhom)
    if missing:
        raise ValueError(f"{len(missing)} nhóm bão chưa được gán phần")
    return derive(table).merge(folds, on="nhom", how="left", validate="many_to_one").reset_index(drop=True)


def subset_for_trial(table, cfg):
    """Tập con để chạy thử: vài nhóm có và không có sự kiện từ mỗi phần của cách chia chính."""
    h = cfg["huan_luyen"]
    n = h["chay_thu"]["nhom_moi_loai_moi_phan"]
    groups = table.groupby("nhom").agg(fold=(h["cach_chia_chinh"], "first"), event=(h["nhan"], "max"))
    keep = []
    for _, part in groups.groupby(["fold", "event"]):
        # Lấy rải đều theo mã nhóm (tăng theo thời gian) để tập con có cả mùa sớm và mùa muộn
        pick = np.unique(np.linspace(0, len(part) - 1, min(n, len(part))).round().astype(int))
        keep.extend(part.index[pick])
    return table[table.nhom.isin(keep)].reset_index(drop=True)
