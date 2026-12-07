"""Nhập bảng phân cảnh .xlsx (3 tab: Nhân vật, Cảnh dựng, Hướng dẫn) thành source.json.

    python scripts/import_xlsx.py <bang_phan_canh.xlsx> episodes/<tập>/source.json

source.json giữ nguyên lời đọc tiếng Ý, chữ trên màn hình (chép y nguyên), loại ảnh, ghi chú dựng và danh sách diễn viên
(còn sống / đã mất, lưu ý nhạy cảm). storyboard.json tham chiếu dòng bằng "row" để preflight so chữ trên màn hình.
"""
import json
import re
import sys

import openpyxl


def _s(v):
    return "" if v is None else str(v).strip()


def parse_cast(ws):
    rows = list(ws.iter_rows(values_only=True))
    head = [_s(h) for h in rows[0]]
    out = []
    for r in rows[1:]:
        if not r or not r[1]:
            continue
        d = dict(zip(head, r))
        status = _s(d.get("Tình trạng"))
        out.append({
            "name": _s(d.get("Tên diễn viên")),
            "role": _s(d.get("Vai trong phim")),
            "life": _s(d.get("Sinh – mất")),
            "alive": "✝" not in status and "mất" not in status.lower(),
            "status": status,
            "notes": _s(d.get("Lưu ý dễ nhầm / nhạy cảm")),
        })
    return out


def parse_rows(ws):
    rows = list(ws.iter_rows(values_only=True))
    out = []
    for i, r in enumerate(rows[1:], 1):
        if not r or not r[0]:
            continue
        text = _s(r[3])
        out.append({
            "row": i,
            "it": _s(r[0]),
            "vi": _s(r[1]),
            "need": _s(r[2]),
            "screen_text": "" if text in ("", "—", "-") else text,
            "kind": _s(r[4]),
            "count": r[5] if isinstance(r[5], (int, float)) else 0,
            "links": [l.strip() for l in re.split(r"\n", _s(r[6])) if l.strip() and l.strip() != "—"],
            "notes": _s(r[7]),
        })
    return out


COLS = {  # định dạng mới (từ tập 3): mỗi dòng = 1 ảnh, ô gộp = 1 cảnh
    "Ảnh số": "img", "Lời đọc": "it", "Nghĩa tiếng Việt": "vi", "Hình cần": "need", "Chữ hiện": "screen_text",
    "Loại ảnh": "kind", "Giữ ảnh": "hold", "Link": "links", "Cách dựng": "notes", "Đã tải": "downloaded",
}


def parse_rows_per_image(ws):
    """Bảng 'mỗi dòng 1 ảnh'. Ô gộp (tiếng Việt, chữ màn hình, ghi chú) được chép xuống mọi dòng của cảnh;
    "scene" = số ảnh đầu tiên của cảnh, "scene_first" = dòng mang chữ màn hình của cảnh."""
    head = [_s(c.value) for c in ws[1]]
    key = {}
    for j, h in enumerate(head):
        for k, v in COLS.items():
            if h.startswith(k):
                key[v] = j
    grid = [[c.value for c in r] for r in ws.iter_rows(min_row=1)]
    scene_of = {}
    for rng in ws.merged_cells.ranges:
        for r in range(rng.min_row, rng.max_row + 1):
            for c in range(rng.min_col, rng.max_col + 1):
                grid[r - 1][c - 1] = grid[rng.min_row - 1][rng.min_col - 1]
                if c - 1 == key.get("vi"):
                    scene_of[r] = rng.min_row
    out, scene = [], None
    for r in range(2, len(grid) + 1):
        row = grid[r - 1]
        if row[key["img"]] in (None, ""):
            continue
        g = lambda k: _s(row[key[k]]) if k in key else ""  # noqa: E731
        sc = scene_of.get(r, r if g("vi") else scene)
        scene = sc
        text = g("screen_text")
        hold = row[key["hold"]] if "hold" in key else None
        out.append({
            "row": int(float(g("img"))),
            "scene": int(float(_s(grid[sc - 1][key["img"]]))) if sc else None,
            "scene_first": r == sc,
            "it": g("it"), "vi": g("vi"), "need": g("need"),
            "screen_text": "" if text in ("", "—", "-") or r != sc else text,
            "kind": g("kind"),
            "hold": float(hold) if isinstance(hold, (int, float)) or _s(hold).replace(".", "", 1).isdigit() else None,
            "count": 1,
            "links": [l.strip() for l in g("links").split("\n") if l.strip() and l.strip() != "—"],
            "notes": g("notes"),
            "downloaded": g("downloaded"),
        })
    return out


def main(src, dst):
    wb = openpyxl.load_workbook(src, data_only=True)
    sheets = wb.worksheets
    data = {
        "source_file": src.split("/")[-1],
        "cast": parse_cast(sheets[0]),
        "rows": (parse_rows_per_image(sheets[1]) if _s(sheets[1]["A1"].value).startswith("Ảnh số")
                 else parse_rows(sheets[1])),
        "guide": [_s(r[0]) for r in sheets[2].iter_rows(values_only=True) if r and r[0]] if len(sheets) > 2 else [],
    }
    json.dump(data, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(data['rows'])} dòng, {len(data['cast'])} diễn viên → {dst}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
