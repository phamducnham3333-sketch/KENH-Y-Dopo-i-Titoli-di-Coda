"""Kiểm tra storyboard theo luật kênh TRƯỚC khi dựng. Có lỗi → không được dựng.

    python scripts/preflight.py episodes/<tập>/storyboard.json

Lỗi (ERROR) chặn dựng; cảnh báo (WARN) phải được người dựng đọc và ghi lý do trong "note" của cảnh.
"""
import json
import os
import re
import subprocess
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import storyboard  # noqa: E402

# Ảnh AI / khôi phục / nâng cấp: cấm dùng (luật kênh mục 5)
BANNED_NAME = re.compile(r"(khoi phuc|phuc hoi|restor|upscal|enhanc|remini|colori[sz]|midjourney|dall-?e|"
                         r"stable.?diffusion|\bai\b|ai[-_ ]gen|generated|gemini|chatgpt)", re.I)
# Logo đài / ảnh ghép "ieri e oggi" của trang khác: không dùng nguyên, phải cắt
LOGO_NAME = re.compile(r"(\brai\b|mediaset|canale ?5|italia ?1|ieri[-_ ]e[-_ ]oggi|prima[-_ ]e[-_ ]dopo|watermark)", re.I)
BW_LAYOUT_WORDS = ("in memoria", "memoriam", "r.i.p", "rip ", "†")


def fold(s):
    s = unicodedata.normalize("NFKD", s or "")
    return "".join(c for c in s if not unicodedata.combining(c)).lower()


def norm_text(s):
    s = (s or "").replace("\n", " ").replace("“", "«").replace("”", "»").replace('"', "")
    return re.sub(r"\s+", " ", s).strip().upper()


def audio_dur(path):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                             capture_output=True, text=True).stdout.strip()
        return float(out)
    except ValueError:
        return None


