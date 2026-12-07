"""Lập bảng ảnh đánh số để chọn ảnh cho từng cảnh.

    python scripts/contact_sheet.py episodes/<tập>/assets episodes/<tập>/review

Ghi review/index.json (số, tên file, kích thước) và review/sheet_XX.jpg (24 ảnh mỗi tấm). Ảnh dưới 950 px rộng
được đánh dấu "nhỏ": chỉ dùng trên nền nhung (đứng im) hoặc ảnh lướt dưới 3 giây.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def main(src, out):
    os.makedirs(out, exist_ok=True)
    files = sorted(f for f in os.listdir(src) if not f.lower().endswith((".mp4", ".mov", ".txt", ".json")))
    f = ImageFont.truetype(FONT, 22) if os.path.exists(FONT) else ImageFont.load_default()
    idx, ims = [], []
    for i, fn in enumerate(files):
        try:
            im = Image.open(os.path.join(src, fn))
            im.load()
            im = im.convert("RGB")
            idx.append({"n": i, "file": fn, "size": im.size, "small": im.size[0] < 950})
            ims.append((i, im))
        except Exception as e:  # noqa: BLE001
            idx.append({"n": i, "file": fn, "error": str(e)[:80]})
    json.dump(idx, open(os.path.join(out, "index.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for s in range(0, len(ims), 24):
        sheet = Image.new("RGB", (6 * 320, 4 * 230), "black")
        d = ImageDraw.Draw(sheet)
        for k, (i, im) in enumerate(ims[s:s + 24]):
            t = im.copy()
            t.thumbnail((316, 200))
            x, y = (k % 6) * 320, (k // 6) * 230
            sheet.paste(t, (x + 2, y + 2))
            d.text((x + 4, y + 202), f"#{i} {im.size[0]}x{im.size[1]}", font=f, fill="yellow")
        sheet.save(os.path.join(out, f"sheet_{s // 24:02d}.jpg"), quality=85)
    print(f"{len(ims)} ảnh → {out}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
