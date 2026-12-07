"""Số → chữ tiếng Ý (0–9999), để so số trên màn hình với lời đọc viết bằng chữ."""
U = "zero uno due tre quattro cinque sei sette otto nove dieci undici dodici tredici quattordici quindici sedici " \
    "diciassette diciotto diciannove".split()
T = "_ _ venti trenta quaranta cinquanta sessanta settanta ottanta novanta".split()


def words(n):
    if n < 20:
        return U[n]
    if n < 100:
        t, u = divmod(n, 10)
        w = T[t]
        if u in (1, 8):
            w = w[:-1]
        return w + ("" if u == 0 else ("tré" if u == 3 else U[u]))
    if n < 1000:
        h, r = divmod(n, 100)
        return ("cento" if h == 1 else U[h] + "cento") + ("" if r == 0 else words(r))
    k, r = divmod(n, 1000)
    return ("mille" if k == 1 else words(k) + "mila") + ("" if r == 0 else words(r))
