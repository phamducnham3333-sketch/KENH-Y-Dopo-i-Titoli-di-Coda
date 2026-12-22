"""Bố cục mới (đã duyệt 22/12/2026): ảnh to, không viền.
cover: phủ kín; tall: cao hết khung, chữ to bên cạnh; contain: to hết cỡ đủ mặt trên nền mờ.
Cảnh 1–2 (lưới mở đầu) và đồ hoạ giữ nguyên của engine.vacanze."""
from PIL import Image, ImageDraw, ImageOps
from . import vacanze as V
from .v3 import WHITE, CREAM, GOLD, INK, background, photo, ease_flip
from .brand import W, H

_orig_build = V.build


def window(pic, ref, size, z=1.0, place_x=None):
    """Vùng cắt có tỉ lệ size, lớn nhất trong ảnh, chia z (đẩy nhẹ), đặt tâm theo mặt."""
    w, h = pic.size
    ar = size[0] / size[1]
    ww, wh = (w, w / ar) if w / h < ar else (h * ar, h)
    ww, wh = ww / z, wh / z
    fx, fy = ref.get("fx", 0.5) * w, ref.get("fy", 0.4) * h
    faces = [(a * w, b * h, c * w, d * h) for a, b, c, d in ref.get("faces", [])]
    x0 = fx - (place_x if place_x is not None else 0.5) * ww
    if faces:
        # giữ từ tóc tới cằm của mặt lớn nhất; không đủ chỗ thì lấy mắt làm tâm (bỏ bớt tóc)
        big = max(faces, key=lambda f: f[3])
        hair = min(f[1] - 0.35 * f[3] for f in faces)
        chin = big[1] + 1.2 * big[3]
        if chin - hair <= wh:
            y0 = max(chin - wh, hair - 0.06 * wh)
            y0 = min(y0, hair)
        else:
            y0 = big[1] + 0.5 * big[3] - 0.5 * wh
        l = min(f[0] - 0.25 * f[2] for f in faces); r = max(f[0] + 1.25 * f[2] for f in faces)
        if r - l <= ww and place_x is None:
            x0 = min(max(x0, r - ww), l)
    elif "fy" in ref and ref.get("fy_manual"):
        y0 = fy - 0.5 * wh
    else:
        y0 = 0.12 * (h - wh)
    x0 = min(max(0, x0), w - ww)
    y0 = min(max(0, y0), h - wh)
    return (x0, y0, x0 + ww, y0 + wh)


def cover(pic, ref, size, z=1.0, place_x=None):
    return pic.resize(size, Image.Resampling.BICUBIC, box=window(pic, ref, size, z, place_x))


def face_boxes(ref, box, size, offset=(0, 0), pic=None):
    """Mặt (toạ độ màn hình) để tránh đặt chữ lên mặt."""
    x0, y0, x1, y1 = box
    out = []
    pw, ph = pic.size
    for fx, fy, fw, fh in [(a * pw, b * ph, c * pw, d * ph) for a, b, c, d in ref.get("faces", [])]:
        out.append(tuple(offset[i % 2] + v for i, v in enumerate((
            (fx - x0) / (x1 - x0) * size[0], (fy - y0) / (y1 - y0) * size[1],
            (fx + fw - x0) / (x1 - x0) * size[0], (fy + fh * 1.45 - y0) / (y1 - y0) * size[1]))))
    return out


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
    total = sum(s * 1.22 + (14 if w == 0 else 0) for _, s, w, _ in lines)
    y = H / 2 - total / 2
    for t, s, w, c in lines:
        if t == "__bar__":
            ImageDraw.Draw(im).rectangle((left + 4, y + 18, left + 184, y + 27), GOLD)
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


def heads_of(faces):
    """Vùng đầu: từ tóc tới cằm (face_boxes đã kéo xuống 1.45 chiều cao mặt)."""
    return [(f[0] - 0.2 * (f[2] - f[0]), f[1] - 0.45 * (f[3] - f[1]), f[2] + 0.2 * (f[2] - f[0]), f[3]) for f in faces]


def hits(rect, heads):
    x0, y0, x1, y1 = rect
    return sum(max(0, min(x1, f[2]) - max(x0, f[0])) * max(0, min(y1, f[3]) - max(y0, f[1])) for f in heads)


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


def label_spot(sc, faces):
    rows, bw, bh, pad, size = label_box(sc["text"])
    heads = heads_of(faces)
    named = {"bl": (96, H - 96 - bh), "br": (W - 96 - bw, H - 96 - bh), "tl": (96, 80), "tr": (W - 96 - bw, 80)}
    cands = list(named.values())
    if sc["row"] in LABEL_AT:
        cands = [named[LABEL_AT[sc["row"]]]]
    x, y = min(cands, key=lambda c: (hits((c[0], c[1], c[0] + bw, c[1] + bh), heads), cands.index(c)))
    return x, y, hits((x, y, x + bw, y + bh), heads)


