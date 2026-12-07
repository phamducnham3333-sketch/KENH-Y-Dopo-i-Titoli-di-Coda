"""Chữ động: đánh máy (dòng nhỏ) và hiện từng ký tự (dòng lớn), kèm ghi sự kiện âm thanh."""
from PIL import Image, ImageDraw

from .brand import C, H, W, ease, fade_layer, text_width


def typewriter(ctx, d, xy, text, fnt, fill, t, cps, align="l", tracking=0, caret=True, sound=True):
    """Hiện từng ký tự theo cps; một tiếng sfx 'line' cho cả dòng. Vị trí tính theo cả câu để không xô chữ."""
    n = max(0, min(len(text), int(t * cps)))
    if n and sound:
        ctx.sfx(("line", text, xy), "line", t, dur=len(text) / cps)
    x, y = xy
    if align == "r":
        x -= text_width(d, text, fnt, tracking)
    for ch in text[:n]:
        d.text((x, y), ch, font=fnt, fill=fill, anchor="ls")
        x += d.textlength(ch, font=fnt) + tracking
    if caret and 0 < n < len(text) and int(t * 6) % 2 == 0:
        d.rectangle([x + 2, y - fnt.size * 0.72, x + 6, y + 4], fill=C["gold_box"])


def rise(ctx, xy, text, fnt, fill, t, per=0.045, dur=0.35, align="l", tracking=0, sound=True):
    """Chữ lớn hiện từng ký tự và nhích lên; một tiếng 'whoosh' khi bắt đầu."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x, y = xy
    if align == "r":
        x -= text_width(d, text, fnt, tracking)
    if t > 0 and sound:
        ctx.sfx(("rise", text, xy), "whoosh", t)
    for k, ch in enumerate(text):
        p = ease((t - k * per) / dur)
        if p > 0 and ch != " ":
            g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(g).text((x, y + (1 - p) * 22), ch, font=fnt, fill=fill, anchor="ls")
            lay.alpha_composite(fade_layer(g, p))
        x += d.textlength(ch, font=fnt) + tracking
    return lay
