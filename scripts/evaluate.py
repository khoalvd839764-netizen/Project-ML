"""Đánh giá mô hình đã train trên tập test và ghi bảng kết quả."""
import argparse
import json
import sys
from pathlib import Path

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from forecasting.metrics import all_metrics
from forecasting.pipeline import prepare
from forecasting.utils import load_config


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/base.yaml")
    args = ap.parse_args()

    cfg = load_config(ROOT / args.config)
    (_, _, (Xte, yte)), _ = prepare(cfg)
    model = joblib.load(ROOT / cfg["paths"]["models_dir"] / f"{cfg['model']['name']}.joblib")
    pred = model.predict(Xte)

    res = ROOT / cfg["paths"]["results_dir"]
    row = {"model": cfg["model"]["name"], **all_metrics(yte, pred)}
    table = res / "tables" / "test_metrics.csv"
    old = pd.read_csv(table) if table.exists() else pd.DataFrame()
    pd.concat([old[old.get("model") != row["model"]] if len(old) else old, pd.DataFrame([row])]).to_csv(table, index=False)
    pd.DataFrame({"y_true": yte.values, "y_pred": pred}).to_csv(res / "predictions" / f"{row['model']}.csv", index=False)
    print(json.dumps(row, indent=2))


if __name__ == "__main__":
    main()
