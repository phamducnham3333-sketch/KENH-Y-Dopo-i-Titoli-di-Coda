"""Il ciclone – static review. Run from repository root."""

import csv, json, io, subprocess, re, math
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageEnhance
from . import fanta_bocuc as B, vacanze as V
from .v3 import background, WHITE, CREAM, INK, GOLD

P = Path("episodes/il-ciclone")
O = Path("ban-nhap/il-ciclone/khung-duyet")
L = Image.Resampling.LANCZOS
full = "1 3 5 10a 26 28 35 40 62 69 86a 101 107 124 134 148 157 164 167a 173a 181 184b".split()


def save(name, data):
    (P / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def sec(t):
    m, s = t.split(":")
    return 60 * int(m) + float(s)


def build():
    rows = list(csv.DictReader((P / "bang_dung.csv").open(encoding="utf-8-sig")))
    assert len(rows) == 202 and sum(bool(r["chu_tren_hinh"]) for r in rows) == 66
    scenes = []
    offset = 0
    side = "right"
    audio = []
    for i, target in enumerate([249.6, 216, 254.9, 208.8], 1):
        name = f"audio_local/voice_p{i}.mp3"
        log = subprocess.run(
            [
                "ffmpeg",
                "-i",
                P / name,
                "-af",
                "silencedetect=n=-45dB:d=0.07",
                "-f",
                "null",
                "-",
            ],
            stderr=subprocess.PIPE,
            check=True,
        ).stderr.decode()
        last, dur = [
            float(re.findall("silence_" + k + ": ([0-9.]+)", log)[-1])
            for k in ("start", "end")
        ]
        assert abs(last - target) <= 0.3
        audio.append(dict(path=name, duration=dur, last=last))
        part = [r for r in rows if int(r["phan"]) == i]
        for r in part:
            n = r["canh"]
            f = r["file_anh"]
            k = r["bo_cuc"].split()[0]
            t = r["chu_tren_hinh"]
            a = offset + sec(r["tu"])
            b = offset + (dur if r == part[-1] else sec(r["den"]))
            assert abs(a - (scenes[-1]["end"] if scenes else 0)) < 0.00001
            s = dict(
                id=n,
                row=len(scenes) + 1,
                part=i,
                local=[r["tu"], r["den"]],
                start=a,
                end=b,
                style=k,
                layout="shots" if f else {"15": "map", "10": "counter"}.get(k, "note"),
                text=t,
                note=r["ghi_chu"],
            )
            if k == "10":
                s.update(target=50, label=t)
            if f:
                ref = dict(image=f)
                if n == "1":
                    ref["people"] = ["Lorena Forteza"]
                if n == "40":
                    ref["clip_dur"] = min(4.966667, b - a)
                if "Cắt trước" in s["note"]:
                    ref["crop"] = list(
                        map(float, re.findall(r"\d+\.\d+", s["note"])[:4])
                    )
                s["shots"] = [ref]
            if k in ["2", "4", "4e", "8/9", "13"] or n == "3":
                if n != "134":
                    side = "left" if side == "right" else "right"
                s["side"] = side
            scenes.append(s)
        offset += dur
    # Local PCM reference for the repository's single-track preflight.
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            *[arg for part in audio for arg in ("-i", P / part["path"])],
            "-filter_complex",
            "concat=n=4:v=0:a=1",
            P / "audio_local/voice.wav",
        ],
        check=True,
    )
    save(
        "design.json",
        dict(
            episode="il-ciclone",
            version=3,
            hook="B",
            first_side="left",
            motion_seed=1996,
            crossfade_sec=0,
            caption_default="solid-bottom-center",
            motif="La riconosci?",
            reuse_ok={
                x: "Theo bảng dựng"
                for x in "31/142/181 96/97 133/134 165/166 176/177".split()
            },
        ),
    )
    save(
        "storyboard.json",
        dict(
            episode="il-ciclone",
            audio="audio_local/voice.wav",
            audio_parts=audio,
            end=offset,
            assets_dir=".",
            design="design.json",
            scenes=scenes,
        ),
    )
    return scenes


import numpy as np


