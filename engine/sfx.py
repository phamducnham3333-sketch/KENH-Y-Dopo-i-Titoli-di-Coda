"""Hiệu ứng âm thanh của chữ (file của chủ kênh trong brand/sfx).

Luật chủ kênh (07/12/2026):
- KHÔNG BAO GIỜ có hai tiếng chồng lên nhau. Chữ hiện cùng lúc = một khối = một tiếng.
  Hai phần chữ khác nhau thì hiện lần lượt, tiếng trước dứt hẳn mới tới tiếng sau.
- line   : sfx_typewriter_line, một tiếng cho cả dòng đánh máy, cắt bằng thời gian gõ, tắt dần.
- tick   : sfx_counter_tick, chỉ cho số đếm lớn; nhãn dưới số không có tiếng.
- whoosh : sfx_text_whoosh, chữ lớn hiện từng ký tự hoặc khối thẻ tên trượt vào.
- Không có tiếng "chốt số"; sfx_typewriter_key không dùng (tiếng từng phím chồng nhau).
"""
import os
import subprocess
import wave

import numpy as np

from .brand import B, BRAND_DIR

SR = 48000
S = B["sfx"]
_cache = {}


class OverlapError(RuntimeError):
    pass


def _load(kind):
    if kind not in _cache:
        path = os.path.join(BRAND_DIR, S["dir"], S[kind]["file"])
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ar", str(SR), "-ac", "2", "-f", "s16le", "-"],
                             capture_output=True, check=True).stdout
        a = np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float32) / 32768
        if S[kind].get("trim_lead"):
            m = np.abs(a).max(1)
            a = a[int(np.argmax(m > m.max() * 0.05)):]
        _cache[kind] = a
    return _cache[kind]


def clip(kind, dur=None):
    """Mẫu âm thanh đã chỉnh mức; 'line' được cắt bằng thời gian gõ và tắt dần."""
    cfg = S[kind]
    snd = _load(kind) * cfg["gain"]
    if kind == "line":
        fade = cfg["fade"]
        snd = snd[: int(((dur or 0) + fade) * SR)].copy()
        f = min(len(snd), int(fade * SR))
        if f:
            snd[-f:] *= np.linspace(1, 0, f)[:, None]
    return snd, cfg["offset"]


def audible_span(kind, start, dur=None):
    """Đoạn nghe được (trên audible_db) của một sự kiện, tính theo giây trên dòng thời gian video."""
    snd, off = clip(kind, dur)
    m = np.abs(snd).max(1)
    idx = np.nonzero(m > 10 ** (S["audible_db"] / 20))[0]
    s = start + off
    return (s + idx[0] / SR, s + idx[-1] / SR) if len(idx) else (s, s)


def spans(events):
    return sorted((*audible_span(e["kind"], e["t"], e.get("dur")), e["kind"], e["t"]) for e in events)


def check_overlap(events):
    """Ném OverlapError nếu hai tiếng chồng nhau. Trả về danh sách đoạn nghe được."""
    sp = spans(events)
    bad = [(a, b) for a, b in zip(sp, sp[1:]) if b[0] < a[1]]
    if bad:
        msg = "; ".join(f"{a[2]} {a[0]:.2f}-{a[1]:.2f}s chồng {b[2]} {b[0]:.2f}-{b[1]:.2f}s" for a, b in bad)
        raise OverlapError("Âm thanh hiệu ứng chồng nhau: " + msg)
    return sp


def render(events, dur, path):
    buf = np.zeros((int((dur + 10) * SR), 2), np.float32)
    for e in events:
        snd, off = clip(e["kind"], e.get("dur"))
        i = max(0, int((e["t"] + off) * SR))
        j = min(len(buf), i + len(snd))
        buf[i:j] += snd[: j - i]
    buf = np.clip(buf[: int(dur * SR)], -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((buf * 32767).astype(np.int16).tobytes())
