"""Đọc storyboard.json và kiểm tra cấu trúc cơ bản. Kiểm tra luật kênh nằm ở scripts/preflight.py."""
import json

REQUIRED = {
    **dict.fromkeys(("timeline","study","subscribe","question"),["text"]),
    "ensemble": ["shots"], "flip": ["shots"], "split": ["shots", "text"],
    "poster": ["shots"], "map": ["text"], "note": ["text"], "bell": ["text"],
    "shots": ["shots"],
    "portrait_text": ["image", "text"],
    "counter": ["target", "label"],
    "then_now": ["old", "new", "labels"],
    "quote": ["image", "text"],
    "versus": ["left", "right", "labels", "title", "after"],
    "like": ["shots"],
    "name_card": ["image", "name", "role", "people"],
    "caption": ["text"],
    "grid": ["tiles"],
    "memoriam": ["image", "people"],
    "end_screen": [],
}


def load(path):
    sb = json.load(open(path, encoding="utf-8"))
    for k in ("episode", "audio", "end", "scenes"):
        if k not in sb:
            raise ValueError(f"storyboard thiếu '{k}'")
    for i, s in enumerate(sb["scenes"], 1):
        lay = s.get("layout")
        if lay not in REQUIRED:
            raise ValueError(f"cảnh {i}: bố cục '{lay}' không có")
        miss = [k for k in REQUIRED[lay] + ["start", "end"] if k not in s]
        if miss:
            raise ValueError(f"cảnh {i} ({lay}) thiếu {miss}")
    return sb


def image_refs(sc):
    """Mọi ảnh một cảnh dùng, kèm spec (people, bw, crop...)."""
    out = []
    for key in ("image",):
        if key in sc:
            out.append(sc)
    for key in ("old", "new", "left", "right", "after"):
        if key in sc:
            out.append(sc[key])
    for s in sc.get("shots", []) + sc.get("tiles", []):
        out.append(s)
    return out
