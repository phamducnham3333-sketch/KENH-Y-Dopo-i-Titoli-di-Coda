"""Bảng soát ảnh theo storyboard: mỗi ô = một ảnh, ghi số dòng, người trong ảnh (theo chú thích nguồn) và chữ trên màn hình.
Chủ kênh/người dựng xem để bắt lỗi chọn nhầm người trùng tên, xưa/nay là hai người khác nhau.

    python scripts/review_sheet.py episodes/<tập>/storyboard.json out/<tập>_review
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import storyboard  # noqa: E402

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def main(sb_path, out):
    sb = storyboard.load(sb_path)
    base = os.path.dirname(os.path.abspath(sb_path))
    assets = os.path.join(base, sb.get("assets_dir", "assets"))
    f, fb = ImageFont.truetype(FONT, 15), ImageFont.truetype(FONT.replace("Sans.", "Sans-Bold."), 17)
    cells = []
    for sc in sb["scenes"]:
        refs = storyboard.image_refs(sc)
        for k, r in enumerate(refs):
            row = r.get("row", sc.get("row"))
            ppl = ", ".join(r.get("people") or sc.get("for", []) or []) or "—"
            if r.get("others"):
                ppl += " | " + ", ".join(r["others"])
            txt = (sc.get("text", "") if k == 0 else "").replace("\n", " / ")
            cells.append((row, sc["layout"], r["image"], r.get("crop"), ppl, txt, r.get("note") or sc.get("note", "")))
    os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
    cols, tw, th = 5, 384, 330
    per = cols * 4
    for s in range(0, len(cells), per):
        chunk = cells[s:s + per]
        sh = Image.new("RGB", (cols * tw, ((len(chunk) + cols - 1) // cols) * th), (20, 20, 20))
        d = ImageDraw.Draw(sh)
        for i, (row, lay, img, crop, ppl, txt, note) in enumerate(chunk):
            x, y = (i % cols) * tw, (i // cols) * th
            try:
                im = Image.open(os.path.join(assets, img)).convert("RGB")
                if crop:
                    w, h = im.size
                    im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
                im.thumbnail((tw - 8, 210))
                sh.paste(im, (x + 4, y + 4))
            except Exception as e:  # noqa: BLE001
                d.text((x + 8, y + 90), f"THIẾU/LỖI ẢNH: {e}"[:60], font=f, fill=(255, 80, 80))
            d.text((x + 6, y + 218), f"dòng {row} · {lay}", font=fb, fill=(255, 220, 0))
            d.text((x + 6, y + 240), ppl[:44], font=f, fill=(230, 230, 230))
            d.text((x + 6, y + 260), txt[:44], font=f, fill=(214, 175, 90))
            d.text((x + 6, y + 280), img[:46], font=f, fill=(150, 150, 150))
            if note:
                d.text((x + 6, y + 300), note[:46], font=f, fill=(255, 120, 120))
        sh.save(f"{out}_{s // per + 1:02d}.jpg", quality=82)
    print(f"{len(cells)} ảnh → {out}_*.jpg")


if __name__ == "__main__":
    main(*sys.argv[1:3])
