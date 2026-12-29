"""Il ciclone, delivery on the approved review timeline."""

from pathlib import Path
import av, cv2, numpy as np, sys, json, math
from .ciclone_review import render, load, P, background

cv2.setNumThreads(1)
sb = json.load(open(P / "storyboard.json"))
scenes = sb["scenes"]
flash = set("8 32 49 73 89 107 121 143 162 181".split())
moving = set(
    "2b 6 8 9 11 13 14 16 24 33 37 38a 46 50 53 54 58 59 60 61 62 64 68 69 71a 71b 72 73 75 82 83 88 103 104 105 110 112 119 120 121 125 126 129b 130 131 138b 139 143 145 147 150a 150b 151 152 154 156 160 161 171 179 180".split()
)
split = next(s["start"] for s in scenes if s["part"] == 3)
parts = {
    "A": (0, round(split * 30)),
    "B": (round(split * 30), math.ceil(sb["end"] * 30)),
}
out = Path("ban-nhap/il-ciclone")


def bounds(s):
    return round(30 * s["start"]), (
        parts["B"][1] if s["id"] == "184b" else round(30 * s["end"])
    )


def yuv(rgb):
    return av.VideoFrame.from_ndarray(
        np.ascontiguousarray(rgb), format="rgb24"
    ).reformat(format="yuv420p")


def frames(s):
    n = s["id"]
    a, b = bounds(s)
    count = b - a
    if n in ("1", "40"):
        with av.open(str(P / s["shots"][0]["image"])) as src:
            it = src.decode(video=0)
            for j in range(count):
                f = next(it, None)
                if f is not None:
                    last = yuv(np.asarray(render(s, f.to_image())))
                else:
                    assert n == "40" and j >= 149
                yield last
        return
    amount = 0.018 if n in ("62", "72", "154", "180") else 0.035
    img = np.asarray(render(dict(s, reserve=1 + amount) if n in moving else s))
    still = yuv(img)
    if n in flash:
        white = yuv(np.full_like(img, 255))
    if n in moving:
        h, w = img.shape[:2]
        x = y = 0
        if n in ("46", "69", "104"):
            mask = np.any(img != np.asarray(background()), axis=-1)
            if n == "46":
                mask[:, 960:] = False
            if n == "69":
                mask[:, :960] = False
            x, y, w, h = cv2.boundingRect(mask.astype("uint8"))
            if n != "46":
                x += 14
                y += 14
                w -= 28
                h -= 28
        src = img[y : y + h, x : x + w]
        canvas = img.copy()
        if n == "62":
            from .fanta_bocuc import label_box

            _, bw, bh, *_ = label_box(s["text"])
            src = np.asarray(render(dict(s, text="")))
    for j in range(count):
        if j < 2 and n in flash:
            yield white
            continue
        if n == "148" and j < 30:
            yield yuv(np.asarray(render(dict(s, count=round(50 * j / 30)))))
            continue
        if n == "164" and j < 90:
            yield yuv(np.asarray(render(dict(s, phase=j / 90))))
            continue
        if n not in moving:
            yield still
            continue
        t = j / (count - 1)
        z = 1 + amount * t * t * (3 - 2 * t)
        m = np.array([[z, 0, w * 0.5 * (1 - z)], [0, z, 0]])
        cv2.warpAffine(
            src,
            m,
            (w, h),
            dst=canvas[y : y + h, x : x + w],
            flags=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_REPLICATE,
        )
        if n == "62":
            canvas[902 : 903 + bh, 72 : 73 + bw] = img[902 : 903 + bh, 72 : 73 + bw]
        yield yuv(canvas)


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
            "maxrate": "1410k",
            "bufsize": "5700k",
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
