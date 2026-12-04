"""Hàm dùng cho vòng 3: quy tắc nhận, hiệu chỉnh xác suất sigmoid không rò rỉ và mốc mức nguy cơ."""
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from .cv import choose_c, predict


def accept_4_of_5(gains, min_better=4):
    """Nhận khi trung bình dương và dương ở ít nhất min_better/5 cách gán phần."""
    gains = list(gains)
    return bool(np.mean(gains) > 0 and sum(g > 0 for g in gains) >= min_better)


def choose_lgb2(brier_diff_low):
    """Chọn LGB2 chỉ khi khoảng tin cậy 95% của hiệu Brier (logistic - LGB2) nằm hoàn toàn trên 0."""
    return bool(brier_diff_low > 0)


def logit_probs(p, eps=1e-6):
    p = np.clip(np.asarray(p, dtype=float), eps, 1.0 - eps)
    return np.log(p / (1.0 - p))


def fit_sigmoid(p_oof, y, eps=1e-6):
    """Học phép hiệu chỉnh sigmoid trên logit của xác suất ngoài phần học."""
    x = logit_probs(p_oof, eps).reshape(-1, 1)
    return LogisticRegression(C=np.inf, max_iter=1000).fit(x, np.asarray(y, dtype=int))


def apply_sigmoid(calibrator, p, eps=1e-6):
    x = logit_probs(p, eps).reshape(-1, 1)
    return calibrator.predict_proba(x)[:, 1]


def inner_oof_predictions(spec, cfg, train, fold_column):
    """Tạo dự báo ngoài phần học trong nội bộ tập train bằng vòng trong của chính tập train."""
    folds = train[fold_column].to_numpy()
    p_inner = np.full(len(train), np.nan)
    for f in np.unique(folds):
        in_tr, in_val = train[folds != f], train[folds == f]
        param, _ = choose_c(spec, cfg, in_tr, fold_column)
        p_inner[folds == f], _ = predict(spec, cfg, param, in_tr, in_val)
    return p_inner


def nested_cv_calibrated(spec, cfg, table, fold_column, eps=1e-6):
    """Hiệu chỉnh không rò rỉ: mỗi lượt vòng ngoài học sigmoid trên OOF vòng trong của phần học."""
    label = cfg["huan_luyen"]["nhan"]
    folds = table[fold_column].to_numpy()
    raw = np.full(len(table), np.nan)
    cal = np.full(len(table), np.nan)
    for f in np.unique(folds):
        train, test = table[folds != f], table[folds == f]
        p_inner = inner_oof_predictions(spec, cfg, train, fold_column)
        sigmoid = fit_sigmoid(p_inner, train[label].to_numpy(dtype=int), eps)
        param, _ = choose_c(spec, cfg, train, fold_column)
        p_test, _ = predict(spec, cfg, param, train, test)
        raw[folds == f] = p_test
        cal[folds == f] = apply_sigmoid(sigmoid, p_test, eps)
    for arr, name in ((raw, "gốc"), (cal, "hiệu chỉnh")):
        if not (np.isfinite(arr).all() and (arr >= 0).all() and (arr <= 1).all()):
            raise ValueError(f"{spec.name} ({name}): xác suất rỗng hoặc ngoài [0; 1]")
    return raw, cal


def reliability_table(y, p, n_bins=10):
    """Bảng độ tin cậy chia theo n_bins khoảng đều trên [0, 1]."""
    y = np.asarray(y, dtype=float)
    p = np.asarray(p, dtype=float)
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    rows = []
    for i in range(n_bins):
        lo, hi = edges[i], edges[i + 1]
        mask = (p >= lo) & (p <= hi if i == n_bins - 1 else p < hi)
        n = int(mask.sum())
        rows.append({
            "nhom_xac_suat": f"[{lo:.1f}; {hi:.1f}{']' if i == n_bins - 1 else ')'}",
            "so_dong": n,
            "so_su_kien": int(y[mask].sum()) if n else 0,
            "du_bao_tb": float(p[mask].mean()) if n else np.nan,
            "thuc_te_tb": float(y[mask].mean()) if n else np.nan,
        })
    return pd.DataFrame(rows)


def find_risk_thresholds(y, p, cfg_moc):
    """Tìm 3 mốc mức nguy cơ trên lưới bước cfg_moc['buoc'] theo quy tắc đặt trước."""
    y = np.asarray(y, dtype=int)
    p = np.asarray(p, dtype=float)
    step = float(cfg_moc["buoc"])
    grid = np.round(np.arange(0.0, 1.0, step), 2)
    total_events = int(y.sum())

    def stats_at(t):
        mask = p >= t
        n = int(mask.sum())
        ev = int(y[mask].sum()) if n else 0
        return {
            "moc": float(t),
            "so_dong": n,
            "ty_le_su_kien_that": float(y[mask].mean()) if n else np.nan,
            "phan_su_kien_bat_duoc": float(ev / total_events) if total_events else np.nan,
        }

    tb_min_recall = float(cfg_moc["trung_binh"]["bat_it_nhat"])
    cao_min_recall = float(cfg_moc["cao"]["bat_it_nhat"])
    rc_min_prec = float(cfg_moc["rat_cao"]["canh_bao_dung_it_nhat"])
    rc_min_rows = int(cfg_moc["rat_cao"]["so_dong_it_nhat"])

    t_tb = None
    if total_events > 0:
        valid_tb = [t for t in grid if y[p >= t].sum() / total_events >= tb_min_recall]
        if valid_tb:
            t_tb = float(max(valid_tb))

    t_cao = None
    if total_events > 0:
        valid_cao = [t for t in grid if y[p >= t].sum() / total_events >= cao_min_recall]
        if valid_cao:
            t_cao = float(max(valid_cao))

    t_rc = None
    valid_rc = [t for t in grid if (p >= t).sum() >= rc_min_rows and y[p >= t].mean() >= rc_min_prec]
    if valid_rc:
        t_rc = float(min(valid_rc))

    increasing = (t_tb is not None and t_cao is not None and t_rc is not None and t_tb < t_cao < t_rc)
    details = {}
    for name, val in (("trung_binh", t_tb), ("cao", t_cao), ("rat_cao", t_rc)):
        details[name] = stats_at(val) if val is not None else {
            "moc": None, "so_dong": 0, "ty_le_su_kien_that": np.nan, "phan_su_kien_bat_duoc": np.nan
        }
    return {
        "trung_binh": t_tb,
        "cao": t_cao,
        "rat_cao": t_rc,
        "thoa_tang_dan": bool(increasing),
        "chi_tiet": details,
    }
