"""Approved second cut of Vacanze, in 1920 × 1080 coordinates."""

from functools import lru_cache
from math import cos, pi, sin
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps
import numpy as np
from .v3 import background, brand, style, WHITE, CREAM, GOLD, INK, photo, ease_flip
from .brand import W, H, ease
from .glyphs import runs


@lru_cache
def typeface(size, weight=0):
    face = "label" if not weight else "italic" if weight == -1 else "title"
    f = ImageFont.truetype(str(brand / "fonts" / style["fonts"][face]), size)
    if weight:
        f.set_variation_by_axes([max(weight, 400), 100, 18])
    return f


def marker(im, n):
    ImageDraw.Draw(im, "RGBA").text(
        (1888, 24),
        str(n),
        font=typeface(28),
        anchor="rt",
        fill=(255, 248, 231, 153),
        stroke_width=2,
        stroke_fill=(22, 21, 19, 153),
    )


def segments(text, size, weight):
    return runs(text, [typeface(size, weight), typeface(size, 700), typeface(size, 0)])


def metrics(text, size, weight):
    parts = segments(text, size, weight)
    if len(parts) == 1:
        return parts[0][0].getbbox(text, features=["lnum"])
    boxes = [f.getbbox(s, anchor="ls", features=["lnum"]) for f, s in parts]
    width = sum(f.getlength(s, features=["lnum"]) for f, s in parts)
    return (0, min(b[1] for b in boxes), round(width), max(b[3] for b in boxes))


def write(im, xy, text, size, weight=0, color=WHITE, anchor="mt"):
    parts = segments(text, size, weight)
    draw = ImageDraw.Draw(im)
    if len(parts) == 1:
        draw.text(xy, text, font=parts[0][0], anchor=anchor, fill=color)
        return
    l, t, r, b = metrics(text, size, weight)
    x = xy[0] - {"l": 0, "m": r / 2, "r": r}[anchor[0]]
    y = xy[1] - {"t": t, "m": (t + b) / 2, "s": 0}[anchor[1]]
    for font, part in parts:
        draw.text((x, y), part, font=font, anchor="ls", fill=color)
        x += draw.textlength(part, font=font)


