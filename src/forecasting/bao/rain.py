"""Đọc lưới mưa IMERG theo giờ và cộng theo cửa sổ thời gian.

Quy ước: chỉ số giờ h của một ngày là khoảng từ h đến h+1 giờ UTC.
"""
from collections import OrderedDict
from datetime import datetime, timedelta

import numpy as np

FILL = -9999.0


class RainStore:
    def __init__(self, root, before=None, cache_days=40):
        """before: không cho đọc từ thời điểm này trở đi (chặn đọc mùa test)."""
        self.root, self.before = root, before
        self.cache, self.cache_days = OrderedDict(), cache_days

    def path(self, day):
        return self.root / str(day.year) / f"imerg_{day:%Y%m%d}.npz"

    def day(self, day):
        if self.before is not None and datetime(day.year, day.month, day.day) >= self.before:
            raise PermissionError(f"Không được đọc mưa ngày {day} (từ {self.before:%Y-%m-%d} là tập test)")
        if day not in self.cache:
            with np.load(self.path(day)) as z:
                self.cache[day] = z["mua_mm"], z["so_anh"]
            if len(self.cache) > self.cache_days:
                self.cache.popitem(last=False)
        self.cache.move_to_end(day)
        return self.cache[day]

    def grid(self):
        with np.load(next(iter(sorted(self.root.glob("*/*.npz"))))) as z:
            return z["lat"], z["lon"]

    def window(self, start, hours):
        """Mưa tích lũy (mm) trong [start, start + hours). Thiếu ảnh hay ô thiếu thì trả None."""
        total = 0.0
        for k in range(hours):
            t = start + timedelta(hours=k)
            rain, images = self.day(t.date())
            hour = rain[t.hour]
            if images[t.hour] < 2 or (hour == FILL).any():
                return None
            total = total + hour.astype("float64")
        return total
