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
SWAP = {117: "135.jpg", 166: "156.jpg", 98: "89.jpg"}  # 98: ảnh 79 dọc quá hẹp, mất cằm
CROP = {24: [0, 0, 1, 0.80], 31: [0, 0, 1, 1], 131: [0.56, 0, 1, 1]}  # 131: bỏ hẳn người con (quy chuẩn)  # bìa báo: giữ đủ đầu cả nhóm
EDGE = {4: [6/820, 0, 1, 1], 48: None, 65: None}
FY = {}
EXTRA = {"4.jpg": (0.02, 0.01, 0, 0)}  # vệt trắng mảnh còn sót ở mép trái/trên
CONTAIN = {68}
TALL = {170}  # mặt quá to: chia hai bên

for sc in sb["scenes"]:
    r = sc["row"]
    sc.pop("closing", None)
    if r in TEXT:
        sc["text"] = TEXT[r]
    if r in SWAP:
        sc["shots"][0] = {"image": SWAP[r], "mode": "TRAN", "people": sc["shots"][0].get("people", [])}
    if r in CROP:
        sc["shots"][0]["crop"] = CROP[r]
    if r == 188:
        sc.update(layout="shots", text="In che anno l'avete visto? E con chi?", title=True,
                  shots=[{"image": "3.jpg", "mode": "KHUNG", "people": []}])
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

        im = Image.open(os.path.join(IM, ref["image"])).convert("RGB")
        if False:
            a = np.asarray(im.convert("L")); cols = np.where(a.mean(0) < 235)[0]
            ref["crop"] = [0, 0, (cols.max()+1)/im.width, 1]
        if False:
            a = np.asarray(im.convert("L")); rows = np.where(a.mean(1) < 235)[0]
            ref["crop"] = [0, rows.min()/im.height, 1, 1]
        pic = crop_of(ref, im)
        a = np.asarray(pic.convert("L")).astype(float)
        def flat(v): return v.mean() > 225 or (v.std() < 4 and v.mean() > 150) or (v.mean() < 22 and v.std() < 8)
        t, b, l, rr = 0, a.shape[0], 0, a.shape[1]
        while t < b // 8 and flat(a[t]): t += 1
        while b > a.shape[0] * 7 // 8 and flat(a[b-1]): b -= 1
        while l < rr // 8 and flat(a[:, l]): l += 1
        while rr > a.shape[1] * 7 // 8 and flat(a[:, rr-1]): rr -= 1
        if (t, b, l, rr) != (0, a.shape[0], 0, a.shape[1]):
            c = ref.get("crop") or [0, 0, 1, 1]; cw, ch = c[2]-c[0], c[3]-c[1]
            pad = 2
            ref["crop"] = [c[0] + cw*(l+pad*(l>0))/a.shape[1], c[1] + ch*(t+pad*(t>0))/a.shape[0],
                           c[0] + cw*(rr-pad*(rr<a.shape[1]))/a.shape[1], c[1] + ch*(b-pad*(b<a.shape[0]))/a.shape[0]]
            ref["trim"] = [t, a.shape[0]-b, l, a.shape[1]-rr]
            pic = crop_of(ref, im)
        if ref["image"] in EXTRA:
            c = ref.get("crop") or [0, 0, 1, 1]; e = EXTRA[ref["image"]]
            ref["crop"] = [c[0] + e[0], c[1] + e[1], c[2] - e[2], c[3] - e[3]]
            pic = crop_of(ref, im)
        ref["fx"], ref["fy"], ref["faces"] = focus(pic)
        if r in FY:
            ref["fy"], ref["faces"], ref["fy_manual"] = FY[r], [], True
        ar = pic.width / pic.height
        if sc["layout"] in ("name_card", "memoriam", "split"):
            ref["fit"] = "cover"
        elif r in CONTAIN:
            ref["fit"] = "contain"
        elif r in TALL:
            ref["fit"] = "tall"
        else:
            ref["fit"] = "cover" if ar >= 1.15 else "tall"
# Đổi bên ảnh/chữ xen kẽ ở các cảnh nửa chữ nửa ảnh (thẻ vai, tưởng niệm luôn ảnh phải)
last = "left"
for sc in sb["scenes"]:
    if sc["layout"] in ("name_card", "memoriam"):
        last = "right"; continue
    if sc["layout"] != "shots" or not sc.get("shots"):
        continue
    ref = sc["shots"][0]; t = sc.get("text") or ""
    if (ref.get("fit") == "tall" and t) or t.startswith("«") or sc["row"] == 14:
        sc["photo_side"] = last = "left" if last == "right" else "right"
json.dump(sb, open(os.path.join(EP, "storyboard_bocuc.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok")
