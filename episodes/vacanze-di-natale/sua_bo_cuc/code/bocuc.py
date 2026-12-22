"""Bố cục mới (đã duyệt 22/12/2026): ảnh to, không viền.
cover: phủ kín; tall: cao hết khung, chữ to bên cạnh; contain: to hết cỡ đủ mặt trên nền mờ.
Cảnh 1–2 (lưới mở đầu) và đồ hoạ giữ nguyên của engine.vacanze."""
from PIL import Image, ImageDraw, ImageOps
from . import vacanze as V
from .v3 import WHITE, CREAM, GOLD, background, photo, ease_flip
from .brand import W, H

_orig_build = V.build


def window(pic, ref, size, z=1.0, place_x=None):
    """Vùng cắt có tỉ lệ size, lớn nhất trong ảnh, chia z (đẩy nhẹ), đặt tâm theo mặt."""
    w, h = pic.size
    ar = size[0] / size[1]
    ww, wh = (w, w / ar) if w / h < ar else (h * ar, h)
    ww, wh = ww / z, wh / z
    fx, fy = ref.get("fx", 0.5) * w, ref.get("fy", 0.4) * h
    x0 = fx - (place_x if place_x is not None else 0.5) * ww
    y0 = fy - 0.45 * wh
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


def side_text(im, text, x0, x1):
    """Chữ to ở khoảng trống bên cạnh ảnh cao hết khung."""
    if not text:
        return
    limit = x1 - x0 - 120
    if text.startswith("«"):
        line, _, by = text.partition(" — ")
        size = 64
        while size > 48 and len(wrap_all(line, size, -1, limit)) > 3:
            size -= 4
        lines = [(l, size, -1, WHITE) for l in wrap_all(line, size, -1, limit)]
        if by:
            lines.append(("— " + by, 44, 0, CREAM))
    else:
        if " · " in text and V.metrics(text, 84, 900)[2] > limit:
            parts = text.split(" · ")
            size = 84
            while size > 52 and max(V.metrics(l, size, 900)[2] for l in parts) > limit:
                size -= 4
            lines = [(l, size, 900, WHITE) for l in parts]
            total = sum(q * 1.25 for _, q, _, _ in lines); y = H / 2 - total / 2
            for l, q, wt, c in lines:
                V.write(im, ((x0 + x1) / 2, y), l, q, wt, c, "mt"); y += q * 1.25
            return
        size = 84
        while size > 52 and max(V.metrics(l, size, 900)[2] for l in wrap_all(text, size, 900, limit)) > limit:
            size -= 4
        lines = [(l, size, 900, WHITE) for l in wrap_all(text, size, 900, limit)]
    total = sum(s * 1.25 for _, s, _, _ in lines)
    y = H / 2 - total / 2
    for l, s, wt, c in lines:
        V.write(im, ((x0 + x1) / 2, y), l, s, wt, c, "mt")
        y += s * 1.25


def wrap_all(text, size, weight, limit):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if cur and V.metrics(t, size, weight)[2] > limit:
            lines.append(cur); cur = w
        else:
            cur = t
    return lines + [cur]


def band_clear(im, sc, faces):
    """Dải chữ dưới đáy như cũ; nếu chạm mặt thì đưa lên mép trên."""
    text = sc["text"]
    if not text:
        return
    test = Image.new("RGB", (W, H), (0, 0, 0))
    V.band(test, text, right=sc["row"] in (33,), accent=sc["location"])
    bb = test.getbbox()
    hit = bb and any(not (f[2] < bb[0] or f[0] > bb[2] or f[3] < bb[1] or f[1] > bb[3]) for f in faces)
    if hit:
        h = bb[3] - bb[1]
        V.band(im, text, point=(bb[0], 96), accent=sc["location"])
    else:
        V.band(im, text, right=sc["row"] in (33,), accent=sc["location"])


