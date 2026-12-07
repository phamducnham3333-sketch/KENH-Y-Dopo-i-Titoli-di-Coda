"""Bố cục cảnh. Mỗi hàm build_* nhận dict cảnh trong storyboard.json và trả về f(t, dur) -> ảnh RGB 1920×1080.

Các bố cục và luật đã duyệt (07/12/2026):
- shots        : một hay nhiều ảnh lần lượt (chuyển mờ 0,3 s). Ảnh ngang phủ kín; ảnh dọc/nhỏ trên nền nhung, viền ngà, đứng im.
- portrait_text: ảnh dọc kèm chữ; A (ảnh trái, chữ phải) / B (chữ trái, ảnh phải) luân phiên; ảnh đứng im;
                 dòng 1 đánh máy (Lora Medium 92), dòng 2 (Playfair ExtraBold 270) hiện sau khi tiếng gõ dứt.
- counter      : số đếm lớn với tiếng tick; nhãn hiện dần sau khi số dừng, không tiếng.
- then_now     : hai ảnh xưa/nay viền ngà trên nền nhung, trượt vào, nhãn ô bordeaux. Không zoom (tránh rung).
- quote        : câu trích Lora Italic đánh máy giữa màn hình trên ảnh tối.
- versus       : câu hỏi lớn + hai ảnh viền ngà (không chữ "o" giữa), rồi chuyển sang ảnh chung.
- like         : ảnh + nhãn MI PIACE góc phải.
- name_card    : thẻ tên. Ảnh CHỈ có đúng người được nêu tên, viền ngà, nền nhung, đứng im; A/B luân phiên;
                 khối tên + vạch vàng + vai trượt nhẹ từ trái và hiện dần như MỘT khối, MỘT tiếng whoosh.
"""
from PIL import Image, ImageDraw, ImageOps

from . import canvas as cv
from .brand import B, C, H, MOTION, SIZES, W, ease, fade_layer, font, q_gold, text_width, tracked
from .text import rise, typewriter

M = 96
_DESIGN = {}  # design.json của tập đang dựng (render.py nạp)


def _over(base, layer):
    base = base.convert("RGBA")
    base.alpha_composite(layer)
    return base


# ---------------------------------------------------------------- ảnh đơn
def shot_fn(ctx, spec):
    im = cv.crop_rel(ctx.image(spec["image"]), spec.get("crop"))
    if spec.get("fill") and not cv.fits_cover(im.size):  # ảnh dọc/vuông đủ nét: cắt khung 16:9 quanh mặt để tràn màn hình
        w, h = im.size
        ch = min(h, round(w * 9 / 16))
        y0 = round(max(0, min(h - ch, spec.get("focus", 0.35) * h - ch / 2)))
        im = im.crop((0, y0, w, y0 + ch))
    small = cv.is_small(im.size)
    cover_ok = cv.fits_cover(im.size)
    kind = spec.get("move") or (ctx.next_move(spec["image"]) if cover_ok else None)
    amp = MOTION["amp_small"] if small else MOTION["amp_large"]
    base = (cv.cover(im, 0.5 if spec.get("fill") else spec.get("focus", 0.5)) if cover_ok else
            cv.on_velvet(im, tuple(spec.get("center", (W / 2, H / 2))), tuple(spec.get("box", (W - 300, H - 180)))))
    bw = spec.get("bw")  # chỉ cho người đã mất; preflight kiểm tra

    def f(t, dur):
        if not cover_ok or dur < MOTION["min_move_sec"]:
            img = base.copy()
        else:
            img = cv.move(base, t, dur, kind, amp)
        if bw:
            from PIL import ImageOps as _o
            g = _o.grayscale(img).convert("RGB")
            img = Image.blend(img, g, max(0.0, min(1.0, (t - 0.5) / 2.5)))
        return img
    return f


def seq(parts, fade=None):
    fade = MOTION["crossfade_sec"] if fade is None else fade
    fade = _DESIGN.get("crossfade_sec", fade)
    tot = sum(s for _, s in parts)

    def f(t, dur):
        edges, acc = [], 0
        for fn, s in parts:
            edges.append((acc, acc + dur * s / tot, fn))
            acc += dur * s / tot
        for k, (a, b, fn) in enumerate(edges):
            if a <= t < b or k == len(edges) - 1:
                img = fn(t - a, b - a)
                if k > 0 and t - a < fade:
                    pa, pb, pfn = edges[k - 1]
                    img = Image.blend(pfn(pb - pa, pb - pa).convert("RGB"), img.convert("RGB"), (t - a) / fade)
                return img
    return f