def load(s, at=2):
    ref = s["shots"][0]
    f = P / ref["image"]
    n = s["id"]
    if isinstance(at, Image.Image):
        f = at
    elif f.suffix == ".mp4":
        f = io.BytesIO(
            subprocess.check_output(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-ss",
                    str(at),
                    "-i",
                    f,
                    "-an",
                    "-frames:v",
                    "1",
                    "-f",
                    "image2pipe",
                    "-vcodec",
                    "png",
                    "-",
                ]
            )
        )
    p = ImageOps.exif_transpose(
        f if isinstance(f, Image.Image) else Image.open(f)
    ).convert("RGB")
    if "crop" in ref:
        p = p.crop(
            tuple(
                (math.ceil if i < 2 else math.floor)(v * d)
                for i, (v, d) in enumerate(zip(ref["crop"], p.size * 2))
            )
        )
    if n == "69":
        p = ImageOps.grayscale(p).convert("RGB")
    if n == "1":
        p = ImageEnhance.Brightness(p).enhance(1.14)
    if n == "1":
        p = ImageOps.crop(p, (124, 0, 124, 0))
    if n in ("122", "150b"):
        p = p.point([round(255 * (i / 255) ** 0.76) for i in range(256)] * 3)
    if n not in ("5", "1", "182", "56"):
        a = np.asarray(p.convert("L"))
        edges = []
        for arr in (a.T, a, a.T[::-1], a[::-1]):
            j = 0
            for line in arr[: int(len(arr) * 0.02)]:
                if line.std() > 3 or 23 < line.mean() < 232:
                    break
                j += 1
            edges.append(j)
        p = ImageOps.crop(p, tuple(edges))
    return p


def put(im, p, x, y):
    left, top = round(x - p.width / 2), round(y - p.height / 2)
    im.paste(p, (left, top))
    if p.info.get("frame_inset"):
        pad = p.info["frame_inset"]
        im.info["photo_box"] = (
            left + pad,
            top + pad,
            left + p.width - pad,
            top + p.height - pad,
        )


def fit(p, w, h, cy=0.34, cx=0.5):
    return ImageOps.fit(p, (w, h), L, centering=(cx, cy))


def framed(p, w, h, scale=10):
    z = min(w / p.width, h / p.height, scale)
    pad = 14
    tile = ImageOps.expand(p.resize(tuple(round(d * z) for d in p.size), L), pad, CREAM)
    tile.info["frame_inset"] = pad
    return tile


def line(im, x, y, t, z, w, c, limit):
    while V.metrics(t, z, w)[2] > limit:
        z -= 1
    assert z >= 44
    V.write(im, (x, y), t, z, w, c, "ms")


def block(im, x, y, t, z, w, c, width):
    rows = B.wrap_all(t, z, w, width)
    for i, r in enumerate(rows):
        line(
            im,
            x,
            y + round((i - (len(rows) - 1) / 2) * z * 1.28 + z * 0.33),
            r,
            z,
            w,
            c,
            width,
        )


def words(im, s, x, width):
    t = s["text"]
    n = s["id"]
    k = s["style"]
    if not t:
        return
    if n == "66":
        for j, name in enumerate(t.split(" · ")):
            line(im, x, 420 + j * 150, name, 94, 800, GOLD if j == 2 else CREAM, width)
    elif n == "28":
        for j, r in enumerate(t.replace(", ", ",|").split("|")):
            line(im, x, 510 + j * 125, r, 88, -1, WHITE, width)
    elif n in ("52", "67", "77"):
        q, _, name = t.partition(" — ")
        line(im, x, 540 if name else 590, q, 150, 700, WHITE, width)
        if name:
            line(im, x, 675, name, 60, 0, GOLD, width)
    elif k == "2":
        a, b, c = t.split(" · ")
        line(im, x, 335, a, 52, 0, CREAM, width)
        line(im, x, 500, b, 125, 900, GOLD, width)
        ImageDraw.Draw(im).rectangle((x - 115, 548, x + 115, 555), GOLD)
        block(im, x, 670, c, 76, 750, CREAM, width)
        line(im, x, 875, "Il ciclone · 1996", 52, 0, CREAM, width)
    elif n == "148":
        for y, r, z, c in [
            (270, "Oltre", 98, WHITE),
            (600, str(s.get("count", 50)), 360, GOLD),
            (806, "MILIARDI", 148, WHITE),
            (930, "di lire", 90, CREAM),
        ]:
            line(im, x, y, r, z, 850, c, width)
    elif t.startswith("«"):
        q, _, name = t.partition(" — ")
        block(im, x, 460 if name else 540, q, 88, 700, WHITE, width)
        if name:
            line(
                im,
                x,
                545 + len(B.wrap_all(q, 88, 700, width)) * 57,
                name,
                60,
                0,
                GOLD,
                width,
            )
    elif n in ["28", "87", "155"]:
        block(im, x, 540, t, 88, -1, WHITE, width)
    elif " · " in t:
        a, b = t.split(" · ", 1)
        line(im, x, 475, a, 132, 850, GOLD, width)
        block(im, x, 644, b, 81, 750, CREAM, width)
    else:
        block(im, x, 540, t, 98, 800, WHITE, width)


