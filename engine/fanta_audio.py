"""Mix narration once and split on the exact sample shared by A and B."""

import json, subprocess, sys
import numpy as np
from .fanta_video import P, parts, scenes, out, flash
from .sfx import clip, SR


def pcm(path):
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-i",
            str(path),
            "-vn",
            "-ar",
            str(SR),
            "-ac",
            "2",
            "-f",
            "f32le",
            "-",
        ]
    )
    return np.frombuffer(raw, "<f4").reshape(-1, 2)


def target(k):
    return out / f"fantaghiro-{k}.mp4"


def mix():
    voice = pcm(P / "audio_local/voice.mp3")
    m = voice.copy()
    spans = []
    for s in scenes:
        if not s["text"]:
            continue
        n = s["id"]
        for start in (
            [s["start"], 877.5]
            if n == "154"
            else [783.6 if n == "139" else s["start"] + (2 / 30 if n in flash else 0)]
        ):
            kind = "tick" if n in ("10", "109") else "whoosh"
            snd, offset = clip(kind)
            first = round(-offset * SR)
            x = snd[first : first + round(SR * (1 if kind == "tick" else 0.51))].copy()
            x[-2400:] *= np.linspace(1, 0, 2400)[:, None]
            i = round(start * SR)
            ref = voice[max(0, i - SR // 2) : i + SR]
            x *= min(
                0.25,
                np.max(np.abs(ref)) * 0.12 / np.max(np.abs(x)),
                np.sqrt(np.mean(ref**2) / np.mean(x**2)) * 0.2,
            )
            m[i : i + len(x)] += x
            spans.append((start, start + len(x) / SR, kind))
    m *= min(1, 10 ** (-2.5 / 20) / np.max(np.abs(m)))
    print("voice samples", len(m), "events", len(spans))
    for k, (lo, hi) in parts.items():
        m[lo * 1600 : hi * 1600].tofile("/tmp/" + k + ".pcm")
        events = [
            [a - lo / 30, b - lo / 30, c] for a, b, c in spans if lo / 30 <= a < hi / 30
        ]
        assert all(0 <= a < b <= (hi - lo) / 30 for a, b, c in events)
        assert all(a[1] <= b[0] for a, b in zip(events, events[1:]))
        sidecar = str(target(k)) + ".sfx.json"
        with open(sidecar, "w") as f:
            json.dump({"audible": events}, f)
        with open("/tmp/" + k + ".json", "w") as f:
            json.dump(dict(end=(hi - lo) / 30), f)


def mux(k):
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            "/tmp/" + k + ".mp4",
            "-f",
            "f32le",
            "-ar",
            str(SR),
            "-ac",
            "2",
            "-i",
            "/tmp/" + k + ".pcm",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-movflags",
            "+faststart",
            str(target(k)),
        ],
        check=True,
    )
    print(k, target(k).stat().st_size)


if __name__ == "__main__":
    for k in sys.argv[1:]:
        if k == "mix":
            mix()
        else:
            mux(k)
