"""Sinh storyboard.json cho tập I Ragazzi della 3ª C từ source.json + lựa chọn ảnh bên dưới.

    python episodes/i-ragazzi-della-3c/build_storyboard.py

Thời gian lấy theo cột «Giữ ảnh» của bảng (tổng = độ dài audio); ranh giới cảnh được dời tới khoảng lặng gần nhất
(≤ 0,8 s) để không cắt giữa câu. Ảnh: xem credits.json (nguồn, giấy phép). Người trong ảnh chỉ ghi khi chú thích
của nguồn nêu tên; ảnh cảnh phim không rõ ai thì để people rỗng.
"""
import json
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
src = json.load(open(os.path.join(HERE, "source.json"), encoding="utf-8"))
rows = {r["row"]: r for r in src["rows"]}

FF, BR, NE, SG = "Fabio Ferrari", "Fabrizio Bracconeri", "Nicoletta Elmi", "Sharon Gusberti"
RC, AA, GN, FM = "Renato Cestiè", "Antonio Allocca", "Guido Nicheli", "Federico Moccia"


def I(image, *people, **kw):
    return dict(image=image, people=list(people), **kw)


S = lambda name: I(name)  # noqa: E731  ảnh stock, không người

# (dòng đầu, dòng cuối, bố cục, tham số). Với "shots": danh sách ảnh theo từng dòng.
PLAN = [
    (1, 3, "caption", dict(style="tag", shots=[I("tg24_lead.jpg", FF, BR, NE, SG), S("stock_classroom_desks_2.jpg"),
                                                 S("stock_school_bell_2.jpg")])),
    # chủ kênh 07/12: thẻ tên Ferrari ngay khi lời đọc nhắc tên (dòng 4), chữ lấy từ thẻ của bảng ở dòng 122
    (4, 4, "name_card", dict(image="tg24_01.jpg", people=[FF], solo=True, text_row=122)),
    (5, 5, "shots", [I("ilgiornale_10.png", FF, note="Chicco trong phim")]),
    (6, 7, "shots", [S("stock_bar_counter_3.jpg"), I("sussidiario_ferrari_2026.jpg", FF)]),
    (8, 9, "caption", dict(style="question", shots=[I("ilgiornale_07.png"), I("ilgiornale_11.png", fill=True, focus=0.45, note="cảnh phim thay stock hành lang")])),
    (10, 13, "grid", dict(title="A CHI ASSOMIGLIAVATE?", tiles=[
        I("tg24_01.jpg", FF, label="Chicco"), I("tg24_08.jpg", BR, label="Bruno Sacchi"),
        I("tg24_20.jpg", NE, label="Benedetta"), I("tg24_12.jpg", SG, label="Sharon")])),
    (14, 16, "caption", dict(style="tag", shots=[I("risi_rollingstone.jpg", others=["Claudio Risi"]),
                                                  I("ilgiornale_02.png"), I("blitz_terzac_ansa.jpg")])),
    (17, 20, "shots", [I("ilgiornale_03.png"), S("stock_exam_paper_1.jpg"), I("ilgiornale_09.png"), I("ilgiornale_08.png")]),
    # chủ kênh 07/12: thẻ tên Sharon đúng dòng 21 như bảng
    (21, 21, "name_card", dict(image="tg24_12.jpg", people=[SG], solo=True, crop=[0.05, 0, 0.95, 1])),
    (22, 22, "shots", [I("ilgiornale_06.png", SG, note="Sharon trong phim")]),
    (23, 23, "shots", [I("tg24_12.jpg", SG, fill=True, focus=0.33)]),
    (24, 27, "shots", [I("dilei_cast.jpg", SG, FF, BR, NE), S("stock_cinema_audience_2.jpg"), I("tg24_13.jpg", SG, note="Sharon trong Via Montenapoleone"),
                       S("stock_milan_galleria_0.jpg")]),
    (28, 32, "shots", [I("ilgiornale_05.png", SG, FF, note="Sharon và Chicco trong phim"), S("stock_theatre_closed_2.jpg"),
                       S("stock_curtain_0.jpg"), I("blitz_terzac_ansa.jpg", crop=[0.2, 0.1, 1, 0.9]), S("stock_wooden_door_1.jpg")]),
    (33, 34, "shots", [I("dilei_cast.jpg", SG, FF, BR, NE, crop=[0.35, 0, 1, 1]), S("stock_desks_back_2.jpg")]),
    (35, 35, "name_card", dict(image="tg24_17.jpg", people=["Giacomo Rosselli"], solo=True)),
    (36, 37, "shots", [I("tg24_18.jpg", "Giacomo Rosselli"), S("stock_stage_lights_3.jpg")]),
    (38, 38, "name_card", dict(image="tg24_15.jpg", people=["Francesca Ventura"], solo=True)),
    (39, 39, "shots", [S("stock_giallo_book_2.jpg")]),
    (40, 40, "name_card", dict(image="tg24_14.jpg", people=["Stefania Dadda"], solo=True)),
    (41, 41, "shots", [S("stock_film_camera_1.jpg")]),
    (42, 42, "name_card", dict(image="tg24_19.jpg", people=["Claudia Vegliante"], solo=True)),
    (43, 43, "shots", [S("stock_stage_lights_0.jpg")]),
    (44, 46, "shots", [S("stock_newspapers_1.jpg"), S("stock_magnifier_0.jpg"), S("stock_keyboard_0.jpg")]),
    (47, 47, "shots", [I("dilei_cast.jpg", SG, FF, BR, NE, focus=0.4)]),
    (48, 48, "name_card", dict(image="tg24_20.jpg", people=[NE], solo=True)),
    (49, 50, "shots", [I("tg24_20.jpg", NE, crop=[0.1, 0.1, 0.9, 0.8]), S("stock_worried_girl_0.jpg")]),
    (51, 53, "shots", [I("mubi_elmi.jpg", NE), I("libero_elmi.jpg", NE, crop=[0, 0, 0.5, 1], logo=True,
                                                          note="ảnh ghép xưa/nay của libero: chỉ lấy nửa trái"),
                       S("stock_posters_wall_0.jpg")]),
    (54, 56, "caption", dict(style="tag", shots=[I("pc_morte-a-venezia_sac.jpg"), I("mubi_elmi.jpg", NE, crop=[0, 0, 1, 0.8]),
                                                  I("pc_profondo-rosso_locandina.jpg")],
                             note="Poster Reazione a catena có dao: bỏ, thay ảnh Elmi bé (luật không bạo lực).")),
    (57, 58, "shots", [I("poster_amarsi-un-po.jpg"), I("ilgiornale_16.jpg", NE, crop=[0.06, 0.12, 0.76, 0.92], logo=True, note="Elmi trưởng thành, cắt bỏ logo")]),
    (59, 60, "shots", [I("libero_3c.jpg", SG, FF, BR, NE), S("stock_contract_1.jpg")]),
    (61, 62, "shots", [S("stock_university_0.jpg"), S("stock_alphabet_wood_0.jpg")]),
    (63, 63, "name_card", dict(image="libero_elmi.jpg", people=[NE], solo=True, crop=[0.5, 0, 1, 1], logo=True,
                               note="ảnh ghép của libero: chỉ lấy nửa phải (Elmi hôm nay)")),
    (64, 64, "shots", [S("stock_alphabet_wood_3.jpg")]),
    (65, 66, "memoriam", dict(image="stock_candle_0.jpg", people=[], **{"for": [AA, GN]}, label="IN MEMORIA")),
    (67, 67, "name_card", dict(image="filmtv_allocca_p1.jpg", people=[AA], solo=True)),
    (68, 70, "shots", [I("filmtv_allocca_p2.jpg", AA), I("filmtv_allocca_p3.jpg", AA), I("pc_cosi-parlo-bellavista_sac.jpg")]),
    (71, 72, "memoriam", dict(image="filmtv_allocca_p2.jpg", people=[AA], crop=[0.3, 0.15, 1, 1], name="ANTONIO ALLOCCA",
                              sub="1937 – 2013 • 76 ANNI", label="")),
    (73, 73, "name_card", dict(image="filmtv_nicheli.jpg", people=[GN], solo=True)),
    (74, 75, "shots", [S("stock_milan_galleria_0.jpg"), S("stock_theatre_empty_2.jpg")]),
    (76, 77, "memoriam", dict(image="filmtv_nicheli.jpg", people=[GN], name="GUIDO NICHELI", sub="1934 – 2007 • 73 ANNI",
                              label="")),
    (78, 78, "shots", [I("ilgiornale_08.png")]),
    (79, 79, "name_card", dict(image="tg24_08.jpg", people=[BR], solo=True, text_row=78)),  # dòng 79 nhắc «Bruno Sacchi»
    (80, 80, "shots", [I("ilgiornale_01.png", crop=[0, 0, 1, 0.72], note="cắt bỏ chữ credit phía dưới")]),
    (81, 82, "shots", [I("tg24_09.jpg", BR), I("blitz_terzac_ansa.jpg")]),
    (83, 85, "shots", [S("stock_garage_0.jpg"), S("stock_vintage_car_1.jpg"), I("ilpost_verdone.jpg", others=["Carlo Verdone"])]),
    (86, 88, "caption", dict(style="tag", shots=[I("pc_acqua-e-sapone_sac.jpg"), I("poster_acqua-e-sapone.jpg", others=["Carlo Verdone"]),
                                                  S("stock_cinema_audience_3.jpg")])),
    (89, 91, "caption", dict(style="tag", shots=[I("tg24_10.jpg", BR, others=["Rita Dalla Chiesa"]),
                                                  I("sussidiario_bracconeri_2019.jpg", BR), I("tg24_09.jpg", BR)],
                             text="FORUM • 2004–2013",
                             owner_text="chủ kênh 07/12: bỏ 1992–1995 vì lời đọc chỉ nói «inizio degli anni Novanta»")),
    (92, 94, "shots", [S("stock_trapani_0.jpg"), S("stock_sicily_country_2.jpg"), S("stock_trapani_1.jpg")]),
    (95, 97, "caption", dict(style="tag", shots=[I("lespresso_bracconeri_spazio.webp", BR), I("libero_bracconeri_2026b.jpg", BR),
                                                  S("stock_italy_map_1.jpg")])),
    (98, 98, "name_card", dict(image="libero_bracconeri_2026a.jpg", people=[BR], solo=True, crop=[0.2, 0, 0.8, 1])),
    (99, 99, "shots", [I("sussidiario_bracconeri_2023.jpg", BR)]),
    # nửa sau làm lại 07/12: bớt lặp ảnh, ảnh người lớn/hiện nay cho đoạn OGGI, ưu tiên ảnh phim thay stock
    (100, 101, "shots", [I("tg24_05.jpg", RC), S("stock_handkerchief_1.jpg")]),
    (102, 102, "name_card", dict(image="tg24_04.jpg", people=[RC], solo=True)),
    (103, 104, "shots", [I("tg24_06.jpg", RC), I("tg24_07.jpg", RC, note="Cestiè ngôi sao nhí")]),
    (105, 108, "caption", dict(style="tag", shots=[I("tg24_05.jpg", RC, crop=[0.3, 0, 1, 1]), S("stock_posters_wall_0.jpg"),
                                                    I("tg24_07.jpg", RC, crop=[0, 0.1, 1, 0.75]), S("stock_cinema_audience_2.jpg")],
                               note="Thiếu poster L'ultima neve di primavera: dùng ảnh Cestiè hồi nhỏ + tường poster.")),
    (109, 109, "shots", [S("stock_handkerchief_2.jpg")]),
    (110, 113, "shots", [I("tg24_04.jpg", RC, crop=[0, 0, 1, 0.7]), I("cestie_fp2.jpg", RC, note="Cestiè thập niên 90 (fanpage)"),
                         S("stock_gym_weights_0.jpg"), S("stock_gym_weights_1.jpg")]),
    (114, 116, "shots", [S("stock_stage_lights_1.jpg"), S("stock_theatre_empty_2.jpg"), S("stock_man_window_0.jpg")]),
    (117, 117, "name_card", dict(image="cestie_fp1.jpg", people=[RC], solo=True,
                                 note="ảnh Cestiè người lớn mới nhất tìm được (fanpage 2012); chưa có ảnh 2020+")),
    (118, 119, "shots", [S("stock_gym_weights_2.jpg"), S("stock_gym_weights_3.jpg")]),
    (120, 121, "shots", [I("ilgiornale_10.png", FF, crop=[0.1, 0, 0.9, 1], note="Chicco trong phim"),
                         I("ilgiornale_09.png", note="cả lớp trong phim")]),
    (122, 122, "name_card", dict(image="tg24_01.jpg", people=[FF], solo=True)),
    (123, 124, "shots", [I("pferrari_agi.jpg", others=["Paolo Ferrari"]), I("pferrari_sorrisi.jpg", others=["Paolo Ferrari"])]),
    (125, 126, "shots", [I("pferrari_velvet2.jpg", others=["Paolo Ferrari"]), S("stock_theatre_empty_3.jpg")]),
    (127, 127, "counter", dict(target=8000000, label="7–8 MILIONI DI SPETTATORI")),
    (128, 128, "shots", [S("stock_family_tv_0.jpg")]),
    (129, 130, "shots", [I("tg24_03.jpg", FF, fill=True, focus=0.3), I("tg24_09.jpg", BR, FF,
                                                                          note="Ferrari trong College (1990)")]),
    (131, 133, "shots", [S("stock_theatre_closed_1.jpg"), S("stock_bar_counter_1.jpg"), S("stock_bar_night_0.jpg")]),
    (134, 136, "shots", [S("stock_tropical_1.jpg"), I("sussidiario_ferrari_2025.jpg", FF), S("stock_train_ticket_1.jpg")]),
    (137, 137, "name_card", dict(image="tg24_02.jpg", people=[FF], solo=True, crop=[0.2, 0, 0.8, 1])),
    (138, 141, "shots", [I("sussidiario_ferrari_2025.jpg", FF, crop=[0.15, 0, 0.85, 1]), S("stock_stage_lights_0.jpg"),
                         S("stock_assisi_3.jpg"), I("tg24_03.jpg", FF, crop=[0, 0.05, 1, 0.7])]),
    (142, 144, "caption", dict(style="question", shots=[I("sussidiario_ferrari_2026.jpg", FF, crop=[0.2, 0, 1, 1]),
                                                        S("stock_bar_counter_3.jpg"), I("tg24_lead.jpg", FF, BR, NE, SG)])),
    (145, 149, "shots", [I("tg24_13.jpg", SG), I("libero_elmi.jpg", NE, crop=[0.5, 0, 1, 1], logo=True), I("cestie_fp1.jpg", RC),
                         I("libero_bracconeri_2026a.jpg", BR), I("tg24_02.jpg", FF)]),
    (150, 150, "shots", [S("stock_school_bell_1.jpg")]),
    (151, 152, "shots", [I("moccia_ilgiornale.jpg", FM), I("risi_rollingstone.jpg", others=["Claudio Risi"])]),
    (153, 156, "caption", dict(style="tag", shots=[I("libero_moccia_2026.jpg", FM, crop=[0.4, 0, 0.64, 1], logo=True, note="ảnh ghép của libero: chỉ lấy Moccia"),
                                                    I("tremetri_cover.jpg", note="bìa bản gốc Il Ventaglio"),
                                                    S("stock_ponte_milvio_0.jpg"), S("stock_love_locks_0.jpg")])),
    (157, 158, "shots", [I("ilgiornale_02.png"), S("stock_empty_class_light_2.jpg")]),
    (159, 162, "caption", dict(style="tag", shots=[I("sussidiario_bracconeri_2019.jpg", BR), S("stock_stage_lights_3.jpg"),
                                                    S("stock_theatre_empty_3.jpg"), S("stock_question_blackboard_0.jpg")])),
    (163, 166, "grid", dict(title="CHICCO? SACCHI? BENEDETTA? SHARON?", tiles=[
        I("tg24_01.jpg", FF), I("tg24_08.jpg", BR), I("tg24_20.jpg", NE), I("tg24_12.jpg", SG)])),
    (167, 169, "end_screen", dict(image="tg24_lead.jpg", title="Dopo i Titoli di Coda")),
]


