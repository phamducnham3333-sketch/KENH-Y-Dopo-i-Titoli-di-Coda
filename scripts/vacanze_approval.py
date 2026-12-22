"""Render only the ten requested review frames, without draft markers or audio."""

import csv
import json
from pathlib import Path
import sys
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.ctx import Ctx
from engine.vacanze import build

BASE = ROOT / "episodes/vacanze-di-natale"
OUT = ROOT / "ban-nhap/vacanze-full/khung-duyet"
CROPS = {
    85: None,
    101: (115, 0, 615, 325),
    118: (111, 0, 600, 350),
    140: (0, 73, 1280, 720),
}


def sec(value):
    m, s = value.split(":")
    return 60 * int(m) + float(s)


def later():
    sizes = {r["anh"]: r for r in csv.DictReader((BASE / "co_anh.csv").open())}
    rows = load_workbook(BASE / "phan_canh_v12.xlsx", read_only=True, data_only=True)[
        "1. Phân cảnh"
    ]
    for row in rows.values:
        if str(row[0]) not in ("85", "101", "118", "140"):
            continue
        n = int(row[0])
        start, end = map(sec, row[1].split(" – "))
        file = next((BASE / "images").glob(f"{n}.*")).name
        spec = sizes[file]
        ref = dict(
            image=file,
            mode=spec["kieu"],
            bounds=[
                int(spec[k]) for k in ("rong_hien_thi_toi_da", "cao_hien_thi_toi_da")
            ],
        )
        if CROPS[n]:
            ref["crop"] = [
                v / int(spec[k]) for v, k in zip(CROPS[n], ["rong_goc", "cao_goc"] * 2)
            ]
        sc = dict(
            row=n,
            start=start,
            end=end,
            text=row[8] or "",
            caption_at=0,
            location=False,
            push=False,
            shots=[],
        )
        if n in (118, 140):
            sc.update(**ref, layout="name_card", contain=True)
        else:
            sc.update(layout="shots", shots=[ref])
        yield sc


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ctx = Ctx(BASE / "images")
    scenes = json.loads((BASE / "storyboard.json").read_text())["scenes"]
    wanted = [scenes[i - 1] for i in (1, 2, 19, 23, 44, 46)] + list(later())
    assert len(wanted) == 10
    for sc in wanted:
        n = sc["row"]
        duration = sc["end"] - sc["start"]
        t = duration - 1 / 30 if n in (2, 46) else duration / 2
        frame = build(ctx, sc, scenes[0]["shots"])(t, duration)
        assert frame.size == (1920, 1080)
        frame.save(OUT / f"canh-{n:03d}.jpg", quality=96, subsampling=0)


if __name__ == "__main__":
    main()
