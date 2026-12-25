"""Bộ mẫu bố cục kênh Ý (chỉ khung tĩnh để duyệt).
python episodes/vacanze-di-natale/sua_bo_cuc/mau_bo_cuc.py OUTDIR"""
import os, sys
sys.path.insert(0, os.getcwd())
from PIL import Image, ImageDraw
from engine import vacanze as V
from engine.v3 import background, WHITE, CREAM, GOLD, INK
from engine.brand import W, H

IMG = "episodes/vacanze-di-natale/images"
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)


def load(name):
    return Image.open(os.path.join(IMG, name)).convert("RGB")


def cover(pic, w, h, cx=0.5, cy=0.4):
    """Phủ kín ô w×h, giữ điểm (cx, cy) của ảnh ở giữa ô nếu được."""
    k = max(w / pic.width, h / pic.height)
    sw, sh = w / k, h / k
    x0 = min(max(0, cx * pic.width - sw / 2), pic.width - sw)
    y0 = min(max(0, cy * pic.height - sh / 2), pic.height - sh)
    return pic.resize((w, h), Image.Resampling.BICUBIC, box=(x0, y0, x0 + sw, y0 + sh))


def text_h(size):
    return size * 1.22


def label(im, text, x, y, size=52, bottom=True):
    """Nhãn chữ trên ô đặc, vạch vàng bên trái. (x, y) là góc dưới trái nếu bottom."""
    r = V.metrics(text, size, 0)[2]
    pad = 24
    bw, bh = r + 2 * pad + 10, round(size * 1.25) + 2 * pad
    y0 = y - bh if bottom else y
    d = ImageDraw.Draw(im)
    d.rectangle((x, y0, x + bw, y0 + bh), INK)
    d.rectangle((x, y0, x + 9, y0 + bh), GOLD)
    V.write(im, (x + 10 + pad, y0 + bh / 2), text, size, 0, WHITE, "lm")
    return (x, y0, x + bw, y0 + bh)


def column(im, lines, x0, x1, align="l"):
    """Cột chữ to, căn giữa theo chiều dọc. lines = [(text, size, weight, color)]."""
    total = sum(text_h(s) + (16 if w == 0 else 0) for _, s, w, _ in lines)
    y = (H - total) / 2
    for t, s, w, c in lines:
        x = x0 if align == "l" else (x0 + x1) / 2
        V.write(im, (x, y), t, s, w, c, "lt" if align == "l" else "mt")
        y += text_h(s) + (16 if w == 0 else 0)


def a1(pic, lines, cx=0.5, cy=0.4, side="right", width=None):
    """Kiểu A1: ảnh cao hết khung sát một mép, chữ to trên nền bê tông tối."""
    im = background().copy()
    w = width or min(1100, max(860, round(pic.width * H / pic.height)))
    panel = cover(pic, w, H, cx, cy)
    if side == "right":
        im.paste(panel, (W - w, 0))
        column(im, lines, 120, W - w - 80)
    else:
        im.paste(panel, (0, 0))
        column(im, lines, w + 110, W - 80)
    return im


def wrap(text, size, weight, limit):
    rows, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if cur and V.metrics(t, size, weight)[2] > limit:
            rows.append(cur); cur = word
        else:
            cur = t
    return rows + [cur]


def framed_pair(left, right, caps, title=None):
    """Kiểu A2: hai ảnh riêng, khung kem, cách nhau rõ, chữ dưới mỗi ảnh."""
    im = background().copy()
    fw, fh, gap, border = 800, 700 if title else 760, 90, 6
    top = 230 if title else 110
    if title:
        V.write(im, (W / 2, 80), title, 84, 800, WHITE, "mt")
    x = (W - 2 * fw - gap) / 2
    d = ImageDraw.Draw(im)
    for (pic, cx, cy), (big, small) in zip((left, right), caps):
        x0 = int(x)
        d.rectangle((x0 - border, top - border, x0 + fw + border, top + fh + border), WHITE)
        im.paste(cover(pic, fw, fh, cx, cy), (x0, top))
        V.write(im, (x0 + fw / 2, top + fh + 34), big, 64, 800, GOLD, "mt")
        if small:
            V.write(im, (x0 + fw / 2, top + fh + 34 + 86), small, 48, 0, CREAM, "mt")
        x += fw + gap
    return im


