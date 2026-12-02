import numpy as np


def mae(y, p):
    return float(np.mean(np.abs(np.asarray(y) - np.asarray(p))))


def rmse(y, p):
    return float(np.sqrt(np.mean((np.asarray(y) - np.asarray(p)) ** 2)))


def mape(y, p, eps: float = 1e-8):
    y, p = np.asarray(y), np.asarray(p)
    return float(np.mean(np.abs((y - p) / np.maximum(np.abs(y), eps))) * 100)


def all_metrics(y, p) -> dict:
    return {"mae": mae(y, p), "rmse": rmse(y, p), "mape": mape(y, p)}
