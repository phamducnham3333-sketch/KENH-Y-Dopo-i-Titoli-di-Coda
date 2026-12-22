"""Stream one scene at a time. Reuse converted static frames, never cached timestamps."""

import math
import av
import numpy as np
from .brand import W, H, FPS
from .v3 import build


def encode(sb, ctx, path, crf):
    scenes = sb["scenes"]
    with av.open(path, mode="w") as output:
        stream = output.add_stream("libx264", rate=FPS)
        codec=stream.codec_context
        codec.width, codec.height, codec.pix_fmt = W, H, "yuv420p"
        codec.options = {"crf": str(crf), "preset": "veryfast", "threads": "3"}
        last = None
        for sc in scenes:
            print(f"{sc['row']}/{len(scenes)}", flush=True)
            ctx._img.clear()
            fn = build(ctx, sc, scenes[0]["shots"])
            a, b = sc["start"], sc["end"]
            for i in range(round(a * FPS), math.ceil(b * FPS - 1e-7)):
                ctx.now = i / FPS
                im = fn(ctx.now - a, b - a)
                if im is not last:
                    vf = av.VideoFrame.from_ndarray(
                        np.asarray(im), format="rgb24"
                    ).reformat(format="yuv420p")
                    last = im
                vf.pts = i
                for packet in stream.encode(vf):
                    output.mux(packet)
        for packet in stream.encode():
            output.mux(packet)
