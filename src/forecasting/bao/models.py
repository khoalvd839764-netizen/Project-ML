"""Baseline, logistic regression và LightGBM. Các bước học từ dữ liệu đều nằm trong pipeline hoặc từng lượt."""
import numpy as np
from lightgbm import LGBMClassifier
from sklearn.base import BaseEstimator, ClassifierMixin, TransformerMixin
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


class ProvinceLogitTransformer(TransformerMixin, BaseEstimator):
    """Logit của tần suất sự kiện theo tỉnh, học chỉ trên phần học."""

    def __init__(self, m=100):
        self.m = m

    def fit(self, X, y):
        self.freq_ = ProvinceFrequency(m=self.m).fit(X[["tinh"]], y)
        return self

    def transform(self, X):
        p = np.clip(self.freq_.predict_proba(X[["tinh"]])[:, 1], 1e-6, 1 - 1e-6)
        return np.log(p / (1 - p)).reshape(-1, 1)

    def get_feature_names_out(self, input_features=None):
        return np.array(["logit_tan_suat_tinh"])


def _impute_steps(features, h):
    median = [c for c in features if c in h["dien_trung_vi"]]
    zero = [c for c in features if c in h["dien_khong"]]
    rest = [c for c in features if c not in median + zero]
    steps = [("trung_vi", SimpleImputer(strategy="median"), median),
             ("khong", SimpleImputer(strategy="constant", fill_value=0.0), zero),
             # Cột còn lại không được thiếu: để nguyên, thiếu thì LogisticRegression báo lỗi
             ("giu", "passthrough", rest)]
    return [s for s in steps if s[2]]


def logistic(features, cfg, C):
    """Pipeline logistic regression (L2). C = inf nghĩa là không phạt, dùng cho baseline."""
    h = cfg["huan_luyen"]
    return Pipeline([
        ("dien", ColumnTransformer(_impute_steps(features, h), remainder="drop")),
        ("chuan_hoa", StandardScaler()),
        ("mo_hinh", LogisticRegression(C=C, max_iter=h["max_iter"])),
    ])


def b4_logistic(features, cfg, C=np.inf):
    """Baseline phụ B4: các biến đơn giản kèm logit tần suất sự kiện theo tỉnh."""
    h = cfg["huan_luyen"]
    steps = [("tan_suat_tinh", ProvinceLogitTransformer(h["m_tan_suat"]), ["tinh"])] + _impute_steps(features, h)
    return Pipeline([
        ("dien", ColumnTransformer(steps, remainder="drop")),
        ("chuan_hoa", StandardScaler()),
        ("mo_hinh", LogisticRegression(C=C, max_iter=h["max_iter"])),
    ])


def lightgbm_model(cfg, params):
    """LightGBM với giá trị thiếu giữ nguyên (NaN) và thiết lập tất định."""
    fixed = dict(cfg["huan_luyen_vong2"]["lightgbm"]["tham_so_co_dinh"])
    return LGBMClassifier(
        num_leaves=int(params.num_leaves),
        min_child_samples=int(params.min_child_samples),
        n_estimators=int(params.n_estimators),
        random_state=cfg["seed"],
        verbose=-1,
        **fixed,
    )


def lightgbm_with_freq(features, cfg, params):
    """LightGBM kèm logit tần suất tỉnh học trên phần học; biến khác giữ nguyên NaN."""
    h = cfg["huan_luyen"]
    ct = ColumnTransformer([
        ("tan_suat_tinh", ProvinceLogitTransformer(h["m_tan_suat"]), ["tinh"]),
        ("giu", "passthrough", list(features)),
    ], remainder="drop")
    return Pipeline([
        ("dien", ct),
        ("mo_hinh", lightgbm_model(cfg, params)),
    ])
