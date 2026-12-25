"""Kiểm tra file video SAU khi dựng.

    python scripts/qa_check.py out/<tập>.mp4 [--storyboard episodes/<tập>/storyboard.json] [--draft]

Kiểm: 1920×1080 (nháp 1280×720), 30 fps, h264 + aac, thời lượng khớp storyboard, đỉnh âm ≤ -1 dBFS, không có đoạn đen > 0.5s,
hiệu ứng âm thanh không đè nhau (đọc file <video>.sfx.json do engine ghi), tên file đúng quy tắc kênh.
"""
import json
import os
import re
import subprocess
import sys

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*(?:-[AB])?(\.[a-z0-9-]+)?\.mp4$")


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path],
                         capture_output=True, text=True).stdout
    return json.loads(out)


def peak_db(path):
    err = subprocess.run(["ffmpeg", "-i", path, "-af", "volumedetect", "-vn", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = re.search(r"max_volume: (-?[\d.]+) dB", err)
    return float(m.group(1)) if m else None


def black_spans(path):
    err = subprocess.run(["ffmpeg", "-i", path, "-vf", "blackdetect=d=0.5:pix_th=0.08", "-an", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", err)


def check(path, sb_path=None, draft=False):
    errs = []
    info = probe(path)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    if not v:
        return ["không có hình"]
    expected = (1280, 720) if draft else (1920, 1080)
    if (v["width"], v["height"]) != expected:
        errs.append(f"độ phân giải {v['width']}×{v['height']} (cần {expected[0]}×{expected[1]})")
    num, den = map(int, v["r_frame_rate"].split("/"))
    if abs(num / den - 30) > 0.01:
        errs.append(f"fps {num / den:.2f} (cần 30)")
    if v["codec_name"] != "h264":
        errs.append(f"codec hình {v['codec_name']} (cần h264)")
    if sum(s["codec_type"] == "audio" for s in info["streams"]) > 1:
        errs.append("video có nhiều hơn một luồng âm thanh")
    if not a:
        errs.append("không có tiếng")
    elif a["codec_name"] != "aac":
        errs.append(f"codec tiếng {a['codec_name']} (cần aac)")
    dur = float(info["format"]["duration"])
    if sb_path:
        sb = json.load(open(sb_path, encoding="utf-8"))
        if abs(dur - sb["end"]) > 0.2:
            errs.append(f"thời lượng {dur:.2f}s khác storyboard {sb['end']}s")
    pk = peak_db(path)
    if pk is not None and pk > -1.0:
        errs.append(f"đỉnh âm {pk} dB (tối đa -1 dB)")
    for s, e in black_spans(path):
        errs.append(f"màn hình đen {s}–{e}s")
    sj = path + ".sfx.json"
    if os.path.exists(sj):
        spans = sorted(json.load(open(sj, encoding="utf-8"))["audible"])
        for (s1, e1, k1), (s2, e2, k2) in zip(spans, spans[1:]):
            if s2 < e1:
                errs.append(f"hiệu ứng âm thanh đè nhau: {k1} {s1}–{e1}s và {k2} {s2}–{e2}s")
    else:
        errs.append("thiếu file .sfx.json (video không dựng bằng engine?)")
    base = os.path.basename(path)
    if not NAME_RE.match(base):
        errs.append(f"tên file «{base}»: chữ thường, không dấu, nối bằng gạch ngang")
    return errs


def main():
    path = sys.argv[1]
    sb = sys.argv[sys.argv.index("--storyboard") + 1] if "--storyboard" in sys.argv else None
    errs = check(path, sb, "--draft" in sys.argv)
    for e in errs:
        print("ERROR", e)
    print(f"QA: {len(errs)} lỗi")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
