"""Check episode against the delivery encode and extract every scene midpoint."""

import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "episodes/vacanze-di-natale"
SAMPLES = {1, 2, 4, 19, 25, 30, 33, 43, 44, 47, 52, 55}


def review(video, out):
    scenes = json.loads((BASE / "storyboard.json").read_text())["scenes"]
    full = len(scenes) == 189
    cols, rows = (9, 21) if full else (5, 11)
    w, h = (1920, 1080) if full else (1280, 720)
    if [s["row"] for s in scenes] != list(range(1, cols * rows + 1)):
        raise ValueError("Invalid scene sequence")
    out.mkdir(parents=True, exist_ok=True)
    thumbs = out / "midpoints"
    thumbs.mkdir(exist_ok=True)
    sheet = Image.new("RGB", (cols * 480, rows * 302), "#161513")
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(
        str(ROOT / "brand/fonts/AtkinsonHyperlegible-Bold.ttf"), 22
    )
    # Decode one frame from the actual MP4 at each midpoint. Select by frame
    # number so a seek to a nearby keyframe cannot change the chosen shot.
    indices = [round((s["start"] + s["end"]) * 15) for s in scenes]
    select = "select=" + "+".join(f"eq(n\\,{i})" for i in indices)
    args = [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        str(video),
        "-an",
        "-vf",
        select,
        "-fps_mode",
        "passthrough",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-",
    ]
    with subprocess.Popen(args, stdout=subprocess.PIPE) as proc:
        for i, idx in enumerate(indices):
            raw = proc.stdout.read(w * h * 3)
            im = Image.frombytes("RGB", (w, h), raw)
            im.save(thumbs / f"{i + 1:02d}.jpg", quality=95)
            if not full and i + 1 in SAMPLES:
                im.save(out / f"scene{i + 1}.jpg", quality=96, subsampling=0)
            x, y = i % cols * 480, i // cols * 302
            sheet.paste(im.resize((480, 270), Image.Resampling.LANCZOS), (x, y))
            d.text(
                (x + 10, y + 275),
                f"{i + 1:02d}     {idx // 1800:02d}:{idx % 1800 / 30:05.2f}",
                fill="#F5B82E",
                font=font,
            )
        if proc.wait():
            raise RuntimeError("Video decode failed")
    sheet.save(out / ("bang-189-canh.jpg" if full else "canh-01-55.jpg"), quality=93)


if __name__ == "__main__":
    review(Path(sys.argv[1]), Path(sys.argv[2]))