def build_shots(ctx, sc):
    return seq([(shot_fn(ctx, s), s.get("share", 1)) for s in sc["shots"]])


# ---------------------------------------------------------------- ảnh dọc + chữ
def build_portrait_text(ctx, sc):
    im = cv.crop_rel(ctx.image(sc["image"]), sc.get("crop"))
    side = sc.get("side") or ctx.next_side()
    cx = 560 if side == "A" else W - 560
    zone = (cx + 360, W - 80) if side == "A" else (80, cx - 360)
    zc, yc = (zone[0] + zone[1]) / 2, H / 2
    parts = sc["text"].split(" ")
    l1, l2 = (sc["line1"], sc["line2"]) if "line1" in sc else (" ".join(parts[:-1]), parts[-1])
    f1, f2 = font("text", SIZES["portrait_line1"]), font("display", SIZES["portrait_line2"])
    still = cv.on_velvet(im, (cx, yc), (700, 900)).convert("RGBA")
    d0 = ImageDraw.Draw(still)
    w1, w2 = text_width(d0, l1, f1, 6), d0.textlength(l2, font=f2)
    cps, at = B["typewriter_cps"]["portrait"], sc.get("at", 0.15)
    gap = B["sfx"]["gap_after_line_sec"]

    def f(t, dur):
        img = still.copy()
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        typewriter(ctx, d, (zc - w1 / 2, yc - 110), l1, f1, C["ivory"], t - at, cps=cps, tracking=6)
        t2 = t - at - len(l1) / cps - gap  # đợi tiếng gõ dứt hẳn rồi mới hiện dòng lớn
        p = ease(t2 / 0.4)
        d.rectangle([zc - 110 * p, yc - 72, zc + 110 * p, yc - 66], fill=C["gold_box"])
        img.alpha_composite(lay)
        img.alpha_composite(rise(ctx, (zc - w2 / 2, yc + 170), l2, f2, C["gold"], t2 - 0.1, per=0.09))
        return img.convert("RGB")
    return f


# ---------------------------------------------------------------- số đếm
def build_counter(ctx, sc):
    target, label = int(sc["target"]), sc["label"]
    land = sc.get("land_sec", 1.65)  # số dừng đúng lúc tiếng tick dứt

    def f(t, dur):
        img = cv.velvet()
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        p = ease((t - 0.1) / (land - 0.1))
        n = target if p >= 1 else int(round(target * p / 1000) * 1000)
        if t > 0:
            ctx.sfx(("tick", target), "tick", t)
        d.text((W / 2, 580), f"{n:,}".replace(",", "."), font=font("display", SIZES["counter_number"]),
               fill=C["gold"], anchor="ms")
        lab = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        tracked(ImageDraw.Draw(lab), (W / 2, 690), label, font("text", SIZES["counter_label"]), C["ivory"], 8, align="c")
        layer.alpha_composite(fade_layer(lab, ease((t - land - 0.1) / 0.4)))  # không tiếng
        return _over(img, fade_layer(layer, ease(t / 0.3))).convert("RGB")
    return f


# ---------------------------------------------------------------- xưa / nay
def build_then_now(ctx, sc):
    half, th = (W - 2 * 120 - 80) // 2 - 20, 820
    tiles = []
    for key in ("old", "new"):
        s = sc[key]
        im = cv.crop_rel(ctx.image(s["image"]), s.get("crop"))
        tiles.append(cv.ivory_border(cv.tile(im, (half, th), tuple(s.get("focus2", (0.5, 0.35))))).convert("RGBA"))
    labels = sc.get("labels", ["", "OGGI"])
    fnt = font("text", SIZES["label"])

    def f(t, dur):
        img = cv.velvet().convert("RGBA")
        for k, (tl, lab) in enumerate(zip(tiles, labels)):
            start = 0.0 if k == 0 else dur * 0.42
            p = ease((t - start) / 0.6)
            if p <= 0:
                continue
            x = 120 + k * (half + 100) + int((1 - p) * (220 if k else -220))
            img.alpha_composite(fade_layer(tl, p), (x, 110))
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dl = ImageDraw.Draw(lay)
            tw = text_width(dl, lab, fnt, 6)
            y1 = 110 + th + 10
            dl.rectangle([x, y1 - 96, x + tw + 64, y1], fill=C["bordeaux"] + (240,))
            dl.rectangle([x, y1 - 100, x + tw + 64, y1 - 96], fill=C["gold"] + (255,))
            tracked(dl, (x + 32, y1 - 30), lab, fnt, C["ivory"], 6)
            img.alpha_composite(fade_layer(lay, p))
        return img.convert("RGB")
    return f


