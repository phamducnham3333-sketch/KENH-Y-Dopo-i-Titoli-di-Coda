"""Decode delivery files, compare timeline, build sheets from actual frames."""

from .ciclone_audio import target, pcm, SR
from pathlib import Path
import sys
import av
import numpy as np
from .ciclone_video import out, parts, scenes, bounds, moving, flash, P
from .ciclone_review import V, INK, GOLD, CREAM, Image, L
import csv

folder = out / "khung-tu-video"
folder.mkdir(exist_ok=True)
scratch = Path("/tmp/ciclone-qa")
scratch.mkdir(exist_ok=True)


def stamp(t):
    m, s = t.split(":")
    return 60 * int(m) + float(s)


def verify(k):
    lo, hi = parts[k]
    fn = target(k)
    assert fn.stat().st_size < 95000000
    rows = list(csv.DictReader((P / "bang_dung.csv").open(encoding="utf-8-sig")))
    assert len(rows) == len(scenes) == 202
    requested = {}
    flashes = set()
    for i, (s, row) in enumerate(zip(scenes, rows)):
        n = s["id"]
        a, b = bounds(s)
        assert row["canh"] == n and s["text"] == row["chu_tren_hinh"]
        base = next(r["start"] for r in scenes if r["part"] == s["part"])
        assert a == round((base + stamp(row["tu"])) * 30)
        if n not in ["48", "88", "142", "184b"]:
            assert b == round((base + stamp(row["den"])) * 30)
        if i:
            assert a == bounds(scenes[i - 1])[1]
        if not lo <= a < hi:
            continue
        if n in flash:
            flashes.update((a, a + 1))
        for j, f in enumerate([a + 2 if n in flash else a, (a + b) // 2, b - 1]):
            requested[f] = (i, j)

    samples = {}
    with av.open(str(fn)) as f:
        v = f.streams.video[0]
        assert v.format.name == "yuv420p"
        v.thread_type = "AUTO"
        for idx, frame in enumerate(f.decode(video=0)):
            g = lo + idx
            assert frame.pts * frame.time_base * 30 == idx
            y = np.frombuffer(frame.planes[0], np.uint8).reshape(
                -1, frame.planes[0].line_size
            )[:1080, :1920:12][::12]
            assert y.max() > 42 and (y.mean() > 232) == (g in flashes), (g, y.mean())
            if g < 123:
                frame.to_image().resize((240, 135)).save(
                    scratch / f"hook{g}.jpg", quality=93
                )
            if g not in requested:
                continue
            i, j = requested[g]
            n = scenes[i]["id"]
            im = frame.to_image()
            if (
                j == 1
                and n in "1 5 28 40 52 56 66 67 122 135 141 150b 158 163 167a".split()
            ):
                im.save(folder / f"canh-{n}.jpg", quality=97, subsampling=0)
            small = im.resize((640, 360), L)
            if j == 1:
                small.save(scratch / f"{i}.png")
            if j < 3:
                samples.setdefault(i, []).append(small)
        assert idx + 1 == hi - lo
    for i, ims in samples.items():
        s = scenes[i]
        n = s["id"]
        assert len(ims) == 3
        strip = Image.new("RGB", (960, 180))
        for j, im in enumerate(ims):
            strip.paste(im.resize((320, 180), L), (320 * j, 0))
        strip.save(scratch / f"check{i}.jpg", quality=92)
        if n not in moving and n not in ("1", "40", "148", "164"):
            assert np.abs(np.asarray(ims[0], float) - np.asarray(ims[2])).mean() < 4, n
        if n == "134":
            x = 0 if s["side"] == "left" else 320
            assert (
                np.abs(
                    np.asarray(samples[i - 1][-1], float)[:, x : x + 320]
                    - np.asarray(ims[0], float)[:, x : x + 320]
                ).mean()
                < 4
            )
        if n in ("97", "166", "177"):
            assert (
                np.abs(
                    np.asarray(samples[i - 1][-1], float) - np.asarray(ims[0])
                ).mean()
                < 4
            )
    print(k, len(samples), "rows", idx + 1, "frames", flush=True)
    audio = pcm(fn)
    ref = pcm(P / "audio_local/voice.wav")[lo * 1600 : hi * 1600]
    print("samples", len(audio), len(ref))
    assert abs(len(audio) - len(ref)) < 1025
    boundary = round(
        (
            next(r["start"] for r in scenes if r["part"] == (2 if k == "A" else 4))
            - lo / 30
        )
        * SR
    )
    for pos in [
        0,
        boundary // 2,
        boundary - 4 * SR,
        boundary - 2 * SR,
        boundary,
        (boundary + len(ref)) // 2,
        len(ref) - 4 * SR,
    ]:
        x = ref[pos : pos + 4 * SR, 0]
        y = audio[pos : pos + 4 * SR, 0]
        corr = np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(y).conj())
        lag = int(np.argmax(corr))
        lag = min(lag, len(x) - lag)
        print(k, pos / SR, "offset", lag, "samples")
        assert lag < SR * 0.1 and corr.max() > 0.9 * np.linalg.norm(x) * np.linalg.norm(
            y
        )


def sheets():
    for start in range(0, 202, 12):
        board = Image.new("RGB", (1968, 1712), INK)
        for j, s in enumerate(scenes[start : start + 12]):
            x = 8 + j % 3 * 656
            y = 8 + j // 3 * 428
            board.paste(Image.open(scratch / f"{start+j}.png"), (x, y))
            V.write(
                board,
                (x + 12, y + 388),
                s["id"] + "  ·  P" + str(s["part"]),
                32,
                0,
                GOLD,
                "lm",
            )
            V.write(
                board,
                (x + 625, y + 388),
                " – ".join(s["local"]),
                28,
                0,
                CREAM,
                "rm",
            )
        board.save(folder / f"bang-{start//12+1:02}.jpg", quality=95, subsampling=0)


if __name__ == "__main__":
    for k in sys.argv[1:]:
        if k == "sheets":
            sheets()
        else:
            verify(k)
