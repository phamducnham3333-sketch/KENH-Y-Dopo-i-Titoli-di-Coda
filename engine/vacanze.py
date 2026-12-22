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


def wrap(text, size, weight, limit):
    if metrics(text, size, weight)[2] <= limit:
        return [text]
    words = text.split()
    opts = [(" ".join(words[:i]), " ".join(words[i:])) for i in range(1, len(words))]
    return min(
        opts, key=lambda pair: max(metrics(line, size, weight)[2] for line in pair)
    )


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
    items = [
        (line, s, w, c)
        for txt, s, w, c in items
        for line in wrap(txt, s, w, 1400 if quote else 1660)
    ]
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
        if max(W / w, H / h) > ref.get("cover_limit", 1.5):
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
    cy = {
        15: 0.02,
        17: 0,
        32: 0.30,
        33: 0.65,
        36: 0,
        37: 0.12,
        55: 0,
        59: 0,
        134: 0,
        141: 0,
        143: 0.45,
    }.get(row, 0.5)
    cy = ref.get("cover_y", cy)
    moving = sc["push"]
    if moving and not full:
        shrink = min(
            1, 2 * pic.width / (size[0] * 1.04), 2 * pic.height / (size[1] * 1.04)
        )
        size = tuple(int(d * shrink) for d in size)
    if full and moving and max(W / pic.width, H / pic.height) * 1.04 > ref.get("cover_limit", 1.5):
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
        if sc["row"] == 54:
            pic = pic.resize((580, 870))
        else:
            factor = min(2, 870 / pic.width, 910 / pic.height)
            pic = pic.resize(tuple(round(q * factor) for q in pic.size))
        base.paste(
            ImageOps.expand(pic, 4, WHITE),
            (1386 - pic.width // 2, 536 - pic.height // 2),
        )
        write(base, (125, 415), name, 104 if sc["row"] == 54 else 79, 800, WHITE, "lt")
        ImageDraw.Draw(base).rectangle((130, 565, 310, 574), GOLD)
        write(base, (125, 618), years, 78 if sc["row"] == 54 else 55, 700, CREAM, "lt")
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
        if metrics(role, 88, 900)[2] > 790:
            first, last = role.split(" ", 1)
            write(im, (x, 426), first, 88, 900, GOLD, "lt")
            write(im, (x, 523), last, 88, 900, GOLD, "lt")
            ImageDraw.Draw(im).rectangle((x, 638, x + 185, 645), GOLD)
            write(im, (x, 688), name, 56, 700, WHITE, "lt")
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
    return round(960 + (lon - 12.5) * 51), round(345 + (45.70 - lat) * 68)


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
            radius = 24 if italy else 12
            r = radius + 2 + p * 38
            draw.ellipse(
                (x - r, y - r, x + r, y + r),
                outline=(245, 184, 46, round(255 * (1 - p))),
                width=4,
            )
            draw.ellipse((x - radius, y - radius, x + radius, y + radius), GOLD, INK, 3)
        x, y = {
            "bergamo": (start[0] + 42, start[1] - 34),
            "rio": (809, 744),
            "route": (1040, 252),
        }[key]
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
    if sc.get("closing") or lay in ("timeline", "study", "subscribe", "counter"):
        render = graphic(ctx, sc)
    elif sc["row"] == 113:
        pair = background().copy()
        for i, (r, label) in enumerate(zip(sc["shots"], sc["text"].split(" | "))):
            src = photo(ctx, r)
            panel = ImageOps.fit(blur(src), (960, H))
            v = ImageOps.contain(src, (926, 828))
            panel.paste(
                ImageOps.expand(v, 4, WHITE), (476 - v.width // 2, 443 - v.height // 2)
            )
            pair.paste(panel, (960 * i, 0))
            band(pair, label, point=(96 + i * 960, 909), accent=True)
        ImageDraw.Draw(pair).rectangle((955, 0, 964, 1079), GOLD)
        render = lambda t: pair
    elif lay in ("ensemble", "flip"):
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
        fade = max(fade, sc["end"] - sc["start"] - 6.9)
        paragraph(note, sc["text"], 540, 56, -1)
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
        im = render(t)
        if lay in ("name_card", "memoriam") and duration > 7 and t < 1.4:
            return Image.blend(background(), im, ease_flip(t / 1.4))
        return im

    return frame


def paragraph(im, text, y, size, weight, color=WHITE):
    lines = wrap(text, size, weight, 1640)
    for i, line in enumerate(lines):
        write(
            im,
            (960, y + int((i - (len(lines) - 1) / 2) * size * 1.5)),
            line,
            size,
            weight,
            color,
            "mm",
        )


def graphic(ctx, sc):
    lay, text = sc["layout"], sc["text"]
    duration = sc["end"] - sc["start"]
    cache = {}

    def frame(t):
        phase = min(2, int(t / duration * 3))
        closing = sc.get("closing", float("inf")) <= sc["start"] + t
        if lay == "counter":
            ctx.sfx(("count", sc["row"]), "tick", t)
        key = (
            phase if lay == "timeline" else 0,
            closing,
            lay == "subscribe" and t >= duration / 2,
        )
        dynamic = (lay == "counter" and t <= 1.68) or (lay == "subscribe" and t < 0.65)
        if not dynamic and key in cache:
            return cache[key]
        im = background().copy()
        d = ImageDraw.Draw(im)
        if lay == "timeline":
            d.line((325, 545, 1595, 545), CREAM, 5)
            for i, title in enumerate(text.split(" · ")):
                year, film = title.split(" ", 1)
                x = 325 + 635 * i
                color = GOLD if phase == i else CREAM
                r = 20 if phase == i else 11
                d.ellipse((x - r, 545 - r, x + r, 545 + r), color)
                write(im, (x, 420), year, 97, 900, color, "mm")
                write(im, (x, 651), film, 55, 700, WHITE, "mm")
        elif lay == "counter":
            number = round(sc["target"] * ease_flip(min(1, t / 1.65)))
            write(im, (960, 458), str(number), 258, 900, GOLD, "mm")
            write(im, (960, 694), sc["label"], 70, 0, WHITE, "mm")
        elif lay == "subscribe":
            ctx.sfx(("subscribe", sc["row"]), "whoosh", t - 0.1)
            button, title = text.split(" · ")
            write(im, (960, 404), title, 92, 900, WHITE, "mm")
            x = 960 - int(40 * (1 - ease(t / 0.5)))
            d.rounded_rectangle(
                (x - 251, 559, x + 251, 705), 24, GOLD if t < duration / 2 else WHITE
            )
            write(im, (x, 632), button, 67, 0, INK, "mm")
        elif lay == "study":
            name, stage, topic = text.split(" · ")
            write(im, (960, 395), name, 105, 800, WHITE, "mm")
            d.rectangle((821, 532, 1099, 539), GOLD)
            write(im, (960, 646), stage + " · " + topic, 68, 0, CREAM, "mm")
        else:
            if closing:
                # Persistent slots for the linked episode and channel subscribe button.
                d.rounded_rectangle((183, 551, 919, 965), 16, INK, CREAM, 4)
                d.polygon([(510, 700), (510, 816), (610, 758)], GOLD)
                d.ellipse((1290, 570, 1540, 820), INK, GOLD, 6)
                write(im, (1415, 762), "+", 136, 0, GOLD, "mb")
                write(im, (1415, 902), "ISCRIVITI", 56, 0, WHITE, "mm")
            if lay == "question":
                question, call = text.split(" · ")
                paragraph(im, question, 205, 68, 800)
                write(im, (960, 403), call, 53, 0, GOLD, "mm")
            elif lay == "end_screen":
                write(im, (960, 275), text, 103, 900, WHITE, "mm")
                d.rectangle((805, 405, 1115, 413), GOLD)
            else:
                paragraph(im, text, 260 if closing else 540, 56, -1)
        if not dynamic:
            cache[key] = im
        return im

    return frame