def place_label(im, sc, faces):
    """Kiểu 3/14: nhãn trên ô đặc, vạch vàng; chỗ đầu tiên không chạm đầu người."""
    x, y, _ = label_spot(sc, faces)
    draw_label(im, sc["text"], x, y)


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
        V.write(im, (W / 2, y), t, s, wt, c, "mt")
        y += s * 1.22


QUOTE_SIDE = {134, 24, 95}   # chữ buộc chia hai bên (đã xem ảnh)       # câu nói buộc chia hai bên (đã xem ảnh)
QUOTE_BOTTOM = {31}     # câu nói buộc để dưới
LABEL_AT = {104: "br"}
NUMBER = {4: [("Che cosa è", 112, 800, WHITE), ("accaduto agli", 112, 800, WHITE), ("attori?", 112, 800, GOLD)],
          188: [("In che anno", 112, 800, WHITE), ("l'avete visto?", 112, 800, WHITE), ("E con chi?", 112, 800, GOLD)],
          14: [("≈ 3 miliardi", 120, 900, GOLD), ("di lire", 96, 800, WHITE), ("9° POSTO", 60, 0, CREAM)]}


def a1_view(pic, ref, sc, side, width=None):
    """Kiểu 4/8/9/10/16: ảnh cao hết khung sát một mép, chữ to bên kia trên nền bê tông."""
    w = width or min(1000, max(860, round(pic.width * H / pic.height)))
    size = (w, H)
    x = W - w if side == "right" else 0
    plate = background().copy()
    moving = sc.get("push")

    def frame(p):
        z = 1 + 0.04 * ease_flip(p) if moving else 1
        box = window(pic, ref, size, z)
        im = plate.copy()
        im.paste(pic.resize(size, Image.Resampling.BICUBIC, box=box), (x, 0))
        faces = face_boxes(ref, box, size, (x, 0), pic=pic)
        if sc.get("highlight") and faces:
            f = faces[0]
            cx, cy = (f[0] + f[2]) / 2, (f[1] + f[3]) / 2 - 0.22 * (f[3] - f[1])
            rx, ry = 0.62 * (f[2] - f[0]), 0.72 * (f[3] - f[1])
            ImageDraw.Draw(im, "RGBA").ellipse((cx - rx, cy - ry, cx + rx, cy + ry),
                                               outline=(245, 184, 46, 200), width=6)
        return im, faces, ((0, x) if side == "right" else (w, W))
    return frame


def still(ctx, sc):
    ref = sc["shots"][0]
    pic = photo(ctx, ref)
    fit = ref.get("fit", "cover")
    moving = sc.get("push")
    place_x = sc.get("place_x")
    side = sc.get("photo_side", "right")
    text = sc["text"]
    if sc["row"] == 14:
        return a1_view(pic, ref, sc, side, 940)
    if fit == "tall" and not text:
        fit = "cover"
    if fit == "tall":
        return a1_view(pic, ref, sc, side)
    if fit == "contain":
        bg = V.blur(pic)
        k = min(W / pic.width, H / pic.height)
        size = (round(pic.width * k), round(pic.height * k))
        def frame(p):
            z = 1 + 0.04 * ease_flip(p) if moving else 1
            box = window(pic, ref, size, z)
            im = bg.copy()
            x, y = (W - size[0]) // 2, (H - size[1]) // 2
            im.paste(pic.resize(size, Image.Resampling.BICUBIC, box=box), (x, y))
            return im, face_boxes(ref, box, size, (x, y), pic=pic), None
    else:
        def frame(p):
            z = 1 + 0.04 * ease_flip(p) if moving else 1
            box = window(pic, ref, (W, H), z, place_x)
            im = pic.resize((W, H), Image.Resampling.BICUBIC, box=box)
            return im, face_boxes(ref, box, (W, H), pic=pic), None
    if text and sc["row"] not in QUOTE_BOTTOM:
        if sc["row"] in QUOTE_SIDE:
            return a1_view(pic, ref, sc, side, 1000)
        bad = False
        for p in (0.0, 0.5, 1.0):
            _, faces, _ = frame(p)
            if text.startswith("«"):
                bad |= hits(quote_bottom_rect(text), heads_of(faces)) > 0
            else:
                bad |= label_spot(sc, faces)[2] > 0
        if bad:
            return a1_view(pic, ref, sc, side, 1000)
    return frame