def band(im, text, right=False, point=None, accent=False):
    if not text:
        return
    quote = text.startswith("«")
    if quote:
        line, _, by = text.partition(" — ")
        items = [(line, 48, -1, WHITE)]
        if by:
            items.append(("— " + by, 36, 0, CREAM))
    else:
        items = [(text, 44, 0, WHITE)]
    bounds = [metrics(line, s, w) for line, s, w, c in items]
    width = max(r - l for l, t, r, b in bounds)
    if quote and width > 1400:
        raise ValueError(text)
    w, h = width + 56, 32 + sum(b - t for l, t, r, b in bounds) + 12 * (len(items) - 1)
    x, y = point or ((W - w) // 2 if quote else W - 96 - w if right else 96, H - 96 - h)
    draw = ImageDraw.Draw(im, "RGBA")
    draw.rectangle((x, y, x + w - 1, y + h - 1), fill=(22, 21, 19, 224))
    if accent:
        draw.rectangle((x, y, x + 5, y + h - 1), fill=GOLD)
    top = y + 16
    for (line, s, wt, c), (l, t, r, b) in zip(items, bounds):
        write(im, (x + w // 2, top), line, s, wt, c)
        top += b - t + 12


def grid(ctx, sc, opening):
    base = background().copy()
    write(base, (960, 40), sc["text"], 64, 900, GOLD)
    updates = []
    for i, r in enumerate(opening):
        x, y = 120 + 600 * (i % 3), 140 + 465 * (i // 3)
        ImageDraw.Draw(base).rectangle((x - 4, y - 4, x + 483, y + 333), WHITE)

        def tile(ref):
            src = photo(ctx, ref)
            if ref.get("contain"):
                panel = ImageOps.fit(blur(src), (480, 330))
                portrait = ImageOps.contain(src, (480, 330), Image.Resampling.LANCZOS)
                panel.paste(
                    portrait,
                    ((480 - portrait.width) // 2, (330 - portrait.height) // 2),
                )
                return panel
            return src.resize((480, 330), Image.Resampling.LANCZOS)

        old = tile(r)
        base.paste(old, (x, y))
        write(base, (x + 240, y + 344), r["people"][0], 44, 400)
        write(base, (x + 240, y + 392), r["role"], 48, 700, GOLD)
        if sc["layout"] == "flip":
            new = next((a for a in sc["shots"] if a["people"] == r["people"]), None)
            if new:
                updates.append((x, y, old, tile(new)))

    def frame(t):
        im = base.copy()
        for k, (x, y, old, new) in enumerate(updates):
            p = min(1, max(0, (t - 0.25 - k * 1.27) / 0.65))
            if not p:
                continue
            im.paste(
                background().crop((x - 4, y - 4, x + 484, y + 334)), (x - 4, y - 4)
            )
            w = max(1, round(488 * abs(cos(pi * p))))
            panel = ImageOps.expand(old if p < 0.5 else new, 4, WHITE)
            im.paste(panel.resize((w, 338)), (x + 240 - w // 2, y - 4))
        return im

    return frame


def blur(pic):
    return ImageEnhance.Brightness(
        ImageOps.fit(pic, (W, H)).filter(ImageFilter.GaussianBlur(40))
    ).enhance(0.45)


def size_for(pic, ref):
    w, h = pic.size
    if ref["mode"] == "TRAN":
        if max(W / w, H / h) > 1.5:
            raise ValueError(ref["image"])
        return W, H
    a, b = ref["bounds"]
    scale = min(2, a / w, b / h, 1700 / w, 970 / h)
    return round(w * scale), round(h * scale)


def zoom_box(pic, size, z, cy=0.5):
    w, h = pic.size
    unit = min(w / size[0], h / size[1])
    dx, dy = (d * unit for d in size)
    x, y = w / 2, (h - dy) * cy + dy / 2
    return (
        max(0, x - dx / (2 * z)),
        max(0, y - dy / (2 * z)),
        min(w, x + dx / (2 * z)),
        min(h, y + dy / (2 * z)),
    )


def still(ctx, sc):
    ref = sc["shots"][0]
    pic = photo(ctx, ref)
    size = size_for(pic, ref)
    full = ref["mode"] == "TRAN"
    layer = None if full else blur(pic)
    row = sc["row"]
    # Keep the forehead in the visible area on portraits close to the upper edge.
    cy = {15: 0.02, 17: 0, 32: 0.30, 33: 0.65, 36: 0, 37: 0.12, 55: 0}.get(row, 0.5)
    moving = sc["push"]
    if moving and not full:
        shrink = min(
            1, 2 * pic.width / (size[0] * 1.04), 2 * pic.height / (size[1] * 1.04)
        )
        size = tuple(int(d * shrink) for d in size)
    if full and moving and max(W / pic.width, H / pic.height) * 1.04 > 1.5:
        raise ValueError(row)

    def frame(p):
        z = 1 + 0.04 * ease_flip(p) if moving else 1
        if not full and moving:
            # Leave headroom for the 4% push at the original pixel limit.
            scale = min(2 * pic.width / size[0], 2 * pic.height / size[1], 1.04)
            z = min(z, scale)
        view = pic.resize(
            size, Image.Resampling.BICUBIC, box=zoom_box(pic, size, z, cy)
        )
        if full:
            return view
        im = layer.copy()
        x, y = (W - size[0]) // 2, (H - size[1]) // 2
        im.paste(ImageOps.expand(view, 4, WHITE), (x - 4, y - 4))
        if sc.get("highlight"):
            ImageDraw.Draw(im, "RGBA").ellipse(
                (
                    x + 0.21 * view.width,
                    y + 4,
                    x + 0.8 * view.width,
                    y + 0.68 * view.height,
                ),
                outline=(245, 184, 46, 150),
                width=4,
            )
        return im

    return frame


def card(ctx, sc):
    pic = photo(ctx, sc)
    base = background().copy()
    if sc["layout"] == "memoriam":
        name, years = sc["text"].split(" · ")
        base.paste(ImageOps.expand(pic.resize((580, 870)), 4, WHITE), (1096, 101))
        write(base, (125, 415), name, 104, 800, WHITE, "lt")
        ImageDraw.Draw(base).rectangle((130, 565, 310, 574), GOLD)
        write(base, (125, 618), years, 78, 700, CREAM, "lt")
        return lambda t: base
    if sc.get("contain"):
        panel = ImageOps.fit(blur(pic), (998, H))
        factor = min(2, 982 / pic.width, 968 / pic.height)
        portrait = pic.resize(
            tuple(round(d * factor) for d in pic.size), Image.Resampling.LANCZOS
        )
        panel.paste(
            ImageOps.expand(portrait, 4, WHITE),
            (
                (998 - portrait.width) // 2 - 4 + sc.get("portrait_dx", 0),
                (H - portrait.height) // 2 - 4,
            ),
        )
    else:
        panel = ImageOps.fit(pic, (998, H))
    base.paste(panel, (922, 0))
    parts = sc["text"].split(" · ")
    heading, role, name = (
        parts if len(parts) == 3 else (*parts[0].split(" DI ", 1), parts[1])
    )
    if len(parts) == 2:
        heading += " DI"

    def frame(t):
        ctx.sfx(("card", sc["row"]), "whoosh", t - 0.1)
        im = base.copy()
        x = 106 - round(40 * (1 - ease(t / 0.5)))
        write(im, (x, 354), heading, 44, 0, CREAM, "lt")
        if len(parts) == 2:
            first, last = role.rsplit(" DI ", 1)
            write(im, (x, 424), first + " DI", 88, 900, GOLD, "lt")
            write(im, (x, 521), last, 88, 900, GOLD, "lt")
            ImageDraw.Draw(im).rectangle((x, 641, x + 185, 648), GOLD)
            write(im, (x, 687), name, 56, 700, WHITE, "lt")
            return im
        write(im, (x, 441), role, 88, 900, GOLD, "lt")
        ImageDraw.Draw(im).rectangle((x, 573, x + 185, 580), GOLD)
        write(im, (x, 636), name, 56, 700, WHITE, "lt")
        return im

    return frame


def grow_frame(pic, size, progress):
    """Scale the whole bordered print around its center without cropping it."""
    w, h = size
    plate = ImageOps.expand(
        pic.resize(size, Image.Resampling.LANCZOS), 4, WHITE
    ).convert("RGBA")
    # Transparent margin protects the antialiased outside edge.
    plate = ImageOps.expand(plate, 4, (0, 0, 0, 0))
    scale = 1.04 / (1 + 0.04 * ease_flip(progress))
    return plate.transform(
        plate.size,
        Image.Transform.AFFINE,
        (
            scale,
            0,
            plate.width * (1 - scale) / 2,
            0,
            scale,
            plate.height * (1 - scale) / 2,
        ),
        Image.Resampling.BICUBIC,
    )


def split(ctx, sc):
    a, b = [photo(ctx, r) for r in sc["shots"]]
    plate = blur(a)
    plate.paste(blur(b).crop((960, 0, W, H)), (960, 0))
    right = ImageOps.expand(b.resize(size_for(b, sc["shots"][1])), 4, WHITE)
    ImageDraw.Draw(plate).rectangle((955, 0, 964, H), GOLD)
    labels = sc["text"].split(" | ")
    band(plate, labels[0], point=(96, 910), accent=True)

    def frame(t):
        im = plate.copy()
        left = grow_frame(a, (910, 569), t / (sc["end"] - sc["start"]))
        im.paste(left, (480 - left.width // 2, 500 - left.height // 2), left)
        if t >= sc["caption_at"]:
            im.paste(right, (1440 - right.width // 2, 500 - right.height // 2))
            band(im, labels[1], point=(1056, 910), accent=True)
        return im

    return frame


def italy_xy(lat, lon):
    return round(960 + (lon - 12.5) * 58.5), round(540 + (41.65 - lat) * 78)


def map_frame(sc):
    key = sc["map"]
    italy = key == "bergamo"
    base = background().copy()
    base.paste(
        CREAM,
        (0, 0, W, H),
        Image.open(brand / ("italy-land.png" if italy else "world-land.png")),
    )
    start = (771, 710)
    end = (1008, 354)
    if italy:
        start = italy_xy(45.70, 9.67)

    def frame(t, dur):
        im = base.copy()
        draw = ImageDraw.Draw(im, "RGBA")
        progress = ease_flip(min(1, t / (dur * 0.79)))
        if key == "route":
            path = []
            for i in range(101):
                p = progress * i / 100
                path.append(
                    (
                        start[0] + 237 * p - 95 * sin(pi * p),
                        start[1] - 356 * p - 70 * sin(pi * p),
                    )
                )
            draw.line(path, GOLD, 6, joint="curve")
            x, y = path[-1]
            draw.ellipse((x - 6, y - 6, x + 6, y + 6), GOLD)
        for x, y in [start, end] if key == "route" and progress > 0.98 else [start]:
            p = t % 1
            r = 14 + p * 38
            draw.ellipse(
                (x - r, y - r, x + r, y + r),
                outline=(245, 184, 46, round(255 * (1 - p))),
                width=4,
            )
            draw.ellipse((x - 12, y - 12, x + 12, y + 12), GOLD, INK, 3)
        x, y = {"bergamo": (334, 179), "rio": (809, 744), "route": (1040, 252)}[key]
        if key != "route" or progress > 0.90:
            band(im, sc["text"], point=(x, y), accent=True)
        return im

    return frame


def bell(sc):
    im = background().copy()
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((265, 373, 1690, 755), 42, "#080704")
    d.rounded_rectangle(
        (250, 347, 1670, 729), 40, "#67401E", outline="#DEC08A", width=5
    )
    rng = np.random.default_rng(1983)
    y, x = np.mgrid[0:346, 0:1380]
    patina = (
        1
        + 0.19 * np.sin(x / 175 + y / 290)
        + 0.09 * np.cos(y / 59)
        + rng.normal(0, 0.025, (346, 1))
        + rng.normal(0, 0.017, x.shape)
    )
    metal = Image.fromarray(
        np.clip(patina[:, :, None] * [172, 120, 65], 0, 255).astype("uint8")
    )
    mask = Image.new("L", metal.size)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 1379, 345), 24, 255)
    im.paste(metal, (270, 364), mask)
    for xx in [314, 1606]:
        for yy in [407, 666]:
            d.ellipse(
                (xx - 15, yy - 15, xx + 15, yy + 15),
                "#51361D",
                outline="#E2C084",
                width=3,
            )
            d.line((xx - 9, yy + 8, xx + 9, yy - 8), INK, 4)
    for r, color in [
        (124, INK),
        (116, "#DEB478"),
        (103, "#604121"),
        (94, INK),
        (81, CREAM),
        (72, "#C7BB9A"),
    ]:
        d.ellipse((503 - r, 538 - r, 503 + r, 538 + r), color)
    d.rounded_rectangle((690, 404, 1547, 670), 12, outline="#533419", width=5)
    before, after = sc["text"].split(" → ")

    def frame(t):
        out = im.copy()
        p = ease_flip(max(0, min(1, (t - 3.5) / 1.5)))
        for i, ch in enumerate(before):
            j = after.index(ch)
            x = 798 + 158 * (i + p * (j - i))
            y = 535 + (1 if i > j else -1) * 68 * sin(pi * p)
            for offset, color in [(3, "#EDCC8C"), (0, "#382111")]:
                write(out, (x, y + offset), ch, 118, 800, color, "mm")
        if p == 1:
            band(out, sc["text"])
        return out

    return frame


def build(ctx, sc, opening):
    lay = sc["layout"]
    if lay in ("ensemble", "flip"):
        render = grid(ctx, sc, opening)
    elif lay in ("name_card", "memoriam"):
        render = card(ctx, sc)
    elif lay == "split":
        render = split(ctx, sc)
    elif sc.get("whole_push"):
        ref = sc["shots"][0]
        pic = photo(ctx, ref)
        base = blur(pic)

        def render(t):
            im = base.copy()
            layer = grow_frame(pic, size_for(pic, ref), t / (sc["end"] - sc["start"]))
            im.paste(layer, ((W - layer.width) // 2, (H - layer.height) // 2), layer)
            if t >= sc["caption_at"]:
                band(im, sc["text"])
            return im
    elif lay == "bell":
        render = bell(sc)
    elif lay == "map":
        draw = map_frame(sc)
        render = lambda t: draw(t, sc["end"] - sc["start"])
    elif lay == "note":
        fade = 1.45 if sc["row"] == 47 else 0.65
        note = background().copy()
        write(note, (960, 540), sc["text"], 56, -1, WHITE, "mm")
        render = lambda t: (
            Image.blend(background(), note, ease_flip(t / fade)) if t < fade else note
        )
    else:
        view = still(ctx, sc)
        cache = {}

        def render(t):
            show = t >= sc["caption_at"]
            if show in cache:
                return cache[show]
            im = view(t / (sc["end"] - sc["start"]))
            if show:
                band(im, sc["text"], right=sc["row"] in (4, 33), accent=sc["location"])
            if not sc["push"]:
                cache[show] = im
            return im

    def frame(t, duration):
        if sc.get("flash") and round(t * 30) < 2:
            return Image.new("RGB", (W, H), "white")
        return render(t)

    return frame
