"""Bố cục mới (đã duyệt 22/12/2026): ảnh to, không viền.
cover: phủ kín; tall: cao hết khung, chữ to bên cạnh; contain: to hết cỡ đủ mặt trên nền mờ.
Cảnh 1–2 (lưới mở đầu) và đồ hoạ giữ nguyên của engine.vacanze."""
from PIL import Image, ImageDraw, ImageOps
from . import vacanze as V
from .v3 import WHITE, CREAM, GOLD, INK, background, photo, ease_flip
from .brand import W, H
GOLD_BAR = 9


def balanced(text, size, weight, limit, max_rows=4):
    """Ngắt dòng cân, không để một từ lẻ ở dòng cuối."""
    rows = wrap_all(text, size, weight, limit)
    if len(rows) == 2:
        rows = list(V.wrap(text, size, weight, limit))
    elif len(rows) > 2 and len(rows[-1].split()) == 1 and len(rows[-2].split()) > 2:
        a = rows[-2].split()
        rows[-2], rows[-1] = " ".join(a[:-1]), a[-1] + " " + rows[-1]
    return rows


def side_lines(text, limit):
    """Chữ cho cột A1. Trả [(chữ, cỡ, nét, màu)]."""
    if text.startswith("«"):
        line, _, by = text.partition(" — ")
        size = 88
        while size > 56 and len(balanced(line, size, -1, limit)) > 4:
            size -= 4
        rows = balanced(line, size, -1, limit)
        out = [(r, size, -1, WHITE) for r in rows]
        if by:
            out.append(("— " + by, 48, 0, GOLD))
        return out
    parts = [q for q in text.split(" · ") if q]
    if len(parts) > 1:
        for z in range(112, 79, -4):
            if max(V.metrics(q, z, 800)[2] for q in parts) <= limit:
                return [(q, z, 800, GOLD if i == len(parts) - 1 else WHITE) for i, q in enumerate(parts)]
    size = 112
    def rows_at(z):
        out = []
        for q in parts:
            out += balanced(q, z, 800, limit)
        return out
    while size > 64 and (len(rows_at(size)) > max(len(parts), 3) or len(rows_at(size)) > 4
                         or max(V.metrics(r, size, 800)[2] for r in rows_at(size)) > limit):
        size -= 4
    rows = rows_at(size)
    if len(rows) == 1:
        return [(rows[0], size, 800, WHITE), ("__bar__", 40, 0, GOLD)]
    return [(r, size, 800, GOLD if i == len(rows) - 1 else WHITE) for i, r in enumerate(rows)]


def side_text(im, text, x0, x1, lines=None):
    """Kiểu A1: chữ to căn trái trên nền bê tông tối."""
    if not text and not lines:
        return
    left = x0 + 110
    lines = lines or side_lines(text, x1 - left - 90)
    def gap(line):
        return 45 if line.startswith(('Canale 5', '— ')) else 0
    total = sum(s * 1.22 + (14 if w == 0 else 0) + gap(t) for t, s, w, _ in lines)
    y = H / 2 - total / 2
    for t, s, w, c in lines:
        y += gap(t)
        if t == "__bar__":
            ImageDraw.Draw(im).rectangle((left + 4, y + 18, left + 184, y + 27), GOLD)
        else:
            if text.startswith(("NEL RUOLO", "«")):
                V.write(im, (left, y + .77*s), t, s, w, c, "ls")
            else:
                V.write(im, (left, y), t, s, w, c, "lt")
        y += s * 1.22 + (14 if w == 0 else 0)


def wrap_all(text, size, weight, limit):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if cur and V.metrics(t, size, weight)[2] > limit:
            lines.append(cur); cur = w
        else:
            cur = t
    return lines + [cur]


def label_box(text, size=52):
    rows = [text] if V.metrics(text, size, 0)[2] <= 1500 else list(V.wrap(text, size, 0, 1500))
    pad = 24
    bw = max(V.metrics(r, size, 0)[2] for r in rows) + 2 * pad + GOLD_BAR + 4
    bh = round(size * 1.3) * len(rows) + 2 * pad
    return rows, bw, bh, pad, size


def draw_label(im, text, x, y):
    rows, bw, bh, pad, size = label_box(text)
    d = ImageDraw.Draw(im)
    d.rectangle((x, y, x + bw, y + bh), INK)
    d.rectangle((x, y, x + GOLD_BAR, y + bh), GOLD)
    for i, r in enumerate(rows):
        V.write(im, (x + GOLD_BAR + 4 + pad, y + pad + round(size * 1.3) * (i + 0.5)), r, size, 0, WHITE, "lm")


def quote_box(text):
    line, _, by = text.partition(" — ")
    size = 60
    rows = [line] if V.metrics(line, size, -1)[2] <= 1500 else list(V.wrap(line, size, -1, 1500))
    items = [(r, size, -1, WHITE) for r in rows] + ([("— " + by, 44, 0, GOLD)] if by else [])
    h = round(sum(s * 1.22 for _, s, _, _ in items)) + 56
    w = max(V.metrics(t, s, wt)[2] for t, s, wt, _ in items) + 80
    return items, w, h


def quote_bottom_rect(text):
    items, w, h = quote_box(text)
    y0 = H - 70 - h
    return ((W - w) / 2, y0, (W + w) / 2, y0 + h)


def draw_quote_bottom(im, text):
    """Kiểu 7: câu nói trên ô đặc ở đáy, dưới cằm."""
    items, w, h = quote_box(text)
    x0, y0, x1, y1 = quote_bottom_rect(text)
    ImageDraw.Draw(im).rectangle((x0, y0, x1, y1), INK)
    y = y0 + 28
    for t, s, wt, c in items:
        V.write(im, (W / 2, y + .77*s), t, s, wt, c, "ms")
        y += s * 1.22

