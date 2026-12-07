"""Nhận diện kênh: màu, phông, cỡ chữ đọc từ brand/brand.json. Không viết cứng màu hay phông ở nơi khác."""
import json
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRAND_DIR = os.path.join(ROOT, "brand")
B = json.load(open(os.path.join(BRAND_DIR, "brand.json"), encoding="utf-8"))
W, H = B["canvas"]
FPS = B["fps"]
SIZES = B["sizes"]
MOTION = B["motion"]


def _rgb(hex_):
    return tuple(int(hex_[i:i + 2], 16) for i in (1, 3, 5))


C = {k: _rgb(v) for k, v in B["colors"].items()}

# Số kiểu lining (lnum) cho mọi chữ: Playfair mặc định dùng số kiểu cổ, chủ kênh thấy như sai phông.
_FEATURES = B.get("font_features") or None
_orig_text, _orig_len = ImageDraw.ImageDraw.text, ImageDraw.ImageDraw.textlength


def _text(self, *a, **k):
    if _FEATURES:
        k.setdefault("features", _FEATURES)
    return _orig_text(self, *a, **k)


def _len(self, *a, **k):
    if _FEATURES:
        k.setdefault("features", _FEATURES)
    return _orig_len(self, *a, **k)


ImageDraw.ImageDraw.text, ImageDraw.ImageDraw.textlength = _text, _len

_fonts = {}


def font(role, px):
    """Phông kênh theo vai trò (display/text/text_italic/thumb) và cỡ px. Cỡ dưới text_min_px bị từ chối."""
    if px < B["text_min_px"]:
        raise ValueError(f"Chữ {px}px nhỏ hơn mức tối thiểu {B['text_min_px']}px của kênh")
    key = (role, px)
    if key not in _fonts:
        path, var = B["fonts"][role]
        f = ImageFont.truetype(os.path.join(BRAND_DIR, "fonts", path), px)
        if var:
            f.set_variation_by_name(var)
        _fonts[key] = f
    return _fonts[key]


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def fade_layer(layer, a):
    """Nhân độ trong suốt của lớp RGBA với a (0..1)."""
    if a >= 1:
        return layer
    if a <= 0:
        return Image.new("RGBA", layer.size, (0, 0, 0, 0))
    r, g, b, al = layer.split()
    al = al.point(lambda v: int(v * a))
    return Image.merge("RGBA", (r, g, b, al))


def text_width(d, text, fnt, tracking=0):
    return sum(d.textlength(ch, font=fnt) for ch in text) + tracking * max(0, len(text) - 1)


def tracked(d, xy, text, fnt, fill, tracking=0, align="l", colors=None):
    """Chữ có giãn khoảng; align l/c/r; colors(ch) để tô riêng ký tự (ví dụ dấu ? vàng)."""
    x, y = xy
    total = text_width(d, text, fnt, tracking)
    if align == "c":
        x -= total / 2
    elif align == "r":
        x -= total
    for ch in text:
        d.text((x, y), ch, font=fnt, fill=colors(ch) if colors else fill, anchor="ls")
        x += d.textlength(ch, font=fnt) + tracking
    return total


def q_gold(ch):
    """Dấu hỏi/chấm than màu vàng, chữ còn lại trắng ngà."""
    return C["gold"] if ch in "?!" else C["ivory"]