def shots(ctx, sc):
    view = still(ctx, sc)
    cache = {}

    def render(t):
        show = t >= sc["caption_at"] or sc.get("_side")
        if show in cache:
            return cache[show]
        im, faces, side = view(t / (sc["end"] - sc["start"]))
        if side and not sc.get("_side"):
            sc["_side"] = True
            show = True
        if show and sc["text"]:
            if side:
                side_text(im, sc["text"], *side, lines=NUMBER.get(sc["row"]))
            elif sc["text"].startswith("«") or sc["row"] in QUOTE_BOTTOM:
                draw_quote_bottom(im, sc["text"])
            else:
                place_label(im, sc, faces)
        if not sc.get("push"):
            cache[show] = im
        return im
    return render


def split(ctx, sc):
    """Kiểu 5/6: hai ảnh riêng, khung kem, cách xa, chữ dưới mỗi ảnh."""
    plate = background().copy()
    fw, fh, gap, border, top = 800, 760, 90, 6, 110
    x = (W - 2 * fw - gap) // 2
    d = ImageDraw.Draw(plate)
    slots = []
    for ref in sc["shots"][:2]:
        pic = photo(ctx, ref)
        d.rectangle((x - border, top - border, x + fw + border, top + fh + border), WHITE)
        plate.paste(cover(pic, ref, (fw, fh)), (x, top))
        slots.append(x)
        x += fw + gap
    full = plate.copy()
    for x0, lab in zip(slots, sc["text"].split(" | ")):
        big, _, small = lab.partition(" · ")
        if small.strip().isdigit():
            big, small = lab, ""
        V.write(full, (x0 + fw / 2, top + fh + 34), big, 64, 800, GOLD, "mt")
        if small:
            V.write(full, (x0 + fw / 2, top + fh + 120), small, 48, 0, CREAM, "mt")
    return lambda t: full if t >= sc["caption_at"] else plate


def card(ctx, sc):
    """Kiểu 13: tưởng niệm, ảnh đen trắng ngay từ đầu cảnh."""
    pic = ImageOps.autocontrast(ImageOps.grayscale(photo(ctx, sc)), cutoff=1).convert("RGB")
    base = background().copy()
    base.paste(cover(pic, sc, (960, H)), (960, 0))
    name, years = sc["text"].split(" · ")
    size = 104 if V.metrics(name, 104, 800)[2] <= 760 else 79
    V.write(base, (110, 415), name, size, 800, WHITE, "lt")
    ImageDraw.Draw(base).rectangle((115, 565, 295, 574), GOLD)
    V.write(base, (110, 618), years, 78 if size == 104 else 55, 700, CREAM, "lt")
    return lambda t: base


def note(sc):
    """Kiểu 12: ghi chú người kể, chữ nghiêng to trên nền bê tông."""
    im = background().copy()
    size = 92
    rows = balanced(sc["text"], size, -1, 1400)
    while len(rows) > 3 and size > 64:
        size -= 6; rows = balanced(sc["text"], size, -1, 1400)
    y = (H - len(rows) * size * 1.3) / 2 + 20
    ImageDraw.Draw(im).rectangle((W / 2 - 60, y - 70, W / 2 + 60, y - 62), GOLD)
    for r in rows:
        V.write(im, (W / 2, y), r, size, -1, WHITE, "mt")
        y += size * 1.3
    return lambda t: im


def build(ctx, sc, opening):
    lay = sc["layout"]
    r = sc["row"]
    if r in (1, 2) or lay not in ("shots", "poster", "split", "name_card", "memoriam", "note"):
        return _orig_build(ctx, sc, opening)
    if lay in ("name_card",):
        # thẻ vai: dùng thẻ cũ nhưng ảnh phủ kín nửa phải, đặt theo mặt
        orig_fit = ImageOps.fit
        def fit(img, size, *a, **k):
            if size == (998, H):
                return cover(img, sc, size)
            return orig_fit(img, size, *a, **k)
        ImageOps.fit = fit
        try:
            render = V.card(ctx, dict(sc, contain=False))
        finally:
            ImageOps.fit = orig_fit
    elif lay == "note":
        render = note(sc)
    elif lay == "memoriam":
        render = card(ctx, sc)
    elif lay == "split":
        render = split(ctx, sc)
    else:
        render = shots(ctx, sc)

    def frame(t, duration):
        if sc.get("flash") and round(t * 30) < 2:
            return Image.new("RGB", (W, H), "white")
        im = render(t)
        if lay in ("name_card", "memoriam") and duration > 7 and t < 1.4:
            return Image.blend(background(), im, ease_flip(t / 1.4))
        return im
    return frame