def check(sb_path, check_files=True):
    errs, warns = [], []
    E = lambda m: errs.append(m)  # noqa: E731
    Wn = lambda m: warns.append(m)  # noqa: E731
    base = os.path.dirname(os.path.abspath(sb_path))
    try:
        sb = storyboard.load(sb_path)
    except ValueError as e:
        return [str(e)], []
    src = {}
    if sb.get("source"):
        sp = os.path.join(base, sb["source"])
        if os.path.exists(sp):
            src = json.load(open(sp, encoding="utf-8"))
        else:
            E(f"không thấy source.json: {sp}")
    cast = {c["name"]: c for c in src.get("cast", [])}
    rows = {r["row"]: r for r in src.get("rows", [])}
    assets = os.path.join(base, sb.get("assets_dir", "assets"))

    # --- audio / thời lượng
    end = sb["end"]
    if check_files:
        ap = os.path.join(base, sb["audio"])
        if not os.path.exists(ap):
            E(f"thiếu audio giọng đọc: {sb['audio']}")
        else:
            d = audio_dur(ap)
            if d and end > d + 0.05:
                E(f"storyboard kết thúc {end}s nhưng audio chỉ dài {d:.2f}s")
        if sb.get("music") and not os.path.exists(os.path.join(base, sb["music"])):
            Wn(f"chưa có file nhạc nền {sb['music']} (Precious Memories – Shane Ivers, CC BY 4.0): video sẽ không có nhạc")
    if not sb.get("music"):
        Wn("storyboard không khai báo nhạc nền")

    # --- cảnh liền nhau
    prev = 0.0
    for i, sc in enumerate(sb["scenes"], 1):
        if abs(sc["start"] - prev) > 0.01:
            E(f"cảnh {i}: bắt đầu {sc['start']} không nối liền cảnh trước ({prev})")
        if sc["end"] <= sc["start"]:
            E(f"cảnh {i}: end ≤ start")
        prev = sc["end"]
    if abs(prev - end) > 0.01:
        E(f"cảnh cuối kết thúc {prev} ≠ end {end}")

    # --- 3 giây đầu phải có mặt người
    first = [sc for sc in sb["scenes"] if sc["start"] < sb.get("first_face_sec", 3)]
    if first and not any(r.get("people") for sc in first for r in storyboard.image_refs(sc)):
        E("3 giây đầu chưa có khuôn mặt diễn viên")

    # --- full episode: end screen 20s
    if sb.get("full_episode"):
        last = sb["scenes"][-1]
        if last.get("layout") != "end_screen" and last["end"] - last["start"] < 20:
            E("tập đầy đủ phải có end screen 20 giây ở cuối")

    sides = []
    for i, sc in enumerate(sb["scenes"], 1):
        tag = f"cảnh {i} (dòng {sc.get('row', '?')}, {sc['layout']})"
        lay = sc["layout"]
        dur = sc["end"] - sc["start"]

        # chữ trên màn hình khớp bảng phân cảnh
        row = rows.get(sc.get("row"))
        st = (row or {}).get("screen_text", "").strip()
        shown = sc.get("text", "")
        if row is not None:
            if st and norm_text(shown) != norm_text(st):
                E(f"{tag}: chữ trên màn hình «{shown}» khác bảng phân cảnh «{st}»")
            if not st and shown:
                Wn(f"{tag}: có chữ «{shown}» nhưng bảng phân cảnh để trống")
            if lay in ("portrait_text", "counter", "quote", "versus", "name_card") and not st:
                Wn(f"{tag}: bố cục có chữ nhưng bảng phân cảnh không ghi chữ")
        if any(w in fold(shown) for w in BW_LAYOUT_WORDS):
            sc_ppl = {p for r in storyboard.image_refs(sc) for p in r.get("people", [])} | set(sc.get("people", []))
            if not sc_ppl or any(cast.get(p, {}).get("alive", True) for p in sc_ppl):
                E(f"{tag}: chữ tưởng niệm «{shown}» khi người trong cảnh còn sống: cấm")

        # A/B luân phiên
        if lay in ("portrait_text", "name_card"):
            if sc.get("side"):
                sides.append((i, sc["side"]))

        # thẻ tên: chỉ người đó
        if lay == "name_card":
            ppl = sc.get("people", [])
            if len(ppl) != 1:
                E(f"{tag}: thẻ tên chỉ được có đúng 1 người trong ảnh (đang có {ppl})")
            elif fold(sc["name"]) != fold(ppl[0]):
                E(f"{tag}: tên trên thẻ «{sc['name']}» khác người trong ảnh «{ppl[0]}»")
            if not sc.get("solo"):
                E(f"{tag}: ảnh thẻ tên phải là ảnh 1 người (đặt \"solo\": true sau khi đã kiểm tra hoặc cắt ảnh)")
            c = cast.get(ppl[0]) if ppl else None
            if c and fold(sc.get("role", "")) not in fold(c.get("role", "")) and fold(c.get("role", "")) not in fold(sc.get("role", "")):
                Wn(f"{tag}: vai «{sc.get('role')}» khác bảng nhân vật «{c.get('role')}»")

        # đoạn clip gốc ≤ 5s
        for r in storyboard.image_refs(sc):
            img = r.get("image")
            if img and img.lower().endswith((".mp4", ".mov", ".webm")):
                cd = r.get("clip_dur", dur)
                if cd > sb.get("clip_max_sec", 5):
                    E(f"{tag}: clip gốc {img} dài {cd}s (tối đa 5s, tắt tiếng)")

        for r in storyboard.image_refs(sc):
            img = r.get("image")
            ppl = r.get("people", [])
            if not img:
                continue
            f = fold(img)
            if BANNED_NAME.search(f) or r.get("ai") or r.get("restored"):
                E(f"{tag}: ảnh «{img}» là ảnh AI/khôi phục/nâng cấp: cấm dùng")
            if (LOGO_NAME.search(f) or r.get("logo")) and not r.get("crop"):
                E(f"{tag}: ảnh «{img}» có logo đài/ảnh ghép của trang khác: phải cắt (crop) trước khi dùng")
            if r.get("family"):
                E(f"{tag}: ảnh «{img}» có vợ/chồng/con của diễn viên: cấm dùng")
            for p in ppl:
                if cast and p not in cast:
                    E(f"{tag}: «{p}» không có trong bảng nhân vật (kiểm tra chính tả)")
                elif cast and "không ảnh vợ" in fold(cast[p].get("notes", "")) and r.get("family"):
                    E(f"{tag}: «{p}»: không dùng ảnh vợ/con")
            # đen trắng / tưởng niệm chỉ cho người đã mất
            if r.get("bw") or sc.get("memoriam") or lay == "memoriam":
                living = [p for p in ppl if cast.get(p, {}).get("alive", True)]
                if not ppl or living:
                    E(f"{tag}: đen trắng/tưởng niệm cho người còn sống {living or '(không ghi người)'}: cấm")
            if check_files:
                fp = os.path.join(assets, img)
                if not os.path.exists(fp):
                    E(f"{tag}: thiếu ảnh {img}")
                else:
                    try:
                        from PIL import Image
                        with Image.open(fp) as im:
                            im.size
                    except Exception as e:  # noqa: BLE001
                        E(f"{tag}: không mở được ảnh {img}: {e}")

    for (i1, s1), (i2, s2) in zip(sides, sides[1:]):
        if s1 == s2:
            Wn(f"cảnh {i1} và {i2} cùng phía {s1}: bố cục A/B nên luân phiên")
    return errs, warns


def main():
    errs, warns = check(sys.argv[1], check_files="--no-files" not in sys.argv)
    for w in warns:
        print("WARN ", w)
    for e in errs:
        print("ERROR", e)
    print(f"preflight: {len(errs)} lỗi, {len(warns)} cảnh báo")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