# ---------------------------------------------------------------- câu trích
def build_quote(ctx, sc):
    im = cv.crop_rel(ctx.image(sc["image"]), sc.get("crop"))
    cover_ok = cv.fits_cover(im.size)
    base = cv.cover(im, sc.get("focus", 0.5)) if cover_ok else cv.on_velvet(im)
    text, qf = sc["text"], font("text_italic", SIZES["quote"])
    cps = B["typewriter_cps"]["quote"]

    def f(t, dur):
        img = cv.move(base, t, dur, "zoom_in", MOTION["amp_large"]) if cover_ok and dur >= MOTION["min_move_sec"] else base.copy()
        img = Image.blend(img, Image.new("RGB", (W, H), C["ink"]), 0.5)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        qw = d.textlength(text, font=qf)
        typewriter(ctx, d, (W / 2 - qw / 2, H / 2 + 30), text, qf, C["ivory"], t - 0.2, cps=cps)
        d.line([W / 2 - 110, H / 2 + 74, W / 2 + 110, H / 2 + 74], fill=C["gold"], width=4)
        return _over(img, layer).convert("RGB")
    return f


# ---------------------------------------------------------------- câu hỏi hai ảnh
def build_versus(ctx, sc):
    cw, ch = 600, 680
    tiles = [cv.ivory_border(cv.tile(cv.crop_rel(ctx.image(s["image"]), s.get("crop")), (cw, ch))).convert("RGBA")
             for s in (sc["left"], sc["right"])]
    labels, title, split = sc["labels"], sc["title"], sc.get("split", 0.58)
    after = shot_fn(ctx, dict(sc["after"], move=sc["after"].get("move", "pan_right")))
    tf, lf = font("display", SIZES["title"]), font("text", SIZES["grid_label"])

    def title_layer(t):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        tracked(ImageDraw.Draw(lay), (W / 2, 140), title, tf, C["ivory"], 3, align="c", colors=q_gold)
        return fade_layer(lay, ease(t / 0.5))

    def grid(t):
        img = cv.velvet().convert("RGBA")
        x0 = (W - 2 * cw - 90) / 2
        for k, tl in enumerate(tiles):
            p = ease((t - 0.3 - k * 1.2) / 0.5)
            if p <= 0:
                continue
            x = int(x0 + k * (cw + 90)) - 6
            img.alpha_composite(fade_layer(tl, p), (x, 200 + int((1 - p) * 40)))
            lab = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(lab).text((x + 6 + cw / 2, 200 + ch + 90), labels[k], font=lf, fill=C["ivory"], anchor="ms")
            img.alpha_composite(fade_layer(lab, p))
        img.alpha_composite(title_layer(t))
        return img.convert("RGB")

    def f(t, dur):
        ts = dur * split
        if t < ts:
            return grid(t)
        tt = t - ts
        img = _over(after(tt, dur - ts), cv.gradient(0.6, 0.0))
        img.alpha_composite(title_layer(99))
        img = img.convert("RGB")
        if tt < 0.3:
            img = Image.blend(grid(ts - 0.001), img, tt / 0.3)
        return img
    return f


