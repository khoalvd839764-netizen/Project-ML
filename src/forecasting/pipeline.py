"""Luồng chung: đọc dữ liệu -> đặc trưng -> chia theo thời gian -> (X, y)."""
from .data.loader import load_raw, time_split
from .features.build import build_features
from .utils import ROOT


def prepare(cfg: dict):
    d, f, s = cfg["data"], cfg["features"], cfg["split"]
    df = load_raw(ROOT / d["raw_path"], d["time_col"])
    df = build_features(df, d["target_col"], f["lags"], f["rolling_windows"], cfg["model"]["horizon"])
    parts = time_split(df, d["time_col"], s["train_end"], s["val_end"])
    drop = [d["time_col"], d["target_col"], "y"]
    feats = [c for c in df.columns if c not in drop]
    return [(p[feats], p["y"]) for p in parts], feats
