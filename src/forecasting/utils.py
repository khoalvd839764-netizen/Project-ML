"""Hàm tiện ích dùng chung: đọc config, đặt seed, tạo thư mục chạy."""
import random
from datetime import datetime
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]


def load_config(path) -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)


def new_run_dir(cfg: dict) -> Path:
    """experiments/<model>_<timestamp>/ để lưu config + metric của mỗi lần chạy."""
    name = f"{cfg['model']['name']}_{datetime.now():%Y%m%d_%H%M%S}"
    d = ROOT / cfg["paths"]["runs_dir"] / name
    d.mkdir(parents=True, exist_ok=True)
    return d
