"""Mưa dự báo GEFSv12 (bản dự báo lại, thành viên đối chứng, phát 00 UTC) gộp theo tỉnh.

Đọc trực tiếp GRIB2 nén phức hợp có sai phân không gian (mẫu 5.3), không cần thư viện ngoài.
Chỉ dùng bản phát 00 UTC mới nhất đã có tại t, giả định phát hành trễ RELEASE_DELAY giờ.
"""
import struct
from datetime import datetime, timedelta

import numpy as np

RELEASE_DELAY = 6
STEP = 6
WINDOW = 24
LAT = 90 - 0.25 * np.arange(721)
LON = 0.25 * np.arange(1440)


def _u(b):
    return int.from_bytes(b, "big")


def _signed(b):
    v = _u(b)
    top = 1 << (8 * len(b) - 1)
    return -(v & (top - 1)) if v & top else v


def _bits(buf, start, widths):
    """Các số nguyên không dấu độ rộng thay đổi, bắt đầu từ bit start."""
    off = start + np.concatenate([[0], np.cumsum(widths)[:-1]])
    pad = np.frombuffer(buf + bytes(8), np.uint8)
    b = off >> 3
    w = np.zeros(len(widths), np.uint64)
    for k in range(8):
        w = (w << np.uint64(8)) | pad[b + k].astype(np.uint64)
    shift = (64 - (off & 7) - widths).astype(np.uint64)
    mask = (np.uint64(1) << widths.astype(np.uint64)) - np.uint64(1)
    return ((w >> np.minimum(shift, np.uint64(63))) & mask).astype(np.int64)


def decode(msg):
    """Giải một bản tin GRIB2 mẫu 5.3 trên lưới 0,25° toàn cầu, trả mảng (721, 1440)."""
    q, sec = 16, {}
    while q < len(msg) - 4:
        n = _u(msg[q:q + 4])
        sec[msg[q + 4]] = msg[q:q + n]
        q += n
    a = sec[5]
    total = _u(a[5:9])
    if _u(a[9:11]) != 3 or a[22] != 0 or sec[6][5] != 255:
        raise ValueError("Bản tin không phải mẫu 5.3 không bitmap")
    ref = struct.unpack(">f", a[11:15])[0]
    e, d, nbits = _signed(a[15:17]), _signed(a[17:19]), a[19]
    ng, wref, wbits = _u(a[31:35]), a[35], a[36]
    lref, linc, llast, lbits = _u(a[37:41]), a[41], _u(a[42:46]), a[46]
    order, nextra = a[47], a[48]
    data, p, extra = sec[7][5:], 0, []
    for _ in range(order + 1 if order else 0):
        extra.append(_signed(data[p:p + nextra]))
        p += nextra

    def block(bits):
        nonlocal p
        v = _bits(data, p * 8, np.full(ng, bits, np.int64)) if bits else np.zeros(ng, np.int64)
        p += (bits * ng + 7) // 8
        return v

    refs = block(nbits)
    widths = block(wbits) + wref
    lens = block(lbits) * linc + lref
    lens[-1] = llast
    if lens.sum() != total:
        raise ValueError("Độ dài nhóm không khớp số điểm")
    per = np.repeat(widths, lens)
    x = _bits(data, p * 8, per) + np.repeat(refs, lens)
    if order:
        x = x + extra[order]
        if order == 1:
            x[0] = extra[0]
            x = np.cumsum(x)
        else:
            x[0], x[1] = extra[0], extra[1]
            dif = x[1:].copy()
            dif[0] = x[1] - x[0]
            x = np.concatenate([[x[0]], x[0] + np.cumsum(np.cumsum(dif))])
    g = sec[3]
    ni, nj = _u(g[30:34]), _u(g[34:38])
    if _u(g[12:14]) != 0 or g[71] != 0 or _u(g[46:50]) != 90_000_000 or _u(g[50:54]) != 0:
        raise ValueError("Lưới không phải kinh vĩ độ đều bắt đầu từ 90°B, 0°Đ")
    return to_quarter_degree(((ref + x * 2.0 ** e) / 10.0 ** d).reshape(nj, ni))


def to_quarter_degree(field):
    """Đưa trường toàn cầu (từ 90°B xuống, từ 0°Đ sang đông) về lưới 0,25° (721 × 1440) bằng nội suy song tuyến.

    Dùng cho GEFSv11 vận hành (lưới 1°); trường đã ở 0,25° thì giữ nguyên.
    """
    nj, ni = field.shape
    if (nj, ni) == (LAT.size, LON.size):
        return field
    lat = np.linspace(90, -90, nj)
    lon = np.arange(ni) * 360.0 / ni
    wrapped = np.concatenate([field, field[:, :1]], axis=1)
    lon = np.append(lon, 360.0)
    fy = np.interp(-LAT, -lat, np.arange(nj))
    fx = np.interp(LON, lon, np.arange(ni + 1))
    y0, x0 = np.floor(fy).astype(int), np.floor(fx).astype(int)
    y1, x1 = np.minimum(y0 + 1, nj - 1), np.minimum(x0 + 1, ni)
    wy, wx = (fy - y0)[:, None], (fx - x0)[None, :]
    top = wrapped[np.ix_(y0, x0)] * (1 - wx) + wrapped[np.ix_(y0, x1)] * wx
    bottom = wrapped[np.ix_(y1, x0)] * (1 - wx) + wrapped[np.ix_(y1, x1)] * wx
    return top * (1 - wy) + bottom * wy


def six_hour_fields(path):
    """{giờ bắt đầu: mưa 6 giờ (mm)} từ một tệp; dùng các bản tin 'a-(a+6) hour acc'."""
    raw = open(path, "rb").read()
    idx = open(str(path) + ".idx").read().splitlines()
    out, pos, i = {}, 0, 0
    while pos < len(raw):
        size = _u(raw[pos + 8:pos + 16])
        start, end = (int(x) for x in idx[i].split(":")[5].split()[0].split("-"))
        if end - start == STEP:
            out[start] = decode(raw[pos:pos + size])
        pos += size
        i += 1
    return out


def issue_time(t):
    """Bản phát 00 UTC mới nhất đã có tại t."""
    day = (t - timedelta(hours=RELEASE_DELAY)).date()
    return datetime(day.year, day.month, day.day)


def lead_start(t):
    return int((t - issue_time(t)).total_seconds() // 3600)


def window_total(fields, start):
    """Mưa 24 giờ từ giờ dự báo start, cộng các khung 6 giờ."""
    if start % STEP:
        raise ValueError("Giờ bắt đầu phải chia hết cho 6")
    return sum(fields[start + k] for k in range(0, WINDOW, STEP))