def geo(im, phase):
    d = ImageDraw.Draw(im)

    def xy(x, y):
        return round(960 + (x + 36) * 17), round(540 + (23 - y) * 17)

    for feature in json.loads(
        Path("episodes/fantaghiro/ne_110m_land.geojson").read_text()
    )["features"]:
        ring = feature["geometry"]["coordinates"][0]
        if any(-95 < x < 23 and -10 < y < 58 for x, y in ring):
            d.polygon([xy(*pt) for pt in ring], CREAM)
    a, b = xy(-74.07, 4.71), xy(2.65, 39.57)
    path = [
        (
            a[0] + (b[0] - a[0]) * u,
            a[1] + (b[1] - a[1]) * u - 145 * math.sin(math.pi * u),
        )
        for u in np.linspace(0, 1, 121)
    ]
    path = path[: 1 + round(120 * phase)]
    d.line(path, INK, 16)
    d.line(path, GOLD, 10)
    for (x, y), name in [(a, "Bogotá"), (b, "Palma di Maiorca")]:
        d.ellipse((x - 20, y - 20, x + 20, y + 20), GOLD, INK, 6)
        B.draw_label(im, name, x - B.label_box(name)[1] // 2, y + 38)


def render(s, at=2):
    im = background().copy()
    n = s["id"]
    k = s["style"]
    t = s["text"]
    if k == "15":
        geo(im, s.get("phase", 1))
    elif not s.get("shots"):
        words(im, s, 960, 1680)
    else:
        p = load(s, at)
        w, h = p.size
        cap = 3 if n == "184b" else 2.8 / s.get("reserve", 1)
        if "side" in s:
            left = s["side"] == "left"
            pw = min(960, int(w * 1080 / h))
            if k in ["4e", "13"] or n in ["163", "140"] or h * cap < 1080:
                pw = 960
                put(
                    im,
                    framed(
                        p,
                        752 if n in "5 101 140 153 157 163".split() else 870,
                        930,
                        cap,
                    ),
                    480 if left else 1440,
                    540,
                )
            else:
                center = {
                    "3": 0,
                    "10a": 0.64,
                    "32": 0.32,
                    "49": 0.84,
                    "76": 0.52,
                    "77": 0.72,
                    "92": 0.35,
                    "118": 0.04,
                    "132": 0.96,
                    "149": 0.14,
                    "168": 0.0,
                    "178": 0.29,
                }.get(n, 0.5)
                x = 0 if left else 1920 - pw
                im.paste(fit(p, pw, 1080, 0, center), (x, 0))
                im.info["photo_box"] = (x, 0, x + pw, 1080)
            words(im, s, 960 + pw // 2 if left else 960 - pw // 2, 1820 - pw)
        else:
            if (
                k == "4c"
                or (k != "4b" and max(1920 / w, 1080 / h) > cap)
                or h * cap < 1080
            ):
                put(im, framed(p, 1630, 906, cap), 960, 540)
            elif n == "56":
                im = fit(p, 1920, 1080, 0)
            elif k == "4b":
                put(im, p.resize((round(w * 1080 / h), 1080), L), 960, 540)
            else:
                im = fit(
                    p, 1920, 1080, 0 if n in ("115a", "180", "181", "65") else 0.14
                )
            if n == "1":
                ImageDraw.Draw(im).rectangle(
                    (50, 675, 98 + V.metrics("RICONOSCI?", 78, 850)[2], 926), INK
                )
                for y, r in [(775, "LA"), (898, "RICONOSCI?")]:
                    z = 78
                    fw = V.metrics(r, z, 850)[2]
                    ImageDraw.Draw(im).rectangle((50, y - 100, 98 + fw, y + 28), INK)
                    V.write(im, (74, y), r, z, 850, WHITE, "ls")
            elif n == "40":
                im = background().copy()
                put(im, fit(p, 1706, 960, 0), 960, 600)
                B.draw_label(im, t, 107, 0)
            elif t:
                if k in ["7", "16"]:
                    ImageDraw.Draw(im).rectangle((0, 905, 1920, 1080), INK)
                    line(im, 960, 1020, t, 78, 800, WHITE, 1790)
                else:
                    B.draw_label(im, t, 72, 902)
                    _, bw, bh, *_ = B.label_box(t)
                    im.info["label_box"] = (72, 902, 73 + bw, 903 + bh)
    return im


if __name__ == "__main__":
    O.mkdir(parents=True, exist_ok=True)
    scenes = build()
    for i, s in enumerate(scenes):
        j = i % 12
        if not j:
            sheet = Image.new("RGB", (1920, 4 * 410), INK)
        im = render(s)
        n = s["id"]
        if n in full:
            im.save(O / f"canh-{n}.jpg", quality=95, subsampling=0)
        x = j % 3 * 640
        y = j // 3 * 410
        sheet.paste(im.resize((640, 360), L), (x, y))
        V.write(
            sheet,
            (x + 15, y + 385),
            f"{n}     |     P{s['part']}     {' – '.join(s['local'])}",
            27,
            0,
            GOLD,
            "lm",
        )
        if j == 11 or i == 201:
            sheet.save(O / f"bang-{i//12+1:02}.jpg", quality=93)
            sheet.resize((810, 692)).save(f"/tmp/b{i//12+1}.jpg", quality=90)