# ---------------------------------------------------------------- nhãn thích
def build_like(ctx, sc):
    inner = build_shots(ctx, sc)
    fnt = font("text", SIZES["badge"])
    txt, at = sc.get("badge", "MI PIACE"), sc.get("at", 1.0)

    def f(t, dur):
        img = inner(t, dur)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        x1, y0 = W - M, 70
        tw = text_width(d, txt, fnt, 4)
        x0 = x1 - tw - 130
        d.rounded_rectangle([x0, y0, x1, y0 + 80], radius=40, fill=C["bordeaux"] + (235,), outline=C["gold"] + (255,), width=3)
        cx, cy = x0 + 50, y0 + 42
        d.rounded_rectangle([cx - 20, cy - 4, cx + 14, cy + 22], radius=6, fill=C["gold"])
        d.rectangle([cx - 30, cy - 2, cx - 24, cy + 22], fill=C["gold"])
        d.polygon([(cx - 14, cy - 2), (cx - 4, cy - 26), (cx + 4, cy - 24), (cx + 2, cy - 2)], fill=C["gold"])
        tracked(d, (x0 + 84, y0 + 55), txt, fnt, C["ivory"], 4)
        return _over(img, fade_layer(lay, ease((t - at) / 0.4))).convert("RGB")
    return f


# ---------------------------------------------------------------- thẻ tên
def build_name_card(ctx, sc):
    size = (560, 700)
    side = sc.get("side") or ctx.next_side()
    im = cv.crop_rel(ctx.image(sc["image"]), sc.get("crop"))
    base = cv.velvet().convert("RGBA")
    fx = 260 if side == "A" else W - 260 - size[0]
    fy = (H - size[1]) // 2
    base.alpha_composite(cv.ivory_border(cv.tile(im, size, (0.5, 0.3))).convert("RGBA"), (fx - 10, fy - 10))
    tx, align = (fx + size[0] + 120, "l") if side == "A" else (fx - 120, "r")
    yc = H // 2
    name, role = sc["name"], sc["role"]
    room = (W - 100 - tx) if align == "l" else (tx - 100)
    px = SIZES["name"]
    probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    while px > 64 and probe.textlength(name, font=font("display", px)) > room:
        px -= 2  # tên dài thì thu nhỏ cho vừa, không bao giờ tràn màn hình
    fn, fr = font("display", px), font("text", SIZES["role"])
    anchor = "ls" if align == "l" else "rs"
    blk = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(blk)
    d.text((tx, yc - 40), name, font=fn, fill=C["gold"], anchor=anchor)
    x0, x1 = (tx, tx + 160) if align == "l" else (tx - 160, tx)
    d.rectangle([x0, yc - 6, x1, yc - 2], fill=C["gold_box"])
    d.text((tx, yc + 70), role, font=fr, fill=C["ivory"], anchor=anchor)

    def f(t, dur):
        img = base.copy()
        tt = t - sc.get("at", 0.3)
        if tt > 0:
            ctx.sfx(("card", name), "whoosh", tt)
        p = ease(tt / 0.5)
        if p > 0:
            dx = int((1 - p) * 40)  # bắt đầu lệch trái 40 px rồi trượt về đúng chỗ
            moved = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            moved.paste(blk.crop((dx, 0, W, H)), (0, 0))
            img.alpha_composite(fade_layer(moved, p))
        return img.convert("RGB")
    return f


# ---------------------------------------------------------------- chữ đè lên ảnh (tập 3)
def _tag(ctx, t, text, fnt, at):
    """Nhãn thông tin ở vùng phụ đề (giữa, sát đáy): hộp bordeaux mở từ giữa ra, chữ ngà đánh máy, vạch vàng dưới.
    Chủ kênh 07/12: đặt ở chỗ phụ đề cho khỏi che mặt người."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    tw = text_width(d, text, fnt, 6)
    p = ease((t - at) / 0.35)
    if p <= 0:
        return lay
    # hộp mở ra từ mép trái chữ và dài theo phần chữ đã gõ (chủ kênh 07/12: không vẽ hộp rỗng dài trước chữ)
    cps = B["typewriter_cps"]["portrait"]
    n = max(0, min(len(text), int((t - at - 0.3) * cps)))
    typed = text_width(d, text[:n], fnt, 6) if n else 0
    x0 = W / 2 - tw / 2 - 32
    bw = max(64 * p, typed + 64)
    y0 = H - 205
    d.rectangle([x0, y0, x0 + bw, y0 + 88], fill=C["bordeaux"] + (235,))
    d.rectangle([x0, y0 + 88, x0 + bw, y0 + 93], fill=C["gold_box"] + (255,))
    typewriter(ctx, d, (W / 2 - tw / 2, y0 + 62), text, fnt, C["ivory"], t - at - 0.3,
               cps=cps, tracking=6)
    return lay


def _band(ctx, t, text, fnt, at):
    """Dải bordeaux dưới màn hình, chữ ngà (số vàng) đánh máy giữa dải."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    p = ease((t - at) / 0.35)
    if p <= 0:
        return lay
    y0, y1 = H - 210, H - 110
    d.rectangle([0, y0, W, y1], fill=C["bordeaux"] + (int(235 * p),))
    d.rectangle([W / 2 - 80 * p, y0 - 5, W / 2 + 80 * p, y0], fill=C["gold_box"] + (255,))
    tw = text_width(d, text, fnt, 6)
    typewriter(ctx, d, (W / 2 - tw / 2, y1 - 32), text, fnt, C["ivory"], t - at - 0.3,
               cps=B["typewriter_cps"]["portrait"], tracking=6)
    return lay


