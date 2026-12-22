"""Vacanze di Natale v12, toàn tập. Chạy từ thư mục bất kỳ."""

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
crops.update(
    {
        "107": (0, 52, 800, 537),
        "57": (705, 23, 1740, 1056),
        "99": (175, 10, 559, 406),
        "101": (115, 0, 615, 325),
        "112": (0, 38, 800, 493),
        "118": (504, 5, 883, 454),
        "140": (745, 76, 1237, 609),
        "155": (328, 0, 904, 735),
        "158": (136, 0, 471, 427),
        "169": (0, 0, 615, 600),
        "170": (239, 0, 1070, 595),
        "71": (611, 0, 1278, 720),
        "24": (0, 158, 510, 502),
    }
)
layouts = {
    **dict.fromkeys([57, 79, 99, 118, 140, 155, 169], "name_card"),
    **dict.fromkeys([94, 132, 164], "memoriam"),
    **dict.fromkeys([82, 109, 150, 163, 167, 178, 187], "note"),
    110: "timeline",
    113: "split",
    129: "study",
    151: "subscribe",
    177: "counter",
    188: "question",
    189: "end_screen",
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
    if n > 189:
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
    if n == 177:
        sc.update(target=150, label="iscritti")
    if kind == "ĐỒ HOẠ":
        sc["graphic"] = desc
        continue
    _, caption, path, page, link = files[
        {"31": "55", "1c": "83", "161": "152", "118": "130"}.get(key, key)
    ]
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
    if key == "106":
        ref.update(cover_limit=2.08, cover_y=0.18)
    if key == "31":
        ref.update(
            mode="KHUNG",
            bounds=[1522, 970],
            crop=[0.307, 0, 0.96, 1],
            note="Ảnh màu 55 thay 31 đơn sắc.",
        )
    if key == "41":
        ref.update(mode="KHUNG", bounds=[1284, 884])
    if n in (71, 112, 161, 168, 56, 127, 102, 128):
        ref.update(mode="KHUNG", bounds=[1700, 970])
    if n == 1:
        ref["role"] = cast[people[0]]["role"]
    if sc["layout"] in ("name_card", "memoriam"):
        if n > 55:
            ref["contain"] = True
        if n == 140:
            ref["note"] = "Người đeo kính bên phải theo xác nhận của chủ kênh."
        sc.update({k: v for k, v in ref.items() if k not in ("row", "note")})
        sc.update(name=people[0], solo=True, role=cast[people[0]]["role"])
    else:
        sc["shots"].append(ref)
assert len(scenes) == 189 and len(credits) == 181
for sc, nxt in zip(scenes, scenes[1:] + [dict(start=1098.475)]):
    sc["end"] = nxt["start"]
    n = sc["row"]
    sc["push"] = n in (5, 8, 10, 14, 15, 17, 21, 22, 26, 31, 34, 35, 36, 38, 45, 52, 55)
    if n > 55:
        dur = sc["end"] - sc["start"]
        sc["push"] = sc["layout"] == "shots" and (
            dur > 7
            or n
            in (
                58,
                62,
                64,
                68,
                70,
                74,
                81,
                88,
                92,
                98,
                106,
                111,
                114,
                119,
                123,
                128,
                134,
                137,
                144,
                152,
                156,
                159,
                165,
                171,
                176,
                179,
                182,
            )
        )
        if (
            sc["push"]
            and sc["shots"][0]["mode"] == "TRAN"
            and int(sizes[sc["shots"][0]["image"]]["rong_goc"]) < 1332
        ):
            sc["shots"][0].update(mode="KHUNG", bounds=[1700, 970])
        if n in (85,):
            sc["whole_push"] = True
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
    if n in (187, 188, 189):
        sc["closing"] = 1098.475 - 20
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
        end=1098.475,
        full_episode=True,
        scenes=scenes,
        note="Chủ kênh tự thêm nhạc sau, chỉ dùng voice và hiệu ứng.",
    ),
}.items():
    (base / (filename + ".json")).write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    )
