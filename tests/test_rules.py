"""Luật kênh đã chốt với chủ kênh: mỗi test là một luật. Sửa luật thì sửa test và AGENTS.md cùng lúc."""
import json
import os
import subprocess
import sys

import numpy as np
import pytest
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from engine import brand, canvas, sfx  # noqa: E402
from engine.ctx import Ctx  # noqa: E402
from engine.layouts import build  # noqa: E402
import preflight  # noqa: E402

B = json.load(open(os.path.join(ROOT, "brand", "brand.json"), encoding="utf-8"))


# ---------------------------------------------------------------- nhận diện
def test_no_screen_frame():
    assert B["screen_frame"] is False
    v = np.asarray(canvas.velvet().convert("RGB")).astype(int)
    gold = np.array([0xC9, 0xA1, 0x4A])
    assert np.abs(v[:12, :, :] - gold).sum(-1).min() > 60, "viền màn hình không được có khung vàng"


def test_min_text_size():
    with pytest.raises(ValueError):
        brand.font("text", B["text_min_px"] - 1)
    brand.font("text", B["text_min_px"])


def test_lining_numerals_default():
    assert "lnum" in B["font_features"]
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    f = brand.font("display", 120)
    w_default = d.textlength("1903", font=f)
    w_lnum = d.textlength("1903", font=f, features=["lnum"])
    assert w_default == w_lnum


def test_brand_colors():
    c = B["colors"]
    assert c["gold"].upper() == "#D6AF5A" and c["ivory"].upper() == "#ECDEBA"


# ---------------------------------------------------------------- chuyển động
@pytest.fixture()
def assets(tmp_path):
    rng = np.random.default_rng(1)
    for name, size in {"small.jpg": (600, 800), "wide.jpg": (1920, 1080), "poster.jpg": (700, 1000)}.items():
        Image.fromarray(rng.integers(0, 255, (size[1], size[0], 3), dtype=np.uint8)).save(tmp_path / name)
    return tmp_path


def _frames(ctx, sc, ts):
    fn = build(ctx, sc)
    out = []
    for t in ts:
        ctx.now = sc["start"] + t
        out.append(np.asarray(fn(t, sc["end"] - sc["start"]).convert("RGB")).astype(int))
    return out


def test_image_on_velvet_is_still(assets):
    sc = {"layout": "shots", "start": 0, "end": 6, "shots": [{"image": "small.jpg"}]}
    a, b = _frames(Ctx(str(assets)), sc, [0.5, 5.5])
    assert np.abs(a - b).max() == 0, "ảnh trên nền nhung phải đứng im"


def test_fullframe_moves_only_if_long(assets):
    long_ = {"layout": "shots", "start": 0, "end": 6, "shots": [{"image": "wide.jpg"}]}
    a, b = _frames(Ctx(str(assets)), long_, [0.5, 5.5])
    assert np.abs(a - b).max() > 0, "ảnh tràn màn hình ≥3s phải chuyển động"
    short = {"layout": "shots", "start": 0, "end": 2.5, "shots": [{"image": "wide.jpg"}]}
    a, b = _frames(Ctx(str(assets)), short, [0.2, 2.3])
    assert np.abs(a - b).max() == 0, "ảnh hiện dưới 3s đứng im"


def test_motion_cycle_and_ab():
    ctx = Ctx(".")
    assert [ctx.next_move() for _ in range(6)] == B["motion"]["cycle"]
    assert [ctx.next_side() for _ in range(4)] == ["A", "B", "A", "B"]


# ---------------------------------------------------------------- âm thanh
def test_sfx_overlap_rejected():
    with pytest.raises(sfx.OverlapError):
        sfx.check_overlap([{"t": 1.0, "kind": "line", "dur": 1.0}, {"t": 1.3, "kind": "whoosh", "dur": None}])
    sfx.check_overlap([{"t": 1.0, "kind": "line", "dur": 0.5}, {"t": 3.0, "kind": "whoosh", "dur": None}])


def test_no_ding_and_key_unused():
    keys = set(B["sfx"].keys())
    assert "ding" not in keys and "key" not in keys


# ---------------------------------------------------------------- preflight
def _episode(tmp_path, scenes, cast=None):
    src = {"cast": cast or [{"name": "Viva Uno", "role": "conte", "alive": True},
                            {"name": "Morto Due", "role": "padre", "alive": False}],
           "rows": [{"row": 1, "screen_text": "VIVA UNO\nconte"}]}
    (tmp_path / "source.json").write_text(json.dumps(src), encoding="utf-8")
    sb = {"episode": "x", "source": "source.json", "audio": "a.mp3", "music": "m.mp3", "assets_dir": ".",
          "end": scenes[-1]["end"], "scenes": scenes}
    p = tmp_path / "storyboard.json"
    p.write_text(json.dumps(sb), encoding="utf-8")
    return preflight.check(str(p), check_files=False)