def _question(ctx, t, text, fnt, at):
    """Câu hỏi lớn giữa màn hình, dấu ? vàng, trồi lên kèm một whoosh."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    tw = text_width(d, text, fnt, 3)
    if t - at > 0:
        ctx.sfx(("q", text), "whoosh", t - at)
    p = ease((t - at) / 0.5)
    if p > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dg = ImageDraw.Draw(g)
        tracked(dg, (W / 2, H / 2 + 20 + (1 - p) * 30), text, fnt, C["ivory"], 3, align="c", colors=q_gold)
        dg.rectangle([W / 2 - 110 * p, H / 2 + 70, W / 2 + 110 * p, H / 2 + 75], fill=C["gold_box"])
        lay.alpha_composite(fade_layer(g, p))
    return lay


def build_caption(ctx, sc):
    """Ảnh (theo luật shots) + chữ: style tag (góc trên trái), band (dải dưới), question (câu hỏi lớn)."""
    style, text, at = sc.get("style", "band"), sc["text"], sc.get("at", 0.4)
    if style == "tag":  # ảnh/poster đóng khung nằm gọn phía trên nhãn, nhãn không bao giờ đè lên khung (chủ kênh 07/12)
        room = {"center": (W / 2, (H - 235) / 2 + 10), "box": (W - 300, H - 280)}
        def _room(s_):
            im_ = cv.crop_rel(ctx.image(s_["image"]), s_.get("crop"))
            framed = not (cv.fits_cover(im_.size) or s_.get("fill"))
            return dict(room, **s_) if framed else s_
        sc = dict(sc, shots=[_room(s_) for s_ in sc["shots"]]) if "shots" in sc else _room(sc)
    if style == "band":  # ảnh trên nền nhung nằm gọn phía trên dải chữ, không bị dải che
        room = {"center": (W / 2, (H - 230) / 2 + 10), "box": (W - 300, H - 330)}
        sc = dict(sc, shots=[dict(room, **s) for s in sc["shots"]]) if "shots" in sc else dict(room, **sc)
    inner = build_shots(ctx, sc) if "shots" in sc else shot_fn(ctx, sc)
    if style == "question":
        fnt = font("display", SIZES["title"] + 32)
    else:
        fnt = font("text", SIZES["label"])

    shares = [x.get("share", 1) for x in sc["shots"]] if "shots" in sc else [1]
    k = max(0, min(len(shares) - 1, sc.get("text_row", sc.get("row", 0)) - sc.get("row", 0)))
    t_from, t_to = sum(shares[:k]) / sum(shares), sum(shares[:k + 1]) / sum(shares)  # chữ chỉ nằm trong dòng của nó

    def f(t, dur):
        img = inner(t, dur)
        t0, t1 = t_from * dur, t_to * dur
        if not (t0 <= t < t1 + 0.4):
            return img.convert("RGB")
        out = (1 - ease((t - (t1 - 0.35)) / 0.35)) if t1 < dur - 0.01 else 1.0
        t = t - t0
        if style == "question":
            img = Image.blend(img.convert("RGB"), Image.new("RGB", (W, H), C["ink"]), 0.55 * max(0.0, min(1.0, out)))
            lay = _question(ctx, t, text, fnt, at)
        elif style == "tag":
            lay = _tag(ctx, t, text, fnt, at)
        else:
            lay = _band(ctx, t, text, fnt, at)
        if out < 1:
            lay = fade_layer(lay, max(0.0, out))
        return _over(img, lay).convert("RGB")
    return f


# ---------------------------------------------------------------- lưới ô ảnh
def build_grid(ctx, sc):
    """Tiêu đề + 2–4 ô ảnh viền ngà, hiện lần lượt (mỗi ô một whoosh, cách nhau ≥ 1 s), rồi giữ cả lưới. Ảnh đứng im."""
    items = sc["tiles"]
    n = len(items)
    gap = 60
    cw = min(380, (W - 2 * M - gap * (n - 1)) // n)
    ch = int(cw * 1.2)
    tiles = [cv.ivory_border(cv.tile(cv.crop_rel(ctx.image(s["image"]), s.get("crop")), (cw, ch))).convert("RGBA")
             for s in items]
    lf = font("text", SIZES["grid_label"])
    px = SIZES["title"]
    probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    while px > 56 and text_width(probe, sc.get("title", ""), font("display", px), 3) > W - 2 * M:
        px -= 2  # tiêu đề dài thì thu nhỏ cho vừa
    tf = font("display", px)
    step, first = sc.get("step", 1.5), sc.get("first", 0.9)
    x0 = (W - n * cw - (n - 1) * gap) / 2
    block = 120 + ch + 120  # tiêu đề + ô + nhãn
    y0 = (H - block) // 2 + 120
    ty = y0 - 80

    def f(t, dur):
        img = cv.velvet().convert("RGBA")
        if sc.get("title"):
            if t > 0.15:
                ctx.sfx(("gtitle", sc["title"]), "whoosh", t - 0.15)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            tracked(ImageDraw.Draw(lay), (W / 2, ty), sc["title"], tf, C["ivory"], 3, align="c", colors=q_gold)
            img.alpha_composite(fade_layer(lay, ease((t - 0.15) / 0.5)))
        for k, (tl, s) in enumerate(zip(tiles, items)):
            tt = t - first - k * step
            if tt > 0:
                ctx.sfx(("tile", k, s["image"]), "whoosh", tt)
            p = ease(tt / 0.5)
            if p <= 0:
                continue
            x = int(x0 + k * (cw + gap)) - 10
            img.alpha_composite(fade_layer(tl, p), (x, y0 + int((1 - p) * 40)))
            if s.get("label"):
                lab = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                ImageDraw.Draw(lab).text((x + 10 + cw / 2, y0 + ch + 100), s["label"], font=lf, fill=C["ivory"], anchor="ms")
                img.alpha_composite(fade_layer(lab, p))
        return img.convert("RGB")
    return f


# ---------------------------------------------------------------- tưởng niệm (chỉ người đã mất)
def build_memoriam(ctx, sc):
    """Ảnh chuyển dần sang đen trắng, nhãn IN MEMORIA góc phải trên, tên vàng + dòng phụ ngà góc dưới trái.
    Preflight chặn nếu người trong ảnh còn sống. Nhạc nền tự hạ xuống 0.07 trong cảnh này."""
    im0 = cv.crop_rel(ctx.image(sc["image"]), sc.get("crop"))
    framed = not (cv.fits_cover(im0.size) or sc.get("fill"))
    spec = dict(sc, bw=True)
    if framed:  # chủ kênh 07/12: ảnh đóng khung nằm bên phải, chữ nằm cạnh ảnh, không bao giờ đè lên ảnh
        spec.update(center=(W * 0.70, H / 2), box=(760, 880))
    inner = shot_fn(ctx, spec)
    name, sub = sc.get("name"), sc.get("sub")
    lf, fs = font("text", SIZES["label"]), font("text", SIZES["role"])
    max_w = (W * 0.70 - 380 - 60) - (M + 40) if framed else W - 2 * M
    size = SIZES["name"]
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    while size > 64 and name and probe.textlength(name, font=font("display", size)) > max_w:
        size -= 4
    fn = font("display", size)

    def f(t, dur):
        img = _over(inner(t, dur), cv.gradient(0.0, 0.75))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        if sc.get("label", "IN MEMORIA"):
            lab = sc.get("label", "IN MEMORIA")
            tw = text_width(d, lab, lf, 10)
            lx, ly = (M + 40, H / 2 - 150) if framed else (W - M - tw, 130)
            typewriter(ctx, d, (lx, ly), lab, lf, C["ivory"], t - 0.6,
                       cps=B["typewriter_cps"]["portrait"], tracking=10)
            pl = ease((t - 0.6 - len(lab) / B["typewriter_cps"]["portrait"]) / 0.4)
            if framed:
                d.rectangle([lx, ly + 20, lx + 120 * pl, ly + 24], fill=C["gold_box"])
            else:
                d.rectangle([W - M - 120 * pl, 150, W - M, 154], fill=C["gold_box"])
        if name:
            blk = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            db = ImageDraw.Draw(blk)
            yb = H / 2 + 70 if framed else H - 190  # đường chân chữ tên
            db.text((M + 40, yb), name, font=fn, fill=C["gold"], anchor="ls")
            db.rectangle([M, yb - 100, M + 8, yb + 90], fill=C["gold_box"])
            if sub:
                db.text((M + 40, yb + 75), sub, font=fs, fill=C["ivory"], anchor="ls")
            lab = sc.get("label", "IN MEMORIA")
            cps = B["typewriter_cps"]["portrait"]
            # tên trượt vào sau khi tiếng gõ IN MEMORIA dứt hẳn
            at = sc.get("name_at", (0.6 + len(lab) / cps + 0.12 + B["sfx"]["gap_after_line_sec"]) if lab else 0.6)
            if t - at > 0:
                ctx.sfx(("mem", name), "whoosh", t - at)
            p = ease((t - at) / 0.5)
            moved = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            moved.paste(blk.crop((int((1 - p) * 40), 0, W, H)), (0, 0))
            lay.alpha_composite(fade_layer(moved, p))
        return _over(img, lay).convert("RGB")
    return f


# ---------------------------------------------------------------- màn hình kết thúc 20 s
def build_end_screen(ctx, sc):
    """Tên kênh + ISCRIVITI, hai ô trống cho phần tử end screen của YouTube (video tiếp theo, video đề xuất),
    một vòng tròn cho nút đăng ký. Ảnh nền (nếu có) mờ và tối. Không chữ tiếng Việt trên video."""
    from PIL import ImageFilter
    if sc.get("image"):
        bg = cv.cover(cv.crop_rel(ctx.image(sc["image"]), sc.get("crop"))).filter(ImageFilter.GaussianBlur(18))
        bg = Image.blend(bg, cv.velvet().convert("RGB"), 0.72)
    else:
        bg = cv.velvet().convert("RGB")
    tf = font("display", SIZES["title"] + 8)
    sf = font("text", SIZES["label"])
    title, sub = sc.get("title", "Dopo i Titoli di Coda"), sc.get("text", "ISCRIVITI • DOPO I TITOLI DI CODA")
    # khung YouTube: video 16:9; đặt theo lưới end screen chuẩn
    bw_, bh_ = 640, 360
    boxes = [(W / 2 - bw_ - 40, 400), (W / 2 + 40, 400)]

    def f(t, dur):
        img = bg.convert("RGBA")
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        if t > 0.2:
            ctx.sfx(("end", title), "whoosh", t - 0.2)
        p = ease((t - 0.2) / 0.6)
        d.text((W / 2, 200 + (1 - p) * 20), title, font=tf, fill=C["gold"], anchor="ms")
        tracked(d, (W / 2, 290), sub, sf, C["ivory"], 8, align="c")
        for x, y in boxes:
            d.rectangle([x, y, x + bw_, y + bh_], fill=C["ink"] + (150,), outline=C["gold_box"] + (200,), width=3)
        d.ellipse([W / 2 - 75, 850, W / 2 + 75, 1000], outline=C["gold_box"] + (220,), width=3)
        return _over(img, fade_layer(lay, p)).convert("RGB")
    return f


BUILDERS = {
    "shots": build_shots,
    "portrait_text": build_portrait_text,
    "counter": build_counter,
    "then_now": build_then_now,
    "quote": build_quote,
    "versus": build_versus,
    "like": build_like,
    "name_card": build_name_card,
    "caption": build_caption,
    "grid": build_grid,
    "memoriam": build_memoriam,
    "end_screen": build_end_screen,
}


def build(ctx, sc):
    if sc["layout"] not in BUILDERS:
        raise ValueError(f"Bố cục không có: {sc['layout']}")
    return BUILDERS[sc["layout"]](ctx, sc)
