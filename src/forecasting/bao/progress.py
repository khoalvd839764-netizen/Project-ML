"""Thanh tiến trình in ra terminal và ghi vào tệp để theo dõi từ terminal khác."""
import json
import shutil
import sys
import time
from datetime import datetime


def fmt(seconds):
    h, r = divmod(int(seconds), 3600)
    return f"{h}g{r // 60:02d}p" if h else f"{r // 60}p{r % 60:02d}s"


def bar(pct, width=30):
    n = int(pct / 100 * width)
    return "[" + "#" * n + "-" * (width - n) + "]"


class Progress:
    """stages: danh sách (tên, trọng số). Trọng số là tỷ lệ thời gian ước lượng của bước."""

    def __init__(self, stages, status_path=None):
        self.stages = dict(stages)
        self.done = {k: 0.0 for k in self.stages}
        self.status_path = status_path
        self.start = self.stage_start = time.time()
        self.stage, self.last = None, 0.0
        self.tty = sys.stdout.isatty()

    def begin(self, stage):
        self.stage, self.stage_start, self.last = stage, time.time(), 0.0
        self.step(0, 1)

    def total_pct(self):
        return 100 * sum(self.stages[k] * self.done[k] for k in self.stages) / sum(self.stages.values())

    def step(self, n, total, note=""):
        self.done[self.stage] = n / total
        now, end = time.time(), n >= total
        if not end and now - self.last < (0.3 if self.tty else 10):
            return
        self.last = now
        number = list(self.stages).index(self.stage) + 1
        left = fmt((now - self.stage_start) / n * (total - n)) if n >= 0.05 * total else "..."
        text = (f"{bar(self.total_pct())} {self.total_pct():5.1f}% | bước {number}/{len(self.stages)} "
                f"{self.stage}: {100 * n / total:3.0f}% | đã chạy {fmt(now - self.start)}"
                f" | bước này còn {left}" + (f" | {note}" if note else ""))
        if self.tty:
            width = shutil.get_terminal_size().columns - 1
            sys.stdout.write("\r\033[K" + text[:width] + ("\n" if end else ""))
            sys.stdout.flush()
        else:
            print(text, flush=True)
        self.write("đang chạy", text)

    def log(self, message):
        sys.stdout.write(("\r\033[K" if self.tty else "") + message + "\n")
        sys.stdout.flush()

    def write(self, state, text):
        if self.status_path:
            self.status_path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.status_path.with_suffix(".tmp")
            tmp.write_text(json.dumps({"trang_thai": state, "dong": text,
                                       "cap_nhat": datetime.now().isoformat(timespec="seconds")},
                                      ensure_ascii=False), encoding="utf-8")
            tmp.replace(self.status_path)


def watch(status_path, every=1.0):
    """Hiển thị lại tiến độ ở terminal khác; thoát khi lượt đang theo dõi kết thúc, hoặc bấm Ctrl+C."""
    shown, seen_running = None, False
    try:
        while True:
            if status_path.exists():
                s = json.loads(status_path.read_text(encoding="utf-8"))
                line = f"{s['trang_thai']} | {s['dong']} | cập nhật {s['cap_nhat'][11:]}"
                if line != shown:
                    width = shutil.get_terminal_size().columns - 1
                    sys.stdout.write("\r\033[K" + line[:width])
                    sys.stdout.flush()
                    shown = line
                if s["trang_thai"] == "đang chạy":
                    seen_running = True
                elif seen_running:
                    print()
                    return
            elif shown is None:
                print("Chưa có lượt nào đang chạy, đang chờ...")
                shown = ""
            time.sleep(every)
    except KeyboardInterrupt:
        print()
