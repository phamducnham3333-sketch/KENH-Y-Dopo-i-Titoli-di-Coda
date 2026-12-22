"""Check part 1 against the delivery encode and extract every scene midpoint."""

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
    if [s["row"] for s in scenes] != list(range(1, 56)):
        raise ValueError("Expected the 55 scenes of part one")
    out.mkdir(parents=True, exist_ok=True)
    thumbs = out / "midpoints"
    thumbs.mkdir(exist_ok=True)
    sheet = Image.new("RGB", (5 * 480, 11 * 302), "#161513")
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
            raw = proc.stdout.read(1280 * 720 * 3)
            im = Image.frombytes("RGB", (1280, 720), raw)
            im.save(thumbs / f"{i + 1:02d}.jpg", quality=95)
            if i + 1 in SAMPLES:
                im.save(out / f"scene{i + 1}.jpg", quality=96, subsampling=0)
            x, y = i % 5 * 480, i // 5 * 302
            sheet.paste(im.resize((480, 270), Image.Resampling.LANCZOS), (x, y))
            d.text(
                (x + 10, y + 275),
                f"{i + 1:02d}     {idx // 1800:02d}:{idx % 1800 / 30:05.2f}",
                fill="#F5B82E",
                font=font,
            )
        if proc.wait():
            raise RuntimeError("Video decode failed")
    sheet.save(out / "canh-01-55.jpg", quality=93)


if __name__ == "__main__":
    review(Path(sys.argv[1]), Path(sys.argv[2]))