def test_preflight_bw_living_rejected(tmp_path):
    errs, _ = _episode(tmp_path, [{"layout": "shots", "start": 0, "end": 4,
                                   "shots": [{"image": "a.jpg", "people": ["Viva Uno"], "bw": True}]}])
    assert any("đen trắng" in e for e in errs)
    errs, _ = _episode(tmp_path, [{"layout": "shots", "start": 0, "end": 4,
                                   "shots": [{"image": "a.jpg", "people": ["Morto Due"], "bw": True}]}])
    assert not errs


def test_preflight_name_card_solo(tmp_path):
    sc = {"row": 1, "layout": "name_card", "start": 0, "end": 5, "image": "a.jpg", "people": ["Viva Uno", "Morto Due"],
          "name": "VIVA UNO", "role": "conte", "text": "VIVA UNO\nconte"}
    errs, _ = _episode(tmp_path, [sc])
    assert any("đúng 1 người" in e for e in errs) and any("solo" in e for e in errs)
    sc.update(people=["Viva Uno"], solo=True)
    errs, _ = _episode(tmp_path, [sc])
    assert not errs


def test_preflight_ai_image_rejected(tmp_path):
    for name in ("Chân dung được khôi phục.png", "Phục hồi khung hình.png", "foto-restored.jpg", "x_upscaled.jpg"):
        errs, _ = _episode(tmp_path, [{"layout": "shots", "start": 0, "end": 4,
                                       "shots": [{"image": name, "people": ["Viva Uno"]}]}])
        assert any("AI" in e for e in errs), name


def test_preflight_text_must_match_sheet(tmp_path):
    sc = {"row": 1, "layout": "name_card", "start": 0, "end": 5, "image": "a.jpg", "people": ["Viva Uno"], "solo": True,
          "name": "VIVA UNO", "role": "conte", "text": "VIVA UNO\nconte di Rivombrosa"}
    errs, _ = _episode(tmp_path, [sc])
    assert any("khác bảng phân cảnh" in e for e in errs)


def test_preflight_memoriam_text_living(tmp_path):
    errs, _ = _episode(tmp_path, [{"layout": "shots", "start": 0, "end": 4, "text": "In memoria",
                                   "shots": [{"image": "a.jpg", "people": ["Viva Uno"]}]}])
    assert any("tưởng niệm" in e for e in errs)


def test_preflight_first_face(tmp_path):
    errs, _ = _episode(tmp_path, [{"layout": "shots", "start": 0, "end": 4, "shots": [{"image": "a.jpg", "people": []}]}])
    assert any("3 giây đầu" in e for e in errs)


def test_elisa_storyboard_passes():
    p = os.path.join(ROOT, "episodes", "elisa-di-rivombrosa", "storyboard.json")
    errs, _ = preflight.check(p, check_files=False)
    assert errs == []


# ---------------------------------------------------------------- chống lặp (bài học chung, áp theo kiểu kênh Ý)
def test_motion_no_repeat_and_reuse_changes():
    ctx = Ctx(".", {"motion_order": ["pan_right", "zoom_in", "pan_up", "zoom_out", "pan_left", "pan_down"]})
    seq = [ctx.next_move("a.jpg" if i % 3 == 0 else f"x{i}.jpg") for i in range(18)]
    assert all(a != b for a, b in zip(seq, seq[1:])), "hai ảnh liền nhau không cùng chuyển động"
    moves_a = [m for i, m in enumerate(seq) if i % 3 == 0]
    assert len(set(moves_a)) == len(moves_a), "ảnh dùng lại phải đổi kiểu chuyển động"


def test_motion_order_must_be_approved_moves():
    with pytest.raises(AssertionError):
        Ctx(".", {"motion_order": ["zoom_in", "spin", "pan_left", "zoom_out", "pan_right", "pan_up"]})


def test_check_design_rejects_clone(tmp_path):
    import check_design
    d = {"episode": "a", "motion_seed": 1, "motion_order": B["motion"]["cycle"], "crossfade_sec": 0.3,
         "velvet_grain": 2.2, "first_side": "A", "caption_default": "tag", "motif": "x"}
    p = tmp_path / "design.json"
    p.write_text(json.dumps(d), encoding="utf-8")
    assert check_design.check(str(p), others=[dict(d, episode="b")])
    other = dict(d, episode="b", motion_seed=2, crossfade_sec=0.4, first_side="B", motif="y")
    assert not check_design.check(str(p), others=[other])