def speech_gaps(audio):
    err = subprocess.run(["ffmpeg", "-i", audio, "-af", "silencedetect=n=-40dB:d=0.12", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    s = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    e = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    return [(a + b) / 2 for a, b in zip(s, e)]


def main():
    audio = os.path.join(HERE, "audio_local", "voice.mp3")
    gaps = speech_gaps(audio)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", audio],
                               capture_output=True, text=True).stdout)
    start_of, t = {}, 0.0
    for r in sorted(rows):
        start_of[r] = t
        t += rows[r]["hold"] or 0
    covered = sorted(r for a, b, *_ in PLAN for r in range(a, b + 1))
    assert covered == sorted(rows), "PLAN phải phủ đủ mọi dòng, không trùng"

    def snap(x):
        near = [g for g in gaps if abs(g - x) <= 0.8]
        return round(min(near, key=lambda g: abs(g - x)) if near else x, 2)

    scenes = []
    for k, (a, b, lay, p) in enumerate(PLAN):
        s0 = 0.0 if k == 0 else scenes[-1]["end"]
        s1 = snap(start_of[b] + rows[b]["hold"])
        if k == len(PLAN) - 1:  # màn hình kết thúc đủ 20 s, kéo dài quá câu cuối nếu cần
            s1 = round(max(dur, s0 + 20.0), 2)
        sc = {"row": a, "rows": [a, b], "start": s0, "end": s1, "layout": lay}
        if isinstance(p, list):
            p = {"shots": p}
        text = rows[p.get("text_row", a)]["screen_text"]
        sc.update(p)
        if "shots" in sc:
            for i, sh in enumerate(sc["shots"]):
                sh["share"] = rows[a + i]["hold"] if a + i <= b and len(sc["shots"]) == b - a + 1 else 1
                sh["row"] = a + i
        if text and "owner_text" not in sc:
            sc["text"] = text
        if lay == "name_card":
            sc["name"], sc["role"] = text.split("\n", 1)
        if lay == "grid":
            sc["text"] = sc["title"]
        if lay == "end_screen":
            sc["text"] = text
        if lay == "memoriam" and sc.get("name"):
            sc["text"] = f'{sc["name"]}\n{sc["sub"]}'
        if lay == "memoriam" and not sc.get("name"):
            sc["text"] = text
        scenes.append(sc)
    sb = {"episode": "i-ragazzi-della-3c", "title": "I Ragazzi della 3ª C – che fine hanno fatto gli attori oggi",
          "source": "source.json", "audio": "audio_local/voice.mp3", "music": "audio_local/precious-memories.mp3",
          "assets_dir": "assets", "design": "design.json", "full_episode": True, "end": scenes[-1]["end"],
          "voice_sec": round(dur, 2), "scenes": scenes}
    json.dump(sb, open(os.path.join(HERE, "storyboard.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(scenes), "cảnh, kết thúc", sb["end"])


if __name__ == "__main__":
    main()
