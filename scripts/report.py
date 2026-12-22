"""Báo cáo một tập: thống kê storyboard + cảnh báo preflight + kết quả QA (nếu đã dựng).

    python scripts/report.py episodes/<tập>/storyboard.json [out/<video>.mp4] > episodes/<tập>/report.md
"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import preflight  # noqa: E402
from engine import storyboard  # noqa: E402


def main(sb_path, video=None):
    sb = storyboard.load(sb_path)
    sc = sb["scenes"]
    lay = collections.Counter(s["layout"] for s in sc)
    with_text = sum(1 for s in sc if s.get("text"))
    imgs = [r["image"] for s in sc for r in storyboard.image_refs(s)]
    reuse = {k: v for k, v in collections.Counter(imgs).items() if v > 1}
    longest = max(sc, key=lambda s: s["end"] - s["start"])
    errs, warns = preflight.check(sb_path, check_files=True)
    print(f"# Báo cáo tập {sb['episode']}\n")
    print(f"- Thời lượng: {sb['end']:.1f} s ({int(sb['end'] // 60)}:{sb['end'] % 60:04.1f}), {len(sc)} cảnh, "
          f"{sum(1 for _ in imgs)} lượt ảnh, {len(set(imgs))} ảnh khác nhau")
    print(f"- Bố cục: " + ", ".join(f"{k} {v}" for k, v in lay.most_common()))
    print(f"- Cảnh có chữ: {with_text}/{len(sc)} ({100 * with_text / len(sc):.0f}%)")
    print(f"- Cảnh dài nhất: dòng {longest.get('rows', longest.get('row'))} ({longest['end'] - longest['start']:.1f} s, {longest['layout']})")
    print(f"- Ảnh dùng lại: " + (", ".join(f"{k} ×{v}" for k, v in sorted(reuse.items())) or "không"))
    print(f"\n## Preflight: {len(errs)} lỗi, {len(warns)} cảnh báo\n")
    for e in errs:
        print(f"- LỖI: {e}")
    for w in warns:
        print(f"- {w}")
    if video and os.path.exists(video):
        import qa_check
        q = qa_check.check(video, sb_path, "--draft" in sys.argv)
        print(f"\n## QA video `{os.path.basename(video)}`: {len(q)} lỗi\n")
        for e in q:
            print(f"- {e}")


if __name__ == "__main__":
    main(*[x for x in sys.argv[1:] if x != "--draft"][:2])
