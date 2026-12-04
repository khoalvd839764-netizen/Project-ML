"""Kiểm chứng chéo lồng nhau theo nhóm bão, với các phần đã gán sẵn."""
from dataclasses import asdict, dataclass

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from .models import ProvinceFrequency, b4_logistic, lightgbm_model, lightgbm_with_freq, logistic


@dataclass(frozen=True)
class LGBMParams:
    """Cấu hình siêu tham số LightGBM băm được cho vòng dò."""

    num_leaves: int
    min_child_samples: int
    n_estimators: int

    def to_dict(self):
        return asdict(self)


def lgbm_grid(cfg):
    """Lưới LightGBM sắp theo độ đơn giản tăng dần (hòa thì chọn cấu hình đơn giản hơn)."""
    g = cfg["huan_luyen_vong2"]["lightgbm"]["luoi"]
    combos = [
        LGBMParams(nl, mcs, ne)
        for nl in g["num_leaves"]
        for mcs in g["min_child_samples"]
        for ne in g["n_estimators"]
    ]
    return tuple(sorted(combos, key=lambda p: (p.num_leaves, p.n_estimators, -p.min_child_samples)))


@dataclass
class Spec:
    """Một mô hình: tên, danh sách biến (None là tần suất theo tỉnh), lưới tham số và loại mô hình."""
    name: str
    features: list | None
    grid: tuple = (np.inf,)
    kind: str = "auto"

    def build(self, cfg, param):
        if self.kind == "b4":
            return b4_logistic(self.features, cfg, param)
        if self.kind == "lightgbm":
            return lightgbm_model(cfg, param)
        if self.kind == "lgb_freq":
            return lightgbm_with_freq(self.features, cfg, param)
        if self.features is None:
            return ProvinceFrequency(cfg["huan_luyen"]["m_tan_suat"])
        return logistic(self.features, cfg, param)

    @property
    def columns(self):
        if self.kind in ("b4", "lgb_freq"):
            return ["tinh"] + list(self.features)
        return ["tinh"] if self.features is None else self.features


def predict(spec, cfg, param, train, test):
    model = spec.build(cfg, param).fit(train[spec.columns], train[cfg["huan_luyen"]["nhan"]].astype(int))
    return model.predict_proba(test[spec.columns])[:, 1], model


def choose_c(spec, cfg, train, fold_column):
    """Vòng trong: lần lượt để ra một phần của tập học, chọn tham số có Brier gộp nhỏ nhất."""
    if len(spec.grid) == 1:
        return spec.grid[0], {}
    label = cfg["huan_luyen"]["nhan"]
    folds = train[fold_column].to_numpy()
    candidates = sorted(spec.grid) if all(isinstance(x, (int, float, np.number)) for x in spec.grid) else spec.grid
    scores = {}
    for param in candidates:
        p = np.full(len(train), np.nan)
        for f in np.unique(folds):
            p[folds == f], _ = predict(spec, cfg, param, train[folds != f], train[folds == f])
        scores[param] = float(np.mean((p - train[label].to_numpy(dtype=float)) ** 2))
    return min(scores, key=scores.get), scores


choose_param = choose_c


def nested_cv(spec, cfg, table, fold_column):
    """Dự báo ngoài phần học cho mọi dòng; kèm tham số đã chọn và Brier trên phần học của từng lượt."""
    label = cfg["huan_luyen"]["nhan"]
    folds = table[fold_column].to_numpy()
    out = np.full(len(table), np.nan)
    runs = []
    for f in np.unique(folds):
        train, test = table[folds != f], table[folds == f]
        param, inner = choose_c(spec, cfg, train, fold_column)
        out[folds == f], model = predict(spec, cfg, param, train, test)
        y = train[label].to_numpy(dtype=float)
        fitted = model.predict_proba(train[spec.columns])[:, 1]
        is_logistic = isinstance(model, Pipeline) and isinstance(model[-1], LogisticRegression)
        iterations = int(model[-1].n_iter_[0]) if is_logistic else None
        is_numeric = isinstance(param, (int, float, np.number))
        runs.append({"mo_hinh": spec.name, "cach_chia": fold_column, "phan": int(f),
                     "C": param if is_numeric else None,
                     "tham_so": param if is_numeric else str(param.to_dict()),
                     "brier_vong_trong": inner.get(param), "brier_phan_hoc": float(np.mean((fitted - y) ** 2)),
                     "so_dong_hoc": len(train), "so_vong_lap": iterations,
                     "hoi_tu": iterations is None or iterations < cfg["huan_luyen"]["max_iter"]})
    if not (np.isfinite(out).all() and (out >= 0).all() and (out <= 1).all()):
        raise ValueError(f"{spec.name}: xác suất rỗng hoặc ngoài [0; 1]")  # D4
    return out, runs


def time_split(spec, cfg, table, fold_column, last_train_season):
    """Học các mùa trước, chấm các mùa sau. Nhóm bão thuộc về mùa sớm nhất của nó."""
    season = table.groupby("nhom").mua_bao.transform("min")
    train, test = table[season <= last_train_season], table[season > last_train_season]
    param, _ = choose_c(spec, cfg, train, fold_column)
    p, _ = predict(spec, cfg, param, train, test)
    return test.index, p, param
