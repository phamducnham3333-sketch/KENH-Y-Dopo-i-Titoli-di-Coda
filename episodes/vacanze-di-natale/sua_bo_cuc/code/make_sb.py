"""Tạo storyboard_bocuc.json từ storyboard.json (bản 2c91d80) theo bang_sua_189_canh.csv.
Thêm tiêu điểm mặt (fx, fy, chuẩn hoá trong vùng ảnh đã cắt) dò bằng OpenCV Haar (chỉ vị trí, không nhận dạng)."""
import json, sys, os, copy
import numpy as np, cv2
from PIL import Image
EP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IM = os.path.join(EP, "images")
sb = json.load(open(os.path.join(EP, "storyboard.json"), encoding="utf-8"))
casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

def crop_of(ref, im):
    c = ref.get("crop") or [0, 0, 1, 1]
    W, H = im.size
    return im.crop((int(c[0]*W), int(c[1]*H), int(c[2]*W), int(c[3]*H)))

def focus(pic):
    g = cv2.cvtColor(np.asarray(pic.convert("RGB")), cv2.COLOR_RGB2GRAY)
    k = 1.0
    if max(g.shape) < 600:
        k = 600 / max(g.shape); g = cv2.resize(g, None, fx=k, fy=k)
    fs = [(x/k, y/k, w/k, h/k) for x, y, w, h in casc.detectMultiScale(g, 1.1, 6, minSize=(30, 30))]
    if not fs:
        return 0.5, 0.35, []
    big = max(f[2] for f in fs)
    fs = [f for f in fs if f[2] >= 0.45 * big]
    x0 = min(f[0] for f in fs); x1 = max(f[0]+f[2] for f in fs)
    y0 = min(f[1]-0.35*f[3] for f in fs); y1 = max(f[1]+1.15*f[3] for f in fs)
    w, h = pic.size
    return (x0+x1)/2/w, (y0+y1)/2/h, [[f[0]/w, f[1]/h, f[2]/w, f[3]/h] for f in fs]

TEXT = {7: "1983", 30: "", 98: "", 102: "", 113: "ANNI '90 | OGGI · 2026", 144: "", 145: "",
        159: "", 160: "", 161: "anni 2000", 181: ""}
SWAP = {117: "135.jpg", 166: "156.jpg"}
EDGE = {4: [6/820, 0, 1, 1], 48: None, 65: None}
CONTAIN = {68, 85, 111, 138, 170}

for sc in sb["scenes"]:
    r = sc["row"]
    sc.pop("closing", None)
    if r in TEXT:
        sc["text"] = TEXT[r]
    if r in SWAP:
        sc["shots"][0] = {"image": SWAP[r], "mode": "TRAN", "people": sc["shots"][0].get("people", [])}
    if r == 188:
        sc.update(layout="shots", text="In che anno l'avete visto? E con chi?", title=True,
                  shots=[{"image": "4.jpg", "crop": EDGE[4], "mode": "KHUNG", "people": []}])
        sc.pop("graphic", None)
    if r == 189:
        sc.update(layout="shots", text="", shots=[{"image": "53.jpg", "mode": "KHUNG", "people": ["Guido Nicheli"]}], place_x=0.30)
        sc.pop("graphic", None)
    if r in (1, 2):
        continue
    refs = sc.get("shots") or []
    if sc["layout"] in ("name_card", "memoriam"):
        refs = [sc]
    for ref in refs:
        if r == 4 and ref is sc["shots"][0]:
            ref["crop"] = EDGE[4]
        im = Image.open(os.path.join(IM, ref["image"])).convert("RGB")
        if r == 48:
            a = np.asarray(im.convert("L")); cols = np.where(a.mean(0) < 235)[0]
            ref["crop"] = [0, 0, (cols.max()+1)/im.width, 1]
        if r == 65:
            a = np.asarray(im.convert("L")); rows = np.where(a.mean(1) < 235)[0]
            ref["crop"] = [0, rows.min()/im.height, 1, 1]
        pic = crop_of(ref, im)
        ref["fx"], ref["fy"], ref["faces"] = focus(pic)
        ar = pic.width / pic.height
        if sc["layout"] in ("name_card", "memoriam", "split"):
            ref["fit"] = "cover"
        elif r in CONTAIN:
            ref["fit"] = "contain"
        else:
            ref["fit"] = "cover" if ar >= 1.15 else "tall"
json.dump(sb, open(os.path.join(EP, "storyboard_bocuc.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok")
