"""Chống «nội dung lặp lại» (reused content): mỗi tập có design.json riêng, phải khác các tập gần nhất.

    python scripts/check_design.py episodes/<tập>/design.json

Luật: khác ít nhất 3 trong các trường VARY so với từng tập trong 3 tập gần nhất (theo thời gian sửa file);
motion_seed không trùng; motion_order là hoán vị của 6 kiểu chuyển động đã duyệt; motif phải bám chủ đề tập
(motif mới là ĐỀ XUẤT, chỉ dựng sau khi chủ kênh duyệt). Nhận diện kênh (màu, font, bố cục đã duyệt) KHÔNG đổi theo tập.
"""
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VARY = ["motion_order", "crossfade_sec", "velvet_grain", "first_side", "caption_default", "motif"]
CYCLE = json.load(open(os.path.join(ROOT, "brand", "brand.json"), encoding="utf-8"))["motion"]["cycle"]


def check(path, others=None):
    d = json.load(open(path, encoding="utf-8"))
    errs = []
    if sorted(d.get("motion_order", CYCLE)) != sorted(CYCLE):
        errs.append("motion_order phải là hoán vị của 6 kiểu chuyển động đã duyệt")
    if d.get("version") == 3:
        if d.get("crossfade_sec") != 0:
            errs.append("v3 cần cắt thẳng")
    elif not 0.25 <= d.get("crossfade_sec", 0.3) <= 0.6:
        errs.append("crossfade_sec ngoài khoảng 0.25–0.6 s")
    if others is None:
        files = [f for f in glob.glob(os.path.join(ROOT, "episodes", "*", "design.json")) if os.path.abspath(f) != os.path.abspath(path)]
        files.sort(key=os.path.getmtime, reverse=True)
        others = [json.load(open(f, encoding="utf-8")) for f in files[:3]]
    for o in others:
        if o.get("motion_seed") == d.get("motion_seed"):
            errs.append(f"motion_seed trùng tập {o.get('episode')}")
        diff = [k for k in VARY if o.get(k) != d.get(k)]
        if len(diff) < 3:
            errs.append(f"chỉ khác tập {o.get('episode')} ở {diff}: cần khác ít nhất 3 trường trong {VARY}")
    return errs


if __name__ == "__main__":
    errs = check(sys.argv[1])
    for e in errs:
        print("ERROR", e)
    print(f"check_design: {len(errs)} lỗi")
    sys.exit(1 if errs else 0)
