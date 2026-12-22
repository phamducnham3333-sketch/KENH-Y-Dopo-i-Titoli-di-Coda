"""Vacanze di Natale v12, phần 1. Chạy từ thư mục bất kỳ."""

import csv
import json
import re
from pathlib import Path
from openpyxl import load_workbook

base = Path(__file__).parent
book = load_workbook(base / "phan_canh_v12.xlsx", data_only=True)
sheet = iter(book["1. Phân cảnh"].values)
assert next(sheet) == (
    "#",
    "Thời gian",
    "Lời đọc tiếng Ý",
    "Nghĩa tiếng Việt",
    "Ảnh: TÊN THẬT (vai) – mô tả",
    "Cũ / Mới",
    "Trạng thái",
    "Link tìm ảnh",
    "Chữ trên màn hình",
    "Chú thích tiếng Việt",
)
cast = {
    r[0]: dict(name=r[0], role=r[1], alive="còn sống" in r[2], notes=r[6] or "")
    for r in list(book["3. Nhân vật"].values)[1:]
    if r[0]
}
files = {r[0]: r for r in list(csv.reader((base / "images/sources.csv").open()))[1:]}

sizes = {r["anh"]: r for r in csv.DictReader((base / "co_anh.csv").open())}
crops = {
    "1a": (360, 103, 1560, 928),
    "1b": (372, 54, 663, 254),
    "83": (0, 0, 611, 477),
    "1d": (33, 0, 408, 257),
    "1e": (95, 47, 432, 279),
    "1f": (0, 18, 417, 305),
    "2a": (183, 0, 663, 330),
    "2b": (767, 53, 1471, 537),
    "2d": (0, 0, 528, 363),
    "2e": (200, 0, 1000, 550),
    "19": (506, 194, 719, 664),
    "39": (122, 15, 688, 628),
    "41": (618, 84, 1260, 526),
}
layouts = {
    1: "ensemble",
    2: "flip",
    12: "split",
    19: "name_card",
    39: "name_card",
    54: "memoriam",
    44: "map",
    49: "map",
    50: "map",
    46: "bell",
    18: "note",
    47: "note",
    3: "poster",
    29: "poster",
    53: "poster",
}


def seconds(t):
    m, s = t.split(":")
    return int(m) * 60 + float(s)


scenes, rows, credits = [], [], {}
chapter = False
for key, time, it, vi, desc, kind, status, url, label, note in sheet:
    if key is None:
        chapter = True
        continue
    key = str(key)
    n = int(re.match(r"\d+", key)[0])
    if n > 55:
        break
    if time:
        start, stop = map(seconds, time.split(" – "))
        rows.append(dict(row=n, it=it, screen_text=label or "", start=start, end=stop))
        sc = dict(
            row=n,
            start=start if scenes else 0,
            layout=layouts.get(n, "shots"),
            text=label or "",
            flash=chapter and n > 1,
            shots=[],
            note=note or "",
        )
        scenes.append(sc)
        chapter = False
    assert n == sc["row"]
    if kind == "ĐỒ HOẠ":
        sc["graphic"] = desc
        continue
    _, caption, path, page, link = files[{"31": "55", "1c": "83"}.get(key, key)]
    credits[key] = dict(caption=caption, page=page, url=link)
    people = [p for p in cast if p in desc]
    ref = dict(
        image=Path(path).name,
        row=key,
        people=people,
        others=[] if people else [desc],
        note=note or "",
    )
    if key == "2c":
        continue
    if key == "1c":
        key = "83"
        ref.update(
            image="83.jpg", contain=True, note="Ảnh Brega trẻ giữ nguyên qua cảnh 2"
        )
    spec = sizes[ref["image"]]
    ref["mode"] = spec["kieu"]
    ref["bounds"] = [
        int(spec[k]) for k in ("rong_hien_thi_toi_da", "cao_hien_thi_toi_da")
    ]
    if key in crops:
        ref["crop"] = [
            v / int(spec[k]) for v, k in zip(crops[key], ["rong_goc", "cao_goc"] * 2)
        ]
    if key == "19":
        ref.update(contain=True, portrait_dx=-54)
    if key == "31":
        ref.update(
            mode="KHUNG",
            bounds=[1522, 970],
            crop=[0.307, 0, 0.96, 1],
            note="Ảnh màu 55 thay 31 đơn sắc.",
        )
    if key == "41":
        ref.update(mode="KHUNG", bounds=[1284, 884])
    if n == 1:
        ref["role"] = cast[people[0]]["role"]
    if n in (19, 39, 54):
        sc.update({k: v for k, v in ref.items() if k not in ("row", "note")})
        sc.update(name=people[0], solo=True, role=cast[people[0]]["role"])
    else:
        sc["shots"].append(ref)
assert len(scenes) == 55 and len(credits) == 59
for sc, nxt in zip(scenes, scenes[1:] + [dict(start=308.6)]):
    sc["end"] = nxt["start"]
    n = sc["row"]
    sc["push"] = n in (5, 8, 10, 14, 15, 17, 21, 22, 26, 31, 34, 35, 36, 38, 45, 52, 55)
    sc["revision"] = 2
    if n in (12, 42):
        sc.update(push=True, whole_push=True)
    if n in (44, 49, 50):
        sc["map"] = {44: "bergamo", 49: "rio", 50: "route"}[n]
    sc["location"] = n in (7, 10, 23, 30, 34)
    sc["title"] = n in (4, 9, 22, 23, 27, 32, 48, 51)
    sc["highlight"] = n == 7
    sc["caption_at"] = {
        12: 3.4,
        14: 2.0,
        15: 3.566,
        22: 1,
        26: 4.1,
        28: 3.866,
        40: 2.966,
        42: 4.633,
        52: 2.2,
    }.get(n, 0)
    if n == 22:
        sc["end"] = 121.6
    if n == 23:
        sc["start"] = 121.6
    if n == 4:
        sc["end"] = 21.0
    if n == 5:
        sc["start"] = 21.0
    if n == 55:
        sc["caption_at"] = 5.766
    if n in (2, 7, 10, 14, 17, 24, 30, 33, 34, 35, 54):
        sc["note"] += (
            " · Số liệu/năm giữ đúng cột chữ v12, có thể không đọc thành tiếng."
        )
for filename, data in {
    "source": dict(rows=rows, cast=list(cast.values())),
    "credits": credits,
    "storyboard": dict(
        episode=base.name,
        audio="audio_local/voice.mp3",
        assets_dir="images",
        design="design.json",
        source="source.json",
        end=308.6,
        scenes=scenes,
        note="Chủ kênh yêu cầu nháp chỉ giọng và hiệu ứng, chưa chọn nhạc.",
    ),
}.items():
    (base / (filename + ".json")).write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    )
