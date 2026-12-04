"""Gán nhóm bão vào các phần để kiểm chứng chéo. Cả nhóm luôn nằm chung một phần."""
import numpy as np
import pandas as pd


def assign_folds(groups, n_folds, seed):
    """groups: DataFrame index là mã nhóm, cột rows (số dòng) và event (0/1: nhóm có sự kiện).

    Xáo trộn theo seed, rồi lần lượt đưa nhóm vào phần đang ít nhóm có sự kiện nhất (nhóm có sự kiện)
    hoặc ít dòng nhất. Nhãn chỉ dùng để các phần cân nhau, không dùng làm đặc trưng.
    """
    rng = np.random.default_rng(seed)
    order = groups.iloc[rng.permutation(len(groups))].sort_values(["event", "rows"], ascending=False, kind="stable")
    events, rows, out = np.zeros(n_folds), np.zeros(n_folds), {}
    for group, r in order.iterrows():
        if r.event:
            fold = np.lexsort((rows, events))[0]
        else:
            fold = int(rows.argmin())
        events[fold] += r.event
        rows[fold] += r.rows
        out[group] = int(fold) + 1
    return pd.Series(out).sort_index()


def fold_table(table, label, n_folds, n_assignments, seed):
    """Bảng gán phần: cột phan_1 là cách chia chính, các cột sau để xem kết quả dao động."""
    groups = table.groupby("nhom").agg(rows=(label, "size"), event=(label, "max"))
    groups["event"] = groups.event.fillna(0).astype(int)
    out = pd.DataFrame({f"phan_{k + 1}": assign_folds(groups, n_folds, seed + k) for k in range(n_assignments)})
    out.index.name = "nhom"
    return out.reset_index()
