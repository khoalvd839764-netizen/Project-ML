"""Dự báo bằng mô hình đã train trên file đặc trưng mới (CSV)."""
import argparse
import sys
from pathlib import Path

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from forecasting.utils import load_config


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/base.yaml")
    ap.add_argument("--input", required=True, help="CSV chứa đúng các cột đặc trưng khi train")
    ap.add_argument("--output", default="results/predictions/new_predictions.csv")
    args = ap.parse_args()

    cfg = load_config(ROOT / args.config)
    model = joblib.load(ROOT / cfg["paths"]["models_dir"] / f"{cfg['model']['name']}.joblib")
    X = pd.read_csv(args.input)
    X.assign(prediction=model.predict(X)).to_csv(ROOT / args.output, index=False)
    print(f"Đã ghi {args.output}")


if __name__ == "__main__":
    main()
