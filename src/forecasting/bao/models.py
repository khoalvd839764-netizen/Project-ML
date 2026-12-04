"""Baseline và logistic regression. Điền thiếu và chuẩn hóa nằm trong pipeline nên chỉ học trên phần học."""
import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


class ProvinceFrequency(ClassifierMixin, BaseEstimator):
    """Tần suất sự kiện theo tỉnh, kéo về tỷ lệ chung: (k + m·p0) / (n + m)."""

    def __init__(self, m=100):
        self.m = m

    def fit(self, X, y):
        y = np.asarray(y, dtype=float)
        self.classes_ = np.array([0, 1])
        self.base_ = y.mean()
        stats = X[["tinh"]].assign(y=y).groupby("tinh").y.agg(["sum", "size"])
        self.rates_ = ((stats["sum"] + self.m * self.base_) / (stats["size"] + self.m)).to_dict()
        return self

    def predict_proba(self, X):
        p = X.tinh.map(self.rates_).fillna(self.base_).to_numpy(dtype=float)
        return np.column_stack([1 - p, p])


def logistic(features, cfg, C):
    """Pipeline logistic regression (L2). C = inf nghĩa là không phạt, dùng cho baseline."""
    h = cfg["huan_luyen"]
    median = [c for c in features if c in h["dien_trung_vi"]]
    zero = [c for c in features if c in h["dien_khong"]]
    rest = [c for c in features if c not in median + zero]
    steps = [("trung_vi", SimpleImputer(strategy="median"), median),
             ("khong", SimpleImputer(strategy="constant", fill_value=0.0), zero),
             # Cột còn lại không được thiếu: để nguyên, thiếu thì LogisticRegression báo lỗi
             ("giu", "passthrough", rest)]
    return Pipeline([
        ("dien", ColumnTransformer([s for s in steps if s[2]], remainder="drop")),
        ("chuan_hoa", StandardScaler()),
        ("mo_hinh", LogisticRegression(C=C, max_iter=h["max_iter"])),
    ])
