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


def _over(base, layer):
    base = base.convert("RGBA")
    base.alpha_composite(layer)
    return base


# ---------------------------------------------------------------- ảnh đơn
def shot_fn(ctx, spec):
    im = cv.crop_rel(ctx.image(spec["image"]), spec.get("crop"))
    small = cv.is_small(im.size)
    cover_ok = cv.fits_cover(im.size)
    kind = spec.get("move") or ctx.next_move()
    amp = MOTION["amp_small"] if small else MOTION["amp_large"]
    base = cv.cover(im, spec.get("focus", 0.5)) if cover_ok else cv.on_velvet(im)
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
    fn, fr = font("display", SIZES["name"]), font("text", SIZES["role"])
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


BUILDERS = {
    "shots": build_shots,
    "portrait_text": build_portrait_text,
    "counter": build_counter,
    "then_now": build_then_now,
    "quote": build_quote,
    "versus": build_versus,
    "like": build_like,
    "name_card": build_name_card,
}


def build(ctx, sc):
    if sc["layout"] not in BUILDERS:
        raise ValueError(f"Bố cục không có: {sc['layout']}")
    return BUILDERS[sc["layout"]](ctx, sc)
