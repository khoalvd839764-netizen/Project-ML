"""Baseline bắt buộc phải có để chứng minh mô hình chính có giá trị."""
import numpy as np


class Persistence:
    """Dự báo = giá trị hiện tại (cột `<target>_lag1` hoặc cột chỉ định)."""

    def __init__(self, column: str):
        self.column = column

    def fit(self, X, y=None):
        return self

    def predict(self, X):
        return np.asarray(X[self.column])
