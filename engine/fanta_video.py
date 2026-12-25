"""Encode approved frames on the global 30 Hz timeline."""

from pathlib import Path
import av, cv2, numpy as np, sys
from .fanta_review import scenes, render, top_zoom, P

cv2.setNumThreads(1)
flash = set("7 30 50 66a 85 99 115 131 154".split())
moving = top_zoom | set(
    "1b 4b 11 16 19a 20 21 23 26 29 33 41 44 46a 49 58 62 63 65a 67 68 69 71a 71b 72 73 77 79 93 94b 95 96b 108 110 114a 117a 118 123 130 133 137a 139 142 145 146 147 149 153 155 159 161 163".split()
)
parts = {"A": (0, 14739), "B": (14739, 27886)}
out = Path("ban-nhap/fantaghiro")


def bounds(s):
    return round(30 * s["start"]), (27886 if s["id"] == "163" else round(30 * s["end"]))


def yuv(rgb):
    return av.VideoFrame.from_ndarray(
        np.ascontiguousarray(rgb), format="rgb24"
    ).reformat(format="yuv420p")


def frames(s):
    n = s["id"]
    a, b = bounds(s)
    count = b - a
    if n == "4a":
        with av.open(str(P / "images/4.mp4")) as src:
            target = 0
            for i, frame in enumerate(src.decode(video=0)):
                if i == round(target * 148 / (count - 1)):
                    rgb = frame.to_ndarray(format="rgb24")
                    yield yuv(cv2.resize(rgb[5:-5, 5:-5], (1920, 1080)))
                    target += 1
            assert target == count
        return
    img = np.asarray(render(s))
    still = yuv(img)
    if n == "139":
        blank = np.asarray(render(dict(s, text="")))
    if n == "154":
        question = yuv(np.asarray(render(s, phase=0)))
    if n == "159":
        clean = np.asarray(render(dict(s, text="")))
    if n in flash:
        white = yuv(np.full_like(img, 255))
    for j in range(count):
        if n in flash and j < 2:
            yield white
            continue
        if n == "154" and a + j < 26325:
            yield question
            continue
        limit = {"10": 30, "109": 30, "70": 63, "101": 81}.get(n, 0)
        if j < limit:
            yield yuv(np.asarray(render(s, phase=j / limit)))
            continue
        if n not in moving:
            yield still
            continue
        t = j / (count - 1)
        z = 1 + (0.03 if n in top_zoom else 0.035) * t * t * (3 - 2 * t)
        x, y = 960, 0 if n in top_zoom else 540
        base = blank if n == "139" and a + j < 23508 else img
        src = clean if n == "159" else base
        if n == "139":
            src = src[:, :960]
            x = 480
        if n == "153":
            cols = np.flatnonzero(np.any(img[540] != back[540], axis=1))
            left, right = cols[0], cols[-1] + 1
            src = src[:, left:right]
            x = src.shape[1] / 2
        m = np.array([[z, 0, x * (1 - z)], [0, z, y * (1 - z)]])
        q = cv2.warpAffine(
            src,
            m,
            (src.shape[1], 1080),
            flags=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_REPLICATE,
        )
        if n == "139":
            q = np.hstack((q, base[:, 960:]))
        if n == "153":
            canvas = img.copy()
            canvas[:, left:right] = q
            q = canvas
        if n == "159":
            from .fanta_bocuc import label_box

            _, w, h, *_ = label_box(s["text"])
            q[890 : 891 + h, 90 : 91 + w] = img[890 : 891 + h, 90 : 91 + w]
        yield yuv(q)


from .v3 import background

back = np.asarray(background())


def encode(part):
    lo, hi = parts[part]
    with av.open("/tmp/" + part + ".mp4", "w") as f:
        stream = f.add_stream("libx264", rate=30)
        stream.width = 1920
        stream.height = 1080
        stream.pix_fmt = "yuv420p"
        stream.options = {
            "preset": "veryfast",
            "crf": "18",
            "threads": "3",
            "maxrate": "1350k" if part == "A" else "1520k",
            "bufsize": "6400k",
            "x264-params": "keyint=300:scenecut=40",
        }
        idx = lo
        for s in scenes:
            a, b = bounds(s)
            if not lo <= a < hi:
                continue
            assert a == idx
            print(s["id"], idx, flush=True)
            for frame in frames(s):
                frame.pts = idx - lo
                for packet in stream.encode(frame):
                    f.mux(packet)
                idx += 1
            assert idx == b
        assert idx == hi
        for packet in stream.encode():
            f.mux(packet)


if __name__ == "__main__":
    for part in sys.argv[1:]:
        encode(part)
