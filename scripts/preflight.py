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
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import storyboard  # noqa: E402
from it_numbers import words as it_words  # noqa: E402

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
            tail = sb["scenes"][-1]["layout"] == "end_screen"  # end screen được kéo dài quá câu cuối
            if d and end > d + 0.05 and not (tail and end - d <= 20):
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
        row = rows.get(sc.get("text_row", sc.get("row")))
        st = (row or {}).get("screen_text", "").strip()
        shown = sc.get("text", "")
        if row is not None:
            if st and norm_text(shown) != norm_text(st) and not sc.get("owner_text"):
                E(f"{tag}: chữ trên màn hình «{shown}» khác bảng phân cảnh «{st}»")
            if not st and shown:
                Wn(f"{tag}: có chữ «{shown}» nhưng bảng phân cảnh để trống")
            if lay in ("portrait_text", "counter", "quote", "versus", "name_card") and not st:
                Wn(f"{tag}: bố cục có chữ nhưng bảng phân cảnh không ghi chữ")
        if any(w in fold(shown) for w in BW_LAYOUT_WORDS):
            sc_ppl = ({p for r in storyboard.image_refs(sc) for p in r.get("people", [])} | set(sc.get("people", []))
                      | set(sc.get("for", [])))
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
            if c and not sc.get("role", "").startswith("OGGI") and fold(sc.get("role", "")) not in fold(c.get("role", "")) and fold(c.get("role", "")) not in fold(sc.get("role", "")):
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
                # ảnh không có người (nến, lớp trống) thì "for" ghi cảnh tưởng niệm ai
                ppl_m = ppl or sc.get("for", [])
                living = [p for p in ppl_m if cast.get(p, {}).get("alive", True)]
                if not ppl_m or living:
                    E(f"{tag}: đen trắng/tưởng niệm cho người còn sống {living or '(không ghi người)'}: cấm")
            if check_files:
                fp = os.path.join(assets, img)
                if not os.path.exists(fp):
                    E(f"{tag}: thiếu ảnh {img}")
                else:
                    try:
                        if img.lower().endswith((".mp4", ".mov", ".webm")):
                            subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", fp,
                                            "-map", "0:v:0", "-f", "null", "-"], check=True)
                            continue
                        from PIL import Image
                        with Image.open(fp) as im:
                            im.size
                    except Exception as e:  # noqa: BLE001
                        E(f"{tag}: không mở được ảnh {img}: {e}")

    # --- bài học chung (rút từ kinh nghiệm kênh khác, áp theo cách của kênh Ý)
    def narration(r0, r1):
        return fold(" ".join(rows[r].get("it", "") for r in range(r0, r1 + 1) if r in rows))
    for i, sc in enumerate(sb["scenes"], 1):
        tag = f"cảnh {i} (dòng {sc.get('row', '?')}, {sc['layout']})"
        shown = sc.get("text", "") or ""
        if re.search(r"[\[\]]|TODO|XXX|\.\.\.$", shown + sc.get("name", "")):
            E(f"{tag}: chữ còn chỗ giữ chỗ/ngoặc vuông «{shown}»")
        r0, r1 = sc.get("rows", [sc.get("row"), sc.get("row")])
        if r0 is None or not rows:
            continue
        # tên người chỉ hiện khi lời đọc đã nhắc (dòng này hoặc dòng trước)
        if sc["layout"] in ("name_card", "memoriam") and sc.get("name") and not sc.get("role", "").startswith("OGGI"):
            surname = fold(sc["name"].split()[-1])
            role = fold((sc.get("role") or "").split(" ")[-1]) if sc["layout"] == "name_card" else ""
            nar = narration(r0 - 1, r1)
            if surname not in nar and not (role and role in nar) and i > 1:
                Wn(f"{tag}: tên «{sc['name']}» hiện nhưng lời đọc dòng {r0 - 1}–{r1} chưa nhắc «{surname}» hay vai «{role}»")
        # số trên màn hình phải có trong lời đọc (±2 dòng)
        tr = sc.get("text_row", r0)
        for num in re.findall(r"\d+", shown):
            nar = narration(tr - 2, r1 + 2)
            w = fold(it_words(int(num))) if int(num) < 10000 else num
            said = num in nar.replace(".", "") or w in nar.replace(" ", "") or w.replace("oo", "o") in nar.replace(" ", "")
            if len(num) >= 2 and not said:
                Wn(f"{tag}: số «{num}» trên màn hình không thấy trong lời đọc dòng {r0 - 2}–{r1 + 2} (lời đọc có thể viết bằng chữ: kiểm tra tay)")
        # một ảnh giữ quá lâu
        imgs = storyboard.image_refs(sc)
        if sc["layout"] in ("shots", "caption") and imgs:
            tot = sum(r.get("share", 1) for r in imgs)
            for r in imgs:
                d = (sc["end"] - sc["start"]) * r.get("share", 1) / tot
                if d > 10:
                    Wn(f"{tag}: ảnh {r.get('image')} giữ {d:.1f}s (> 10 s): nên tách thêm ảnh")
        if "CHƯA" in sc.get("note", "") or "Thiếu" in sc.get("note", ""):
            Wn(f"{tag}: {sc['note']}")
    if sb.get("design"):
        dp = os.path.join(base, sb["design"])
        if not os.path.exists(dp):
            E("thiếu design.json của tập (thiết kế riêng từng tập)")
        else:
            import check_design
            for e in check_design.check(dp):
                E("design.json: " + e)
    elif sb.get("full_episode"):
        E("tập đầy đủ phải có design.json riêng (chống nội dung lặp lại)")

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
