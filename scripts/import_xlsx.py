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


def main(src, dst):
    wb = openpyxl.load_workbook(src, data_only=True)
    sheets = wb.worksheets
    data = {
        "source_file": src.split("/")[-1],
        "cast": parse_cast(sheets[0]),
        "rows": parse_rows(sheets[1]),
        "guide": [_s(r[0]) for r in sheets[2].iter_rows(values_only=True) if r and r[0]] if len(sheets) > 2 else [],
    }
    json.dump(data, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(data['rows'])} cảnh, {len(data['cast'])} diễn viên → {dst}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