def test_preflight_placeholder_rejected(tmp_path):
    errs, _ = _episode(tmp_path, [{"layout": "caption", "style": "band", "start": 0, "end": 4, "text": "[TẬP SAU]",
                                   "rows": [1, 1], "row": 1, "shots": [{"image": "a.jpg", "people": ["Viva Uno"]}]}])
    assert any("giữ chỗ" in e for e in errs)


def test_caption_label_stays_in_its_row(tmp_path):
    """Nhãn chữ chỉ hiện trong dòng của nó; sang ảnh dòng sau thì hết nhãn (chủ kênh 07/12)."""
    for k, col in enumerate([(200, 60, 60), (60, 200, 60), (60, 60, 200)]):
        Image.new("RGB", (1920, 1080), col).save(tmp_path / f"c{k}.jpg")
    ctx = Ctx(str(tmp_path))
    sc = {"layout": "caption", "style": "tag", "text": "GENNAIO 1987", "row": 1, "start": 0, "end": 12,
          "shots": [{"image": f"c{k}.jpg", "share": 4, "row": 1 + k, "move": "zoom_in"} for k in range(3)]}
    f = build(ctx, sc)
    ref = build(ctx, dict(sc, layout="shots"))  # cùng ảnh, không nhãn
    y = 1080 - 160
    with_label = np.asarray(f(3.0, 12))[y, 960]
    assert not np.allclose(with_label, np.asarray(ref(3.0, 12))[y, 960], atol=3)
    for t in (6.0, 10.0):
        assert np.allclose(np.asarray(f(t, 12))[y, 960], np.asarray(ref(t, 12))[y, 960], atol=3)


def test_tag_label_never_covers_framed_poster(tmp_path):
    """Poster/ảnh đóng khung luôn nằm trên nhãn; hộp nhãn dài theo chữ đang gõ (chủ kênh 07/12)."""
    Image.new("RGB", (600, 900), (255, 255, 255)).save(tmp_path / "poster.jpg")
    ctx = Ctx(str(tmp_path))
    sc = {"layout": "caption", "style": "tag", "text": "ACQUA E SAPONE • 1983", "row": 1, "start": 0, "end": 6,
          "shots": [{"image": "poster.jpg", "share": 1, "row": 1}]}
    f = build(ctx, sc)
    late = np.asarray(f(5.5, 6)).astype(int)
    # vùng ngay trên hộp nhãn phải là nền nhung, không phải poster trắng/viền ngà
    assert late[1080 - 215, 960].sum() < 400
    # lúc mới gõ vài chữ, hộp chưa dài tới mép phải của câu đầy đủ
    early = np.asarray(f(0.9, 6)).astype(int)
    assert early[1080 - 160, 1150].sum() < 400 or abs(early[1080 - 160, 1150] - late[1080 - 160, 1150]).sum() > 30


def test_v3_concrete_fonts():
    from engine import v3
    assert v3.background().size == (1920, 1080)
    assert v3.GOLD == '#F5B82E' and v3.INK == '#161513'
    assert v3.font(44, 'label').getname()[0] == 'Atkinson Hyperlegible'
    assert 'Merriweather' in v3.font(104, 'title').getname()[0]
    with pytest.raises(ValueError):
        v3.font(43, 'title')


def test_v3_chapter_flash_exactly_two_frames_and_no_dissolve():
    from engine.render import make_frame_fn
    scenes = [dict(start=i, end=i+1, row=i+1, layout='note', text='Due parole',
                   flash=bool(i), shots=[]) for i in range(2)]
    frame, _ = make_frame_fn({'scenes': scenes}, Ctx('', {'version': 3}))
    for i in range(2):
        assert frame(1+i/30).getextrema() == ((255, 255),)*3
    assert frame(1+2/30).tobytes() == frame(0).tobytes()


def test_v3_poster_and_small_images_do_not_fill_or_move():
    from engine import v3
    ctx = Ctx('', {'version': 3})
    for layout, width in [('shots', 999), ('poster', 1600)]:
        ctx._img['sample'] = Image.new('RGB', (width, 600), 'red')
        sc = dict(layout=layout, text='', shots=[{'image': 'sample'}])
        frame = v3.build(ctx, sc, [])
        assert frame(0, 6).getpixel((0, 0)) == v3.background().getpixel((0, 0))
        assert frame(0, 6).tobytes() == frame(5, 6).tobytes()


