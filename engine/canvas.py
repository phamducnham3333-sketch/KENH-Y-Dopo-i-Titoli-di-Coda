"""Nền nhung, viền ngà, ảnh phủ kín và chuyển động.

Luật chuyển động (chủ kênh duyệt 07/12/2026):
- Ảnh đặt trên nền nhung (poster, ảnh dọc, ảnh nhỏ có viền ngà, thẻ tên) LUÔN đứng im.
- Ảnh phủ kín màn hình chuyển động khi hiện từ min_move_sec (3 s) trở lên, dưới 3 s thì đứng im.
- Kiểu chuyển động thay phiên theo motion.cycle; ảnh nhỏ biên độ amp_small, ảnh lớn amp_large.
- Lấy mẫu dưới điểm ảnh (resize box số thực), không làm tròn kích thước theo khung → không rung.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageOps

from .brand import B, C, H, MOTION, W

_bg = {}


_design = {}  # design.json của tập (render.py nạp trước khi dựng)


def velvet():
    """Nền nhung bordeaux: giữa bg_center, rìa bordeaux_dark, hạt rất nhẹ. Không khung vàng quanh màn hình."""
    if "v" not in _bg:
        p = B["background"]
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W * p["velvet_radius"])) ** 2 + ((yy - H / 2) / (H * p["velvet_radius"])) ** 2)
        r = np.clip(r, 0, 1) ** p["velvet_power"]
        c0, c1 = np.array(C["bg_center"], np.float32), np.array(C["bordeaux_dark"], np.float32)
        arr = c0 * (1 - r[..., None]) + c1 * r[..., None]
        grain = _design.get("velvet_grain", p["grain"])
        arr += np.random.default_rng(_design.get("motion_seed", 7)).normal(0, grain, (H, W))[..., None]
        img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        if B.get("screen_frame"):  # luôn False: chủ kênh bỏ khung vàng quanh màn hình (07/12/2026)
            d = ImageDraw.Draw(img)
            d.rectangle([36, 36, W - 37, H - 37], outline=C["gold_box"], width=4)
        _bg["v"] = img
    return _bg["v"].copy()


def ivory_border(im, px=None):
    """Ảnh đặt trên nền luôn có viền trắng ngà 8–12 px (bộ tập 1)."""
    px = px or B["photo_border_px"]
    out = Image.new("RGB", (im.width + 2 * px, im.height + 2 * px), C["ivory"])
    out.paste(im.convert("RGB"), (px, px))
    return out


def crop_rel(im, crop):
    if not crop:
        return im
    w, h = im.size
    return im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))


def fits_cover(size):
    w, h = size
    return w / h >= MOTION["cover_ratio"]


def is_small(size):
    w, h = size
    return w < MOTION["small_px"] or not fits_cover(size)


def cover(im, focus=0.5):
    return ImageOps.fit(im, (W, H), Image.LANCZOS, centering=(0.5, focus))


def tile(im, size, focus=(0.5, 0.35)):
    return ImageOps.fit(im, size, Image.LANCZOS, centering=focus)


def on_velvet(im, center=(W / 2, H / 2), box=(W - 300, H - 180)):
    """Ảnh dọc/nhỏ trên nền nhung, viền ngà, đứng im."""
    bg = velvet()
    fr = ivory_border(ImageOps.contain(im, box, Image.LANCZOS))
    bg.paste(fr, (int(center[0] - fr.width / 2), int(center[1] - fr.height / 2)))
    return bg


def move(img, t, dur, kind, amp):
    """Chuyển động mượt cho ảnh phủ kín 1920×1080."""
    p = max(0.0, min(1.0, t / dur))
    p = p * p * (3 - 2 * p) * 0.35 + p * 0.65
    w, h = img.size
    if kind in ("zoom_in", "zoom_out"):
        z = 1 + amp * (p if kind == "zoom_in" else 1 - p)
        cw, ch = w / z, h / z
        x0, y0 = (w - cw) / 2, (h - ch) / 2
    else:
        z = 1 + amp
        cw, ch = w / z, h / z
        mx, my = w - cw, h - ch
        x0, y0 = mx / 2, my / 2
        if kind == "pan_left":
            x0 = mx * (1 - p)
        elif kind == "pan_right":
            x0 = mx * p
        elif kind == "pan_up":
            y0 = my * (1 - p)
        elif kind == "pan_down":
            y0 = my * p
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))


def gradient(top_alpha, bottom_alpha, color=None):
    color = color or C["ink"]
    a = np.linspace(top_alpha, bottom_alpha, H)[:, None].repeat(W, 1)
    layer = np.zeros((H, W, 4), np.uint8)
    layer[..., :3] = color
    layer[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(layer, "RGBA")
