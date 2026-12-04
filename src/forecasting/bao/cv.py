"""Kiểm chứng chéo lồng nhau theo nhóm bão, với các phần đã gán sẵn."""
from dataclasses import dataclass

import numpy as np

from .models import ProvinceFrequency, logistic


@dataclass
class Spec:
    """Một mô hình: tên, danh sách biến (None là tần suất theo tỉnh) và các giá trị C để dò."""
    name: str
    features: list | None
    grid: tuple = (np.inf,)

    def build(self, cfg, C):
        if self.features is None:
            return ProvinceFrequency(cfg["huan_luyen"]["m_tan_suat"])
        return logistic(self.features, cfg, C)

    @property
    def columns(self):
        return ["tinh"] if self.features is None else self.features


def predict(spec, cfg, C, train, test):
    model = spec.build(cfg, C).fit(train[spec.columns], train[cfg["huan_luyen"]["nhan"]].astype(int))
    return model.predict_proba(test[spec.columns])[:, 1], model


def choose_c(spec, cfg, train, fold_column):
    """Vòng trong: lần lượt để ra một phần của tập học, chọn C có Brier gộp nhỏ nhất (hòa thì C nhỏ)."""
    if len(spec.grid) == 1:
        return spec.grid[0], {}
    label = cfg["huan_luyen"]["nhan"]
    folds = train[fold_column].to_numpy()
    scores = {}
    for C in sorted(spec.grid):
        p = np.full(len(train), np.nan)
        for f in np.unique(folds):
            p[folds == f], _ = predict(spec, cfg, C, train[folds != f], train[folds == f])
        scores[C] = float(np.mean((p - train[label].to_numpy(dtype=float)) ** 2))
    return min(scores, key=scores.get), scores


def nested_cv(spec, cfg, table, fold_column):
    """Dự báo ngoài phần học cho mọi dòng; kèm C đã chọn và Brier trên phần học của từng lượt."""
    label = cfg["huan_luyen"]["nhan"]
    folds = table[fold_column].to_numpy()
    out = np.full(len(table), np.nan)
    runs = []
    for f in np.unique(folds):
        train, test = table[folds != f], table[folds == f]
        C, inner = choose_c(spec, cfg, train, fold_column)
        out[folds == f], model = predict(spec, cfg, C, train, test)
        y = train[label].to_numpy(dtype=float)
        fitted = model.predict_proba(train[spec.columns])[:, 1]
        iterations = None if spec.features is None else int(model[-1].n_iter_[0])
        runs.append({"mo_hinh": spec.name, "cach_chia": fold_column, "phan": int(f), "C": C,
                     "brier_vong_trong": inner.get(C), "brier_phan_hoc": float(np.mean((fitted - y) ** 2)),
                     "so_dong_hoc": len(train), "so_vong_lap": iterations,
                     "hoi_tu": iterations is None or iterations < cfg["huan_luyen"]["max_iter"]})
    if not (np.isfinite(out).all() and (out >= 0).all() and (out <= 1).all()):
        raise ValueError(f"{spec.name}: xác suất rỗng hoặc ngoài [0; 1]")  # D4
    return out, runs


def time_split(spec, cfg, table, fold_column, last_train_season):
    """Học các mùa trước, chấm các mùa sau. Nhóm bão thuộc về mùa sớm nhất của nó."""
    season = table.groupby("nhom").mua_bao.transform("min")
    train, test = table[season <= last_train_season], table[season > last_train_season]
    C, _ = choose_c(spec, cfg, train, fold_column)
    p, _ = predict(spec, cfg, C, train, test)
    return test.index, p, C
