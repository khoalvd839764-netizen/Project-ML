import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from forecasting.data.loader import time_split
from forecasting.features.build import build_features
from forecasting.metrics import mae, rmse


def _df(n=30):
    return pd.DataFrame({"time": pd.date_range("2020-01-01", periods=n), "target": np.arange(n, dtype=float)})


def test_metrics():
    assert mae([1, 2], [1, 4]) == 1.0
    assert abs(rmse([0, 0], [3, 4]) - np.sqrt(12.5)) < 1e-9


def test_time_split_no_overlap():
    tr, va, te = time_split(_df(), "time", "2020-01-10", "2020-01-20")
    assert tr.time.max() < va.time.min() and va.time.max() < te.time.min()


def test_features_no_leakage():
    out = build_features(_df(), "target", lags=[1], rolling_windows=[3], horizon=1)
    # nhãn = giá trị kế tiếp; lag1 = giá trị trước đó
    assert (out["y"] == out["target"] + 1).all()
    assert (out["target_lag1"] == out["target"] - 1).all()
