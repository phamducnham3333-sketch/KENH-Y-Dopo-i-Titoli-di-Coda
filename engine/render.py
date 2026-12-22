"""Dựng video từ storyboard.json.

    python -m engine.render episodes/<tập>/storyboard.json --out out/<tập>.mp4 [--start 0 --end 60] [--stills dir]

Luôn chạy preflight trước (python scripts/preflight.py ...). Bản dựng kiểm tra âm thanh hiệu ứng không chồng nhau
và từ chối xuất nếu có. Kết quả: MP4 1920×1080 30 fps H.264 + AAC, kèm <out>.sfx.json (dòng thời gian âm thanh).
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image

from . import sfx as SFX
from .brand import B, FPS, H, MOTION, W
from .ctx import Ctx
from .layouts import build
from .storyboard import load


def make_frame_fn(sb, ctx):
    if ctx.design.get("version") == 3:
        from .v3 import build as build_v3
        opening = sb["scenes"][0]["shots"]
        scenes = [(s["start"], s["end"], build_v3(ctx, s, opening)) for s in sb["scenes"]]
        def cut(t):
            a, b, fn = next((r for r in scenes if r[0] <= t < r[1]), scenes[-1])
            return fn(t-a, b-a).copy()
        return cut, scenes
    scenes = [(s["start"], s["end"], build(ctx, s)) for s in sb["scenes"]]
    xf = MOTION["scene_crossfade_sec"]

    def frame(t):
        for k, (a, b, fn) in enumerate(scenes):
            if a <= t < b or k == len(scenes) - 1:
                img = fn(t - a, b - a).convert("RGB")
                if k > 0 and t - a < xf:
                    pa, pb, pfn = scenes[k - 1]
                    img = Image.blend(pfn(pb - pa - 1e-3, pb - pa).convert("RGB"), img, (t - a) / xf)
                return img
    return frame, scenes


def music_track(path, dur, sb, out_wav):
    """Nhạc nền theo bộ tập 1: 12% dưới giọng, 30% ở đầu và 20 s cuối, 7% ở cảnh tưởng niệm; lặp crossfade 2,5 s."""
    m = B["music"]
    sr = 48000
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ar", str(sr), "-ac", "2", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float32) / 32768
    xf = int(m["loop_crossfade_sec"] * sr)
    n = int(dur * sr)
    out = a.copy()
    while len(out) < n:
        ramp = np.linspace(0, 1, xf)[:, None]
        out = np.concatenate([out[:-xf], out[-xf:] * (1 - ramp) + a[:xf] * ramp, a[xf:]])
    out = out[:n]
    t = np.arange(n) / sr
    vol = np.full(n, m["under_voice"], np.float32)
    vol[t < m["intro_sec"]] = m["intro_outro"]
    if sb.get("full_episode"):
        vol[t > dur - B["end_screen_sec"]] = m["intro_outro"]
    for s in sb["scenes"]:
        if s.get("memoriam") or s.get("layout") == "memoriam":
            vol[(t >= s["start"]) & (t < s["end"])] = m["memoriam"]
    vol = np.convolve(vol, np.ones(sr // 2) / (sr // 2), "same")  # chuyển mức êm
    out *= vol[:, None]
    import wave
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())


def load_design(sb, base):
    from . import canvas, layouts
    d = {}
    if sb.get("design") and os.path.exists(os.path.join(base, sb["design"])):
        d = json.load(open(os.path.join(base, sb["design"]), encoding="utf-8"))
    canvas._design.clear(); canvas._design.update(d); canvas._bg.clear()
    layouts._DESIGN.clear(); layouts._DESIGN.update(d)
    return d


def draft_overlay(img, t, scenes_sb):
    """Bản nháp: ghi số dòng bảng phân cảnh + thời gian ở góc dưới phải (chỉ để soát, không có ở bản cuối)."""
    from PIL import ImageDraw, ImageFont
    sc = next((s for s in scenes_sb if s["start"] <= t < s["end"]), scenes_sb[-1])
    if sc.get("revision") == 2:
        from .vacanze import marker
        marker(img, sc["row"])
        return img
    if scenes_sb[0]["layout"] == "ensemble":
        from .v3 import box, GOLD
        box(img, str(sc["row"]), W-54, H-42, 44, 92, "label", GOLD, pad=10)
        return img
    r = sc.get("rows", [sc.get("row"), sc.get("row")])
    txt = f"dòng {r[0]}" + (f"–{r[1]}" if r[1] != r[0] else "") + f"  {int(t // 60)}:{t % 60:04.1f}  {sc['layout']}"
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
    d = ImageDraw.Draw(img)
    w = d.textlength(txt, font=f)
    d.rectangle([W - w - 40, H - 70, W - 10, H - 16], fill=(0, 0, 0))
    d.text((W - w - 25, H - 62), txt, font=f, fill=(255, 230, 0))
    return img


def render(sb_path, out, start=0.0, end=None, stills=None, crf=18, draft=False):
    sb = load(sb_path)
    base = os.path.dirname(os.path.abspath(sb_path))
    design = load_design(sb, base)
    ctx = Ctx(os.path.join(base, sb.get("assets_dir", "assets")), design)
    streaming = sb.get("full_episode") and design.get("revision")==2 and not (start or draft or stills) and end is None
    if not streaming:
        frame, scenes = make_frame_fn(sb, ctx)
    end = min(end or sb["end"], sb["end"])
    if stills:
        os.makedirs(stills, exist_ok=True)
        for k, (a, b, _) in enumerate(scenes):
            frame(a + (b - a) * 0.8).save(os.path.join(stills, f"canh{k + 1:02d}.jpg"), quality=88)
        ctx.events.clear(); ctx._seen.clear()
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    tmp = out + ".video.mp4"
    if streaming:
        from .full_encode import encode
        encode(sb, ctx, tmp, crf)
    else:
        vf = ["-vf", "scale=1280:720"] if draft else []
        pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                               "-r", str(FPS), "-i", "-", *vf, "-c:v", "libx264", "-preset", "veryfast" if draft else "medium",
                               "-crf", str(23 if draft else crf), "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for i in range(int(round(start * FPS)), int(round(end * FPS))):
            ctx.now = i / FPS - start
            img = frame(i / FPS)
            if draft:
                img = draft_overlay(img, i / FPS, sb["scenes"])
            pr.stdin.write(img.tobytes())
        pr.stdin.close()
        if pr.wait():
            raise SystemExit("ffmpeg lỗi khi ghi hình")
    dur = end - start
    sp = SFX.check_overlap(ctx.events)
    sfx_wav, mus_wav = out + ".sfx.wav", out + ".music.wav"
    SFX.render(ctx.events, dur, sfx_wav)
    json.dump({"events": ctx.events, "audible": [[round(a, 3), round(b, 3), k] for a, b, k, _ in sp]},
              open(out + ".sfx.json", "w"), ensure_ascii=False, indent=1)
    voice = os.path.join(base, sb["audio"])
    inputs = ["-i", tmp, "-ss", str(start), "-t", str(dur), "-i", voice, "-i", sfx_wav]
    mix = "[1:a][2:a]amix=inputs=2:normalize=0[m0]"
    last = "m0"
    music = sb.get("music")
    if music and os.path.exists(os.path.join(base, music)):
        music_track(os.path.join(base, music), dur, sb, mus_wav)
        inputs += ["-i", mus_wav]
        mix += ";[m0][3:a]amix=inputs=2:normalize=0[m1]"
        last = "m1"
    else:
        print("Chưa có nhạc nền (storyboard.music) — dựng không nhạc.", file=sys.stderr)
    if streaming:
        mix += f";[{last}]alimiter=limit=0.78:level=false:latency=true[a]"
    else:
        mix += f";[{last}]alimiter=limit=0.85:level=false,afade=t=out:st={max(0, dur - 0.6)}:d=0.6[a]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", mix, "-map", "0:v", "-map", "[a]",
                    "-t", str(dur), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    for p in (tmp, sfx_wav, mus_wav):
        if os.path.exists(p):
            os.remove(p)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("storyboard")
    ap.add_argument("--out", required=True)
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float)
    ap.add_argument("--stills")
    ap.add_argument("--draft", action="store_true", help="bản nháp 720p có số dòng bảng phân cảnh ở góc dưới phải")
    a = ap.parse_args(argv)
    print(render(a.storyboard, a.out, a.start, a.end, a.stills, draft=a.draft))


if __name__ == "__main__":
    main()
