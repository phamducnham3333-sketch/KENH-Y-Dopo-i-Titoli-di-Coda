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
