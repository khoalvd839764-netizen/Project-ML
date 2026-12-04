"""Brier, Brier skill score, PR-AUC và khoảng tin cậy lấy mẫu lại theo nhóm bão."""
import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score


def brier(y, p):
    return float(np.mean((np.asarray(p, dtype=float) - np.asarray(y, dtype=float)) ** 2))


def skill(y, p, reference):
    """1 − Brier mô hình / Brier mốc so sánh; dương là tốt hơn mốc."""
    return 1 - brier(y, p) / brier(y, reference)


def event_level(y, groups):
    """Mức đủ sự kiện, mục E của docs/06_quy_trinh/tieu_chi_chay.md."""
    y = np.asarray(y)
    rows, n = int(y.sum()), len(np.unique(np.asarray(groups)[y == 1]))
    level = "kết luận" if rows >= 200 and n >= 20 else "chỉ mô tả" if rows < 100 or n < 10 else "kèm cảnh báo"
    return rows, n, level


def group_draws(groups, n_boot, seed):
    """Chỉ số nhóm của từng dòng và số lần mỗi nhóm được bốc trong từng lần lấy lại.

    Dùng cùng một ma trận cho mọi mô hình trên cùng các dòng nên so sánh là so cặp.
    """
    names, index = np.unique(np.asarray(groups), return_inverse=True)
    rng = np.random.default_rng(seed)
    draws = rng.integers(len(names), size=(n_boot, len(names)))
    counts = np.stack([np.bincount(d, minlength=len(names)) for d in draws])
    return index, counts


def interval(values):
    low, high = np.nanpercentile(values, [2.5, 97.5])
    return float(low), float(high)


def bootstrap_brier(y, p, index, counts):
    """Brier của từng lần lấy lại, tính qua tổng bình phương sai số theo nhóm."""
    se = (np.asarray(p, dtype=float) - np.asarray(y, dtype=float)) ** 2
    per_group = np.bincount(index, weights=se, minlength=counts.shape[1])
    size = np.bincount(index, minlength=counts.shape[1])
    return (counts @ per_group) / (counts @ size)


def bootstrap_pr_auc(y, p, index, counts):
    y = np.asarray(y, dtype=int)
    out = np.full(len(counts), np.nan)
    for i, c in enumerate(counts):
        w = c[index]
        keep = w > 0
        if y[keep].any():
            out[i] = average_precision_score(y[keep], p[keep], sample_weight=w[keep])
    return out


def compare(y, p, reference, index, counts):
    """BSS của p so với reference kèm khoảng tin cậy 95%, và hiệu Brier (mốc trừ mô hình)."""
    a, b = bootstrap_brier(y, p, index, counts), bootstrap_brier(y, reference, index, counts)
    low, high = interval(1 - a / b)
    d_low, d_high = interval(b - a)
    return {"bss": skill(y, p, reference), "bss_thap": low, "bss_cao": high,
            "hieu_brier": brier(y, reference) - brier(y, p), "hieu_brier_thap": d_low, "hieu_brier_cao": d_high}


def describe(y, p, groups, index, counts):
    y, p = np.asarray(y, dtype=int), np.asarray(p, dtype=float)
    rows, n, level = event_level(y, groups)
    out = {"dong": len(y), "su_kien": rows, "nhom": len(np.unique(groups)), "nhom_co_su_kien": n,
           "muc_E": level, "ty_le": float(y.mean()), "brier": brier(y, p)}
    if 0 < rows < len(y):
        low, high = interval(bootstrap_pr_auc(y, p, index, counts))
        out.update(pr_auc=float(average_precision_score(y, p)), pr_auc_thap=low, pr_auc_cao=high,
                   roc_auc=float(roc_auc_score(y, p)))
    return out
