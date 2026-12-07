"""Trạng thái một lần dựng: ảnh, sự kiện âm thanh, bộ đếm bố cục A/B và kiểu chuyển động."""
import os

from PIL import Image

from .brand import MOTION


class Ctx:
    def __init__(self, assets_dir, design=None):
        self.assets_dir = assets_dir
        self.design = design or {}
        # thứ tự chuyển động riêng của tập (design.json), vẫn chỉ gồm 6 kiểu đã duyệt
        self.cycle = self.design.get("motion_order") or MOTION["cycle"]
        assert sorted(self.cycle) == sorted(MOTION["cycle"]), "motion_order phải là hoán vị của 6 kiểu đã duyệt"
        self._last_move = None
        self._side = 0 if self.design.get("first_side", "A") == "A" else 1
        self._img_moves = {}
        self.now = 0.0          # thời điểm toàn cục của khung đang dựng
        self.events = []        # {"t", "kind", "dur"}
        self._seen = set()
        self._move = 0
        self._img = {}

    # ảnh
    def image(self, name):
        if name not in self._img:
            self._img[name] = Image.open(os.path.join(self.assets_dir, name)).convert("RGB")
        return self._img[name]

    # bố cục A (ảnh trái, chữ phải) / B (chữ trái, ảnh phải) luân phiên
    def next_side(self):
        s = "A" if self._side % 2 == 0 else "B"
        self._side += 1
        return s

    def next_move(self, image=None):
        """Kiểu chuyển động kế tiếp: không trùng ảnh liền trước; ảnh dùng lại thì khác kiểu lần trước của chính ảnh đó."""
        for _ in range(len(self.cycle)):
            k = self.cycle[self._move % len(self.cycle)]
            self._move += 1
            if k != self._last_move and k not in self._img_moves.get(image, ()):
                break
        self._last_move = k
        if image:
            self._img_moves.setdefault(image, set()).add(k)
        return k

    # âm thanh: ghi một lần cho mỗi khóa; local_t = thời gian đã trôi kể từ lúc hiệu ứng bắt đầu
    def sfx(self, key, kind, local_t, dur=None):
        if key in self._seen:
            return
        self._seen.add(key)
        self.events.append({"t": round(self.now - local_t, 4), "kind": kind, "dur": dur})
