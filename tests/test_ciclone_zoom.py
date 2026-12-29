"""Exercise the exact RGB frames passed to the encoder."""

import numpy as np
import pytest
from engine import ciclone_video as video
from engine.fanta_bocuc import label_box


@pytest.mark.parametrize("scene_id", ["46", "62", "69"])
def test_only_photo_moves(scene_id, monkeypatch):
    s = next(s for s in video.scenes if s["id"] == scene_id)
    # Sample both endpoints of the same easing curve before lossy encoding.
    monkeypatch.setattr(video, "bounds", lambda s: (0, 2))
    monkeypatch.setattr(video, "yuv", lambda frame: frame.copy())
    start, end = video.frames(s)
    fixed = np.ones(start.shape[:2], dtype=bool)
    if scene_id == "46":
        fixed[:, :720] = False
    elif scene_id == "69":
        fixed[75:1005, 1130:1750] = False
    else:
        _, w, h, *_ = label_box(s["text"])
        fixed[:] = False
        fixed[902 : 903 + h, 72 : 73 + w] = True
    assert np.array_equal(start[fixed], end[fixed])
    assert np.any(start[~fixed] != end[~fixed])
