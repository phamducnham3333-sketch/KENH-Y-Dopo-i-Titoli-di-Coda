"""python episodes/vacanze-di-natale/sua_bo_cuc/render_bocuc.py stills OUTDIR [rows...]
   python episodes/vacanze-di-natale/sua_bo_cuc/render_bocuc.py video OUT.mkv"""
import sys, os, json, subprocess
sys.path.insert(0, os.getcwd())
from engine import vacanze as V, bocuc
V.build = bocuc.build
from engine.ctx import Ctx
from engine.render import load_design
from engine.v3 import build
from engine.brand import FPS, W, H
import numpy as np

EP = "episodes/vacanze-di-natale"
sb = json.load(open(f"{EP}/storyboard_bocuc.json", encoding="utf-8"))
design = load_design(sb, EP)
ctx = Ctx(os.path.join(EP, sb.get("assets_dir", "assets")), design)
opening = sb["scenes"][0]["shots"]
mode, out = sys.argv[1], sys.argv[2]
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    rows = [int(x) for x in sys.argv[3:]] or [s["row"] for s in sb["scenes"]]
    for sc in sb["scenes"]:
        if sc["row"] not in rows:
            continue
        fn = build(ctx, sc, opening)
        d = sc["end"] - sc["start"]
        t = d * 0.5
        ctx.now = sc["start"] + t
        fn(t, d).convert("RGB").save(f"{out}/{sc['row']:03d}.jpg", quality=90)
else:
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14",
                           "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    last, buf = None, None
    for sc in sb["scenes"]:
        print(sc["row"], flush=True)
        ctx._img.clear()
        fn = build(ctx, sc, opening)
        a, b = sc["start"], sc["end"]
        import math
        for i in range(round(a * FPS), math.ceil(b * FPS - 1e-7)):
            ctx.now = i / FPS
            im = fn(ctx.now - a, b - a)
            if im is not last:
                buf = np.asarray(im.convert("RGB")).tobytes()
                last = im
            ff.stdin.write(buf)
    ff.stdin.close(); ff.wait()
