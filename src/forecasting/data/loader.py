"""Đọc dữ liệu thô và chia train/val/test theo thời gian (chống rò rỉ dữ liệu)."""
import pandas as pd


def load_raw(path, time_col: str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=[time_col])
    return df.sort_values(time_col).reset_index(drop=True)


def time_split(df: pd.DataFrame, time_col: str, train_end: str, val_end: str):
    t = df[time_col]
    train = df[t <= train_end]
    val = df[(t > train_end) & (t <= val_end)]
    test = df[t > val_end]
    return train, val, test
