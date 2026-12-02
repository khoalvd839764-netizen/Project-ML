"""python scripts/train.py --config configs/base.yaml"""
import argparse
import json
import shutil
import sys
from pathlib import Path

import joblib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from forecasting.metrics import all_metrics
from forecasting.models import get_model
from forecasting.pipeline import prepare
from forecasting.utils import load_config, new_run_dir, set_seed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/base.yaml")
    args = ap.parse_args()

    cfg = load_config(ROOT / args.config)
    set_seed(cfg["seed"])
    ((Xtr, ytr), (Xva, yva), _), _ = prepare(cfg)

    model = get_model(cfg).fit(Xtr, ytr)
    metrics = {"val": all_metrics(yva, model.predict(Xva))}

    run = new_run_dir(cfg)
    shutil.copy(ROOT / args.config, run / "config.yaml")
    (run / "metrics.json").write_text(json.dumps(metrics, indent=2))
    out = ROOT / cfg["paths"]["models_dir"] / f"{cfg['model']['name']}.joblib"
    joblib.dump(model, out)
    print(f"Val: {metrics['val']}\nĐã lưu mô hình: {out}\nLog: {run}")


if __name__ == "__main__":
    main()