def test_v3_zero_crossfade_only(tmp_path):
    import check_design
    path = tmp_path / 'design.json'
    for version, fade, valid in [(3, 0, True), (3, .3, False), (2, 0, False)]:
        path.write_text(json.dumps(dict(version=version, crossfade_sec=fade)))
        assert bool(check_design.check(path, [])) != valid


def test_qa_720_only_for_draft(tmp_path, monkeypatch):
    import qa_check
    video = str(tmp_path / 'test.mp4')
    (tmp_path / 'test.mp4.sfx.json').write_text('{"audible":[]}')
    streams = [dict(codec_type='video', codec_name='h264', width=1280, height=720, r_frame_rate='30/1'),
               dict(codec_type='audio', codec_name='aac')]
    monkeypatch.setattr(qa_check, 'probe', lambda p: dict(streams=streams, format={'duration': 1}))
    monkeypatch.setattr(qa_check, 'black_spans', lambda p: [])
    monkeypatch.setattr(qa_check, 'peak_db', lambda p: -2)
    assert qa_check.check(video, draft=True) == []
    assert '1920×1080' in qa_check.check(video)[0]
    streams.append(streams[-1])
    assert qa_check.check(video, draft=True)


def test_v3_card_uses_one_sound_and_solid_panel():
    from engine import v3
    ctx = Ctx('', {'version': 3})
    ctx._img['solo'] = Image.new('RGB', (1280, 720), 'green')
    sc = dict(layout='name_card', row=1, text='NEL RUOLO DI · BILLO · Jerry Calà',
              image='solo', shots=[])
    frame = v3.build(ctx, sc, [])
    for t in (0.1, 0.3, 1):
        ctx.now = t
        im = frame(t, 4)
    assert [e['kind'] for e in ctx.events] == ['whoosh']
    assert im.getpixel((922, 500)) == (0, 128, 0)
    assert im.getpixel((921, 500)) != (0, 128, 0)
    assert im.getpixel((66, 470)) == (22, 21, 19)


def test_vacanze_csv_limits_and_full_frame_guard():
    from engine.vacanze import size_for
    sample = Image.new("RGB", (447, 447))
    assert size_for(sample, dict(mode="KHUNG", bounds=[894, 894])) == (894, 894)
    with pytest.raises(ValueError):
        size_for(sample, dict(mode="TRAN", image="43.jpg"))
    assert size_for(Image.new("RGB", (1280, 720)), dict(mode="TRAN")) == (1920, 1080)


def test_vacanze_caption_and_number_are_separate():
    from engine.vacanze import band, marker
    im = Image.new("RGB", (1920, 1080), "white")
    band(im, "Berlino · 1993", accent=True)
    assert im.getpixel((96, 983)) == (245, 184, 46)
    assert im.getpixel((96, 984)) == (255, 255, 255)
    assert im.getpixel((95, 983)) == (255, 255, 255)
    before = np.asarray(im)
    marker(im, 55)
    y, x = np.where(np.any(before != np.asarray(im), axis=2))
    assert x.min() > 1800 and y.max() < 100


def test_vacanze_no_blank_tail_or_photo_overzoom():
    from engine.vacanze import build, zoom_box
    ctx = Ctx("")
    ctx._img["test"] = Image.new("RGB", (800, 450), "red")
    ref = dict(image="test", mode="KHUNG", bounds=[1600, 900])
    sc = dict(layout="shots", row=35, shots=[ref], start=0, end=6,
              caption_at=3, text="OGGI · 2026", push=True, location=False)
    frame = build(ctx, sc, [])
    for t in (0, 3, 5.99):
        im = frame(t, 6)
        assert im.getpixel((960, 540)) == (255, 0, 0)
        assert im.getpixel((0, 0)) == (114, 0, 0)
    crop = zoom_box(ctx.image("test"), (1538, 865), 1.04)
    assert 1538 / (crop[2] - crop[0]) <= 2
    assert sum(crop[::2]) == pytest.approx(800)


