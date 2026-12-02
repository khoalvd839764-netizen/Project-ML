"""Tạo mô hình từ config. Thêm mô hình mới: viết class/hàm rồi đăng ký vào MODELS."""
from sklearn.linear_model import Ridge

from .baselines import Persistence

MODELS = {
    "persistence": lambda params, cfg: Persistence(column=f"{cfg['data']['target_col']}_lag1"),
    "ridge": lambda params, cfg: Ridge(**params),
    # "lightgbm": ..., "lstm": ...
}


def get_model(cfg: dict):
    name = cfg["model"]["name"]
    if name not in MODELS:
        raise ValueError(f"Mô hình '{name}' chưa đăng ký. Có: {list(MODELS)}")
    return MODELS[name](cfg["model"].get("params", {}), cfg)