def still(ctx, sc):
    ref = sc["shots"][0]
    pic = photo(ctx, ref)
    fit = ref.get("fit", "cover")
    moving = sc.get("push")
    place_x = sc.get("place_x")
    if fit == "cover":
        def frame(p):
            z = 1 + 0.04 * ease_flip(p) if moving else 1
            box = window(pic, ref, (W, H), z, place_x)
            im = pic.resize((W, H), Image.Resampling.BICUBIC, box=box)
            return im, face_boxes(ref, box, (W, H), pic=pic), None
        return frame
    bg = V.blur(pic)
    if fit == "contain":
        k = min(W / pic.width, H / pic.height)
        size = (round(pic.width * k), round(pic.height * k))
        def frame(p):
            z = 1 + 0.04 * ease_flip(p) if moving else 1
            box = window(pic, ref, size, z)
            im = bg.copy()
            x, y = (W - size[0]) // 2, (H - size[1]) // 2
            im.paste(pic.resize(size, Image.Resampling.BICUBIC, box=box), (x, y))
            return im, face_boxes(ref, box, size, (x, y), pic=pic), None
        return frame
    # tall: cao hết khung; có chữ thì ảnh sát phải, chữ bên trái
    k = H / pic.height
    size = (min(W - 700, round(pic.width * k)), H)
    has_text = bool(sc["text"])
    x = W - size[0] - 40 if has_text else (W - size[0]) // 2

    def frame(p):
        z = 1 + 0.04 * ease_flip(p) if moving else 1
        box = window(pic, ref, size, z)
        im = bg.copy()
        im.paste(pic.resize(size, Image.Resampling.BICUBIC, box=box), (x, 0))
        faces = face_boxes(ref, box, size, (x, 0), pic=pic)
        if sc.get("highlight") and faces:
            f = faces[0]
            cx, cy = (f[0] + f[2]) / 2, (f[1] + f[3]) / 2 - 0.22 * (f[3] - f[1])
            rx, ry = 0.62 * (f[2] - f[0]), 0.72 * (f[3] - f[1])
            ImageDraw.Draw(im, "RGBA").ellipse((cx - rx, cy - ry, cx + rx, cy + ry),
                                               outline=(245, 184, 46, 200), width=6)
        return im, faces, (0, x) if has_text else None
    return frame


def shots(ctx, sc):
    view = still(ctx, sc)
    cache = {}

    def render(t):
        show = t >= sc["caption_at"]
        if show in cache:
            return cache[show]
        im, faces, side = view(t / (sc["end"] - sc["start"]))
        if show and sc["text"]:
            if side:
                side_text(im, sc["text"], *side)
            else:
                band_clear(im, sc, faces)
        if not sc.get("push"):
            cache[show] = im
        return im
    return render


def split(ctx, sc):
    plate = Image.new("RGB", (W, H))
    halves = []
    for i, ref in enumerate(sc["shots"]):
        pic = photo(ctx, ref)
        halves.append(cover(pic, ref, (960, H)))
    labels = sc["text"].split(" | ")
    full = plate.copy()
    for i, h in enumerate(halves):
        full.paste(h, (960 * i, 0))
    ImageDraw.Draw(full).rectangle((955, 0, 964, H), GOLD)
    V.band(full, labels[0], point=(96, 910), accent=True)
    if len(labels) > 1 and labels[1]:
        V.band(full, labels[1], point=(1056, 910), accent=True)
    first = plate.copy()
    first.paste(halves[0], (0, 0))
    first.paste(V.blur(photo(ctx, sc["shots"][1])).crop((960, 0, W, H)), (960, 0))
    ImageDraw.Draw(first).rectangle((955, 0, 964, H), GOLD)
    V.band(first, labels[0], point=(96, 910), accent=True)
    return lambda t: full if t >= sc["caption_at"] else first


def card(ctx, sc):
    pic = photo(ctx, sc)
    if sc["layout"] == "memoriam":
        base = background().copy()
        base.paste(cover(pic, sc, (960, H)), (960, 0))
        name, years = sc["text"].split(" · ")
        size = 104 if V.metrics(name, 104, 800)[2] <= 760 else 79
        V.write(base, (110, 415), name, size, 800, WHITE, "lt")
        ImageDraw.Draw(base).rectangle((115, 565, 295, 574), GOLD)
        V.write(base, (110, 618), years, 78 if size == 104 else 55, 700, CREAM, "lt")
        return lambda t: base
    sc2 = dict(sc, contain=False)
    fn = V.card.__wrapped__(ctx, sc2, pic) if hasattr(V.card, "__wrapped__") else None
    return fn


def build(ctx, sc, opening):
    lay = sc["layout"]
    r = sc["row"]
    if r in (1, 2) or lay not in ("shots", "poster", "split", "name_card", "memoriam"):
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