def quote_bottom(pic, quote, by=None, cx=0.5, cy=0.4):
    """Câu nói chữ dưới: ảnh phủ kín, ô đặc ở đáy, nằm dưới cằm."""
    im = cover(pic, W, H, cx, cy)
    size = 60
    rows = wrap(quote, size, -1, 1500)
    items = [(r, size, -1, WHITE) for r in rows] + ([("— " + by, 44, 0, GOLD)] if by else [])
    h = sum(text_h(s) for _, s, _, _ in items) + 56
    wmax = max(V.metrics(t, s, wt)[2] for t, s, wt, _ in items) + 80
    y0 = H - 70 - h
    ImageDraw.Draw(im).rectangle(((W - wmax) / 2, y0, (W + wmax) / 2, y0 + h), INK)
    y = y0 + 28
    for t, s, wt, c in items:
        V.write(im, (W / 2, y), t, s, wt, c, "mt"); y += text_h(s)
    return im


def quote_lines(quote, by, limit, size=76):
    rows = wrap(quote, size, -1, limit)
    while len(rows) > 4 and size > 56:
        size -= 4; rows = wrap(quote, size, -1, limit)
    out = [(r, size, -1, WHITE) for r in rows]
    if by:
        out.append(("— " + by, 48, 0, GOLD))
    return out


frames = {}

# 3 · ảnh ngang phủ kín, nhãn nhỏ
im = cover(load("10.jpg"), W, H, 0.5, 0.45)
label(im, "Cortina d'Ampezzo · autunno 1983", 96, H - 96)
frames["03_anh_ngang_nhan"] = im

# 4 · ảnh dọc + chữ to (A1)
frames["04_anh_doc_chu_to"] = a1(load("4.jpg"), [
    ("Che cosa è", 112, 800, WHITE), ("accaduto agli", 112, 800, WHITE), ("attori?", 112, 800, GOLD)],
    0.5, 0.4)

# 5 · hai ảnh đóng khung cân đối
frames["05_hai_anh_dong_khung"] = framed_pair(
    (load("12a.jpg"), 0.62, 0.32), (load("12b.jpg"), 0.45, 0.45),
    [("I Covelli", "Milano"), ("I Marchetti", "Roma")])

# 6 · xưa / nay đóng khung
frames["06_xua_nay"] = framed_pair(
    (load("113a.webp"), 0.52, 0.42), (load("113b.jpg"), 0.45, 0.4),
    [("ANNI '90", None), ("OGGI · 2026", None)])

# 7 · câu nói, chữ dưới cằm
frames["07_cau_noi_chu_duoi"] = quote_bottom(load("115.jpg"), "«Oggi, dopo quarant'anni, posso dire: quasi tutto»", None, 0.5, 0.42)

# 8 · câu nói chia hai bên: chữ trái, ảnh phải
frames["08_cau_noi_hai_ben"] = a1(load("134.jpg"),
    quote_lines("«Non la vedevo da tempo ma mi è molto dispiaciuto…»", "Christian De Sica", 760),
    0.42, 0.35, "right", 1000)

# 9 · câu nói chia hai bên, đổi bên: ảnh trái, chữ phải
frames["09_cau_noi_doi_ben"] = a1(load("76.jpg"),
    quote_lines("«Non dimenticavo mai la possibilità di ridere.»", None, 700),
    0.47, 0.4, "left", 1000)

# 10 · số liệu
frames["10_so_lieu"] = a1(load("14.jpg"), [
    ("≈ 3 miliardi", 120, 900, GOLD), ("di lire", 96, 800, WHITE), ("9° POSTO", 60, 0, CREAM)],
    0.56, 0.4, "right", 940)

# 12 · ghi chú người kể
im = background().copy()
rows = ["Segno che quell'Italia", "ci somiglia ancora."]
y = (H - len(rows) * text_h(92)) / 2 + 20
ImageDraw.Draw(im).rectangle((W / 2 - 60, y - 70, W / 2 + 60, y - 62), GOLD)
for r in rows:
    V.write(im, (W / 2, y), r, 92, -1, WHITE, "mt"); y += text_h(92)
frames["12_ghi_chu_nguoi_ke"] = im

# 14 · ảnh nhóm
im = cover(load("172.jpg"), W, H, 0.5, 0.45)
label(im, "FELICINO → ROBERTO COVELLI", 96, H - 96)
frames["14_anh_nhom"] = im

# 15 · khung cuối: câu hỏi cho người xem
frames["15_khung_cuoi"] = a1(load("4.jpg"), [
    ("In che anno", 112, 800, WHITE), ("l'avete visto?", 112, 800, WHITE), ("E con chi?", 112, 800, GOLD)],
    0.5, 0.4)

for k, im in frames.items():
    im.save(f"{OUT}/{k}.jpg", quality=92)
print("ok", len(frames))
