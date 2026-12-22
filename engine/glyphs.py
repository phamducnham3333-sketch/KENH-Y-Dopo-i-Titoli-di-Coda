"""Select fonts by Unicode cmap, preserving the baseline of mixed runs."""

from functools import lru_cache
from itertools import groupby
from fontTools.ttLib import TTFont


@lru_cache
def cmap(path):
    with TTFont(path, lazy=True) as font:
        return frozenset(font.getBestCmap())


def runs(text, fonts):
    def choose(c):
        for f in fonts:
            if ord(c) in cmap(f.path):
                return f
        raise ValueError(f"Missing glyph {c!r} U+{ord(c):04X}")

    return [(font, "".join(chars)) for font, chars in groupby(text, choose)]
