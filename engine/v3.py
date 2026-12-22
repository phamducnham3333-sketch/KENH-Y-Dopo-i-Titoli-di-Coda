"""Concrete layouts. Dimensions and type sizes are in 1080p coordinates."""

import json
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps
from .brand import BRAND_DIR, ROOT, W, H, ease

brand = Path(BRAND_DIR)
style = json.loads((brand / "v3.json").read_text())
INK, WHITE, CREAM, GOLD = (style[k] for k in ("ink", "main", "secondary", "accent"))


@lru_cache
def background():
    im = Image.open(Path(ROOT) / "docs/quy-chuan-v3/nen_be_tong.jpg").convert("RGB")
    return ImageEnhance.Brightness(ImageOps.fit(im, (W, H))).enhance(
        style["brightness"]
    )


@lru_cache
def font(size, face):
    if size < 44:
        raise ValueError("v3 minimum 44 px")
    f = ImageFont.truetype(str(brand / "fonts" / style["fonts"][face]), size)
    if face != "label":
        f.set_variation_by_axes([400 if face == "italic" else 800, 90, 48])
    return f


def box(im, text, x, y, size, limit, face="title", color=WHITE, left=False, pad=18):
    f = font(size, face)
    a, b, c, d = f.getbbox(text, features=["lnum"])
    tile = Image.new("RGB", (c - a + 2 * pad, d - b + pad + 10), INK)
    ImageDraw.Draw(tile).text((pad - a, (pad + 10) // 2 - b), text, font=f, fill=color)
    if tile.width > limit:
        tile = tile.resize((limit, tile.height), Image.Resampling.LANCZOS)
    im.paste(tile, (int(x if left else x - tile.width / 2), int(y - tile.height / 2)))


def photo(ctx, ref):
    im = ctx.image(ref["image"])
    if ref.get("crop"):
        im = im.crop(tuple(v * s for v, s in zip(ref["crop"], im.size * 2)))
    return im


def framed(im, pic, x, y, w, h, fit=False):
    size = (w - 10, h - 10)
    pic = (ImageOps.fit if fit else ImageOps.contain)(
        pic, size, Image.Resampling.LANCZOS
    )
    pic = ImageOps.expand(pic, 5, WHITE)
    pt = (x - pic.width // 2, y - pic.height // 2)
    im.paste(pic, pt)
    return (*pt, pic.width, pic.height)


def grid(ctx, im, sc, old, t):
    box(im, sc["text"], 960, 53, 70, 1700, color=GOLD)
    for i, ref in enumerate(old):
        x, y = 345 + 615 * (i % 3), 250 + 473 * (i // 3)
        k = [0, 1, 2, 3, None, 4][i]
        p = (
            0
            if k is None or sc["layout"] == "ensemble"
            else min(1, max(0, (t - 0.24 - k * 0.88) / 0.54))
        )
        src = sc["shots"][k] if p >= 0.5 else ref
        tile = Image.new("RGB", (308, 278))
        framed(tile, photo(ctx, src), 154, 139, 308, 278, True)
        w = max(2, round(308 * abs(1 - 2 * ease_flip(p))))
        im.paste(tile.resize((w, 278)), (x - w // 2, y - 139))
        box(im, ref["people"][0], x, y + 182, 72, 592, pad=7)
        box(im, ref["role"], x, y + 268, 104, 592, color=GOLD, pad=5)


def ease_flip(p):
    return p * p * (3 - 2 * p)


def card(ctx, im, sc, t):
    pic = photo(ctx, sc)
    if sc["layout"] == "memoriam":
        name, years = sc["text"].split(" · ")
        framed(im, pic, 1390, 540, 750, 870)
        box(im, name, 128, 470, 104, 840, left=True)
        ImageDraw.Draw(im).rectangle((130, 565, 310, 574), GOLD)
        box(im, years, 128, 663, 78, 800, color=CREAM, left=True)
    else:
        im.paste(ImageOps.fit(pic, (998, H)), (922, 0))
        heading, role, name = sc["text"].split(" · ")
        x = 65 - round(40 * (1 - ease(t / 0.5)))
        box(im, heading, x, 335, 50, 800, "label", CREAM, True)
        box(im, role, x, 470, 150, 800, color=GOLD, left=True)
        ImageDraw.Draw(im).rectangle((x + 4, 590, x + 210, 600), GOLD)
        box(im, name, x, 710, 96, 800, left=True)


def caption(im, sc):
    text = sc["text"]
    if not text:
        return
    if text.startswith("«"):
        quote, by = text.split(" — ")
        box(im, quote, 960, 864, 64, 1760, "italic")
        box(im, "— " + by, 960, 950, 52, 1680, "label", CREAM)
    else:
        loc = sc.get("location")
        box(
            im,
            text,
            100 if loc else 960,
            918,
            72,
            1720,
            "title" if sc.get("title") else "label",
            WHITE,
            bool(loc),
            26,
        )
        if loc:
            ImageDraw.Draw(im).rectangle((92, 864, 101, 972), GOLD)


def push(pic, progress):
    scale = 2 / (1 + 0.04 * progress)
    dx, dy = ((2 - scale) * d / 2 for d in (W, H))
    return pic.transform(
        (W, H),
        Image.Transform.AFFINE,
        (scale, 0, dx, 0, scale, dy),
        Image.Resampling.BICUBIC,
    )


def build(ctx, sc, opening):
    if sc.get("revision") == 2:
        from .vacanze import build as revised
        return revised(ctx, sc, opening)
    lay = sc["layout"]
    text = sc["text"]
    refs = sc["shots"]
    zoom = sc.get("push")
    cache = {}

    def frame(t, duration):
        if sc.get("flash") and round(t * 30) < 2:
            return Image.new("RGB", (W, H), "white")
        if lay == "name_card":
            ctx.sfx(("card", sc["row"]), "whoosh", t - 0.1)
        intro = t < sc.get("intro_photo", 0)
        show = t >= sc.get("caption_at", 0)
        tail = sc.get("tail_text") and t >= sc["caption_at"]
        key = (intro, show, tail, lay == "note" and t >= duration / 2)
        dynamic = zoom or lay in ("flip", "bell") or (lay == "name_card" and t < 0.5)
        if not dynamic and key in cache:
            return cache[key]
        im = background().copy()
        if lay in ("ensemble", "flip"):
            grid(ctx, im, sc, opening, t)
        elif lay in ("name_card", "memoriam"):
            card(ctx, im, sc, t)
        elif lay == "map":
            draw_map(im, sc)
        elif lay == "bell":
            bell(im, text, t)
        elif lay == "split":
            for i, (ref, part) in enumerate(zip(refs, text.split(" | "))):
                if i and not show:
                    continue
                x = 480 + 960 * i
                framed(im, photo(ctx, ref), x, 461, 895, 688)
                box(im, part, x, 899, 65, 900)
            ImageDraw.Draw(im).rectangle((955, 80, 964, 990), GOLD)
        elif (lay == "note" and not intro) or tail:
            words = text.split()
            mid = min(
                range(1, len(words)),
                key=lambda i: abs(len(" ".join(words[:i])) - len(text) / 2),
            )
            if tail:
                caption_center(im, text)
            else:
                box(im, " ".join(words[:mid]), 960, 466, 86, 1700, "italic")
                if duration <= 7 or t >= duration / 2:
                    box(im, " ".join(words[mid:]), 960, 610, 86, 1700, "italic")
        else:
            pic = photo(ctx, refs[0])
            full = (
                not sc.get("framed")
                and lay != "poster"
                and pic.width >= 1000
                and pic.width / pic.height >= 1.3
            )
            if zoom:
                if not full:
                    raise ValueError("push requires a full-width shot")
                if "source" not in cache:
                    cache["source"] = ImageOps.fit(
                        pic, (2 * W, 2 * H), centering=(0.5, 0.14)
                    )
                im = push(cache["source"], t / duration)
            elif full:
                im = ImageOps.fit(pic, (W, H), centering=(0.5, 0.14))
            else:
                h = 790 if text and not intro else 953
                w = min(1620, max(600, int(pic.width * 1.85)))
                x, y, pw, ph = framed(im, pic, 960, 420 if h == 790 else 520, w, h)
                if sc.get("highlight"):
                    ImageDraw.Draw(im).ellipse(
                        (x + 0.22 * pw, y + 0.02 * ph, x + 0.79 * pw, y + 0.68 * ph),
                        outline=GOLD,
                        width=4,
                    )
            if show and not intro:
                caption(im, sc)
        if not dynamic:
            cache[key] = im
        return im

    return frame


def caption_center(im, text):
    box(im, text, 960, 540, 78, 1660, "italic" if text.startswith("«") else "title")


def draw_map(im, sc):
    # Public domain Natural Earth 1:110m admin 0, equirectangular projection.
    italy = sc["map"] == "bergamo"

    def xy(lon, lat):
        if italy:
            return (960 + (lon - 12.5) * 77, 438 - (lat - 41.5) * 68)
        return (960 + lon * 4.85, 458 - lat * 4.9)

    d = ImageDraw.Draw(im)
    for local, ring in json.loads((brand / "natural-earth-110m.json").read_text()):
        if local or not italy:
            d.polygon([xy(*p) for p in ring], CREAM, outline=INK)
    rio, port = xy(-43.17, -22.91), xy(11.21, 42.39)
    points = [xy(9.67, 45.7)] if italy else [rio]
    if sc["map"] == "route":
        points.append(port)
        d.line(points, GOLD, 8)
    for x, y in points:
        d.ellipse((x - 20, y - 20, x + 20, y + 20), GOLD, INK, 5)
    box(im, sc["text"], 960, 915, 84, 1600)


def bell(im, text, t):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((170, 348, 1750, 730), 42, INK, CREAM, 5)
    d.ellipse((230, 431, 448, 649), outline=GOLD, width=10)
    d.ellipse((269, 470, 409, 610), fill=CREAM)
    before, after = text.split(" → ")
    p = ease_flip(min(1, max(0, (t - 4.35) / 0.65)))
    for i, ch in enumerate(before):
        j = after.index(ch)
        x = 860 + 125 * (i + (j - i) * p)
        y = 540 + (1 if j > i else -1) * 98 * 4 * p * (1 - p)
        box(im, ch, x, y, 114, 125, color=GOLD, pad=3)
    if p == 1:
        box(im, text, 960, 835, 66, 1400)
