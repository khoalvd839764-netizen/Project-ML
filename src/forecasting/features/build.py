"""Tạo đặc trưng trễ (lag) và trung bình trượt. Chỉ dùng thông tin quá khứ."""
import pandas as pd


def build_features(df: pd.DataFrame, target_col: str, lags, rolling_windows, horizon: int = 1) -> pd.DataFrame:
    out = df.copy()
    for k in lags:
        out[f"{target_col}_lag{k}"] = out[target_col].shift(k)
    for w in rolling_windows:
        # shift(1) để cửa sổ không chứa giá trị hiện tại
        out[f"{target_col}_roll{w}"] = out[target_col].shift(1).rolling(w).mean()
    out["y"] = out[target_col].shift(-horizon)   # nhãn: giá trị sau `horizon` bước
    return out.dropna().reset_index(drop=True)