def test_vacanze_grid_preserves_non_flipping_tiles():
    from engine.vacanze import grid
    ctx = Ctx("")
    ctx._img["old"] = Image.new("RGB", (480, 330), "red")
    ctx._img["new"] = Image.new("RGB", (480, 330), "green")
    old = [dict(image="old", people=[str(i)], role="Ruolo") for i in range(6)]
    new = [dict(image="new", people=[str(i)]) for i in (0, 1, 3, 5)]
    frame = grid(ctx, dict(layout="flip", shots=new, text="1983"), old)
    start, end = frame(0), frame(5.5)
    for i in range(6):
        xy = (120 + 600 * (i % 3), 140 + 465 * (i // 3))
        assert start.getpixel(xy) == (255, 0, 0)
        assert end.getpixel(xy) == ((255, 0, 0) if i in (2, 4) else (0, 128, 0))


def test_vacanze_whole_photo_push_keeps_all_edges():
    from engine.vacanze import grow_frame
    pic = Image.new("RGB", (653, 357), "red")
    early = grow_frame(pic, (1306, 714), 0)
    late = grow_frame(pic, (1306, 714), 1)
    assert early.getbbox()[0] > late.getbbox()[0] > 0
    assert early.getbbox()[1] > late.getbbox()[1] > 0
    assert late.getbbox()[2] < late.width and late.getbbox()[3] < late.height
    assert late.getpixel((late.width // 2, late.height // 2)) == (255, 0, 0, 255)


def test_v12_all_screen_text_has_glyphs():
    from openpyxl import load_workbook
    from engine.vacanze import segments
    from engine.glyphs import cmap
    book = load_workbook(os.path.join(ROOT, 'episodes/vacanze-di-natale/phan_canh_v12.xlsx'),
                         read_only=True, data_only=True)
    rows = iter(book['1. Phân cảnh'].values)
    header = next(rows)
    label = header.index('Chữ trên màn hình')
    scenes, arrows = set(), set()
    for row in rows:
        if not row[0]:
            continue
        key = int(str(row[0]).rstrip('abcdef'))
        scenes.add(key)
        text = row[label] or ''
        if '→' in text:
            arrows.add(key)
        for weight in (0, -1, 400, 700, 900):
            parts = segments(text, 44, weight)
            assert ''.join(s for _, s in parts) == text
            assert all(ord(c) in cmap(f.path) for f, run in parts for c in run)
    book.close()
    assert scenes == set(range(1, 190))
    assert arrows == {23, 46, 125, 172}


def test_v12_bergamo_rome_and_water():
    from engine.vacanze import italy_xy, brand
    mask = Image.open(brand / 'italy-land.png')
    assert mask.getpixel(italy_xy(45.7, 9.67)) == 217
    assert mask.getpixel(italy_xy(41.9, 12.5)) == 217
    assert mask.getpixel(italy_xy(41.9, 11.7)) == 0
    assert mask.getpixel(italy_xy(42, 16)) == 0


def test_vacanze_full_source_and_reuse():
    import hashlib
    from collections import Counter
    from pathlib import Path
    from engine.storyboard import image_refs, load
    base=Path(ROOT)/"episodes/vacanze-di-natale"
    sb=load(base/"storyboard.json")
    rows=json.loads((base/"source.json").read_text())["rows"]
    assert len(sb["scenes"])==len(rows)==189
    digests=Counter()
    previous=set()
    empty=[]
    for sc,row in zip(sb["scenes"],rows):
        assert sc["text"]==row["screen_text"]
        current={hashlib.sha256((base/"images"/r["image"]).read_bytes()).digest() for r in image_refs(sc)}
        if not current:
            empty.append(sc["row"])
        assert not current & previous
        previous=current
        digests.update(current)
        if current and sc["end"]-sc["start"]>7:
            assert sc["push"] or sc["layout"] in ("memoriam","name_card")
    assert max(digests.values())==2
    assert empty==[18,44,46,47,49,50,82,109,110,129,150,151,163,167,177,178,187,188,189]
    assert [s['row'] for s in sb['scenes'] if s['layout']=='memoriam']==[54,94,132,164]
    assert all(s["closing"]==sb["end"]-20 for s in sb["scenes"][-3:])


def test_vacanze_full_map_and_baroni():
    from engine.vacanze import italy_xy, map_frame
    from engine.storyboard import load
    x,y=italy_xy(45.70,9.67)
    assert 320<y<380 and x==816
    im=map_frame({"map":"bergamo","text":"Bergamo · 1934"})(1,3.5)
    assert im.getpixel((x+19,y))==(245,184,46)
    sc=load(os.path.join(ROOT,'episodes/vacanze-di-natale/storyboard.json'))['scenes'][139]
    assert sc["people"]==["Paolo Baroni"]
    assert sc["crop"][0]>.5 and sc["crop"][1]>=73/720


def test_full_encoder_static_frames_have_distinct_times(tmp_path):
    import av
    from engine.full_encode import encode
    path=str(tmp_path/"sample.mp4")
    ctx=Ctx("",{"version":3})
    scenes=[dict(row=i+1,start=i/2,end=(i+1)/2,revision=2,shots=[],text="Prova",
                 layout="note",flash=bool(i)) for i in range(2)]
    encode({"scenes":scenes},ctx,path,18)
    with av.open(path) as f:
        times=[frame.time for frame in f.decode(video=0)]
    assert times==pytest.approx([i/30 for i in range(30)])
