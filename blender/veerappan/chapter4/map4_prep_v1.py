"""Chapter IV, S04: the land between Ramapura and Meenyam (PC, 27 Dec 2026). Makes data/m4_land.npz for build_ch04_s04_map_v1.py.
Heights: AWS Terrarium tiles, zoom 10 (chapter1/data/terrarium10). Forest and open land near the road: read from Google's satellite view (gmap_capture veer_iv_meenyam_sat, zoom 12, never shown on screen); far away from Chapter IX's land (chapter6/data/m9_land.npz).
The road: data/m4_route_osrm.json, 23.6 km; Google Maps on 27 Dec 2026: 23.7 km, from the Ramapura police station to the memorial of the 2 officers, all of it through forest.
1 unit = 1 km, x east, y north, 0,0 = 11.96 N 77.12 E (the same as Chapter IX's map). The grid is fine near the road (80 m) and coarse far away.   Run with the ComfyUI venv python: python -I map4_prep_v1.py"""
import json, math, os
import numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); D = HERE + "/data/"; TI = HERE + "/../chapter1/data/terrarium10/"; G = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/acv-remotion/public/gmap/veer_iv_meenyam_sat"
CLAT, CLON = 11.96, 77.12; MX, MY = 111.320 * math.cos(math.radians(CLAT)), 110.574; mx_ = lambda lo: (lo + 180) / 360; my_ = lambda la: (1 - np.arcsinh(np.tan(np.radians(la))) / np.pi) / 2
def axis(a, b, lo, hi, st=.08, grow=1.06):      # even steps between a and b, then wider and wider ones to lo and hi
    A = list(np.arange(a, b + 1e-6, st)); s = st
    while A[-1] < hi: s = min(s * grow, 1.4); A.append(A[-1] + s)
    s = st
    while A[0] > lo: s = min(s * grow, 1.4); A.insert(0, A[0] - s)
    return np.clip(np.array(A), lo, hi)
xs, ys = axis(12, 44, -40, 84), axis(-30, 13, -86, 60); gx, gy = np.meshgrid(xs, ys); lat, lon = CLAT + gy / MY, CLON + gx / MX
fs = [f[:-4].split("_") for f in os.listdir(TI) if f.endswith(".png")]; tx, ty = sorted({int(f[1]) for f in fs}), sorted({int(f[2]) for f in fs}); mos = np.zeros((len(ty) * 256, len(tx) * 256), np.float32)
for x in tx:
    for y in ty: a = np.asarray(Image.open(f"{TI}10_{x}_{y}.png").convert("RGB"), np.float32); mos[(y - ty[0]) * 256:(y - ty[0] + 1) * 256, (x - tx[0]) * 256:(x - tx[0] + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
u, v = (mx_(lon) * 1024 - tx[0]) * 256 - .5, (my_(lat) * 1024 - ty[0]) * 256 - .5; h = cv2.remap(cv2.GaussianBlur(mos, (0, 0), .6), u.astype(np.float32), v.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); print("heights", h.min(), h.max(), h.shape)
J = json.load(open(G + ".json")); im = np.asarray(Image.open(G + ".png").convert("RGB"), np.float32); ih, iw = im.shape[:2]; sc = 256 * 2 ** J["zoom"] * J["dsf"]; su, sv = iw / 2 + (mx_(lon) - mx_(J["lon"])) * sc, ih / 2 + (my_(lat) - my_(J["lat"])) * sc
b = cv2.GaussianBlur(im, (0, 0), 4.0); r, g, bl = b[..., 0], b[..., 1], b[..., 2]; val = b.max(2); fo = np.clip((120 - val) / 18, 0, 1) * np.clip((.085 - (r - g) / (r + g + 1e-3)) / .04, 0, 1); fo = cv2.GaussianBlur(cv2.medianBlur((fo * 255).astype(np.uint8), 15).astype(np.float32) / 255, (0, 0), 3); wat = ((bl > r * 1.10) & (bl > g * .96) & (val < 110)).astype(np.float32); R = lambda a: cv2.remap(a, su.astype(np.float32), sv.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
Z = np.load(HERE + "/../chapter6/data/m9_land.npz"); q = lambda A: cv2.remap(A, ((gx - float(Z["x0"])) / float(Z["st"])).astype(np.float32), ((gy - float(Z["y0"])) / float(Z["st"])).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); edge = np.minimum(np.minimum(su, iw - su), np.minimum(sv, ih - sv)); near = np.clip(edge / 260, 0, 1)
F = R(fo) * near + q(Z["forest"]) * (1 - near); W = np.clip(R(cv2.GaussianBlur(wat, (0, 0), 2)) * 1.6, 0, 1) * near + q(Z["water"]) * (1 - near); L = R(cv2.GaussianBlur(im.mean(2), (0, 0), 1.6)) ; Lb = R(cv2.GaussianBlur(im.mean(2), (0, 0), 60)); L = np.clip((L - Lb) / 42, -1, 1) * near + q(Z["fine"]) * (1 - near)
xy = lambda c: np.array([((lo - CLON) * MX, (la - CLAT) * MY) for lo, la in c], np.float32); rt = xy(json.load(open(D + "m4_route_osrm.json"))["routes"][0]["geometry"]["coordinates"]); lg = xy(json.load(open(D + "m4_road_long_osrm.json"))["routes"][0]["geometry"]["coordinates"]); np.savez_compressed(D + "m4_land.npz", xs=xs, ys=ys, h=h.astype(np.float32), forest=F.astype(np.float32), water=W.astype(np.float32), fine=L.astype(np.float32), route=rt, road=lg)
near_ = (gx > 14) & (gx < 42) & (gy > -28) & (gy < 11); print("forest share near", float((F[near_] > .5).mean()), "on the road", float(np.mean([F[np.abs(ys - p[1]).argmin(), np.abs(xs - p[0]).argmin()] > .5 for p in rt])), "route", len(rt), "grid", gx.shape)
i0, i1, j0, j1 = np.searchsorted(ys, -30), np.searchsorted(ys, 13), np.searchsorted(xs, 12), np.searchsorted(xs, 44); sub = lambda a: a[i0:i1, j0:j1][::-1]; hs = np.gradient(cv2.GaussianBlur(sub(h), (0, 0), 1)); v_ = np.dstack([sub(L) * 40 + 165 - sub(F) * 110, sub(L) * 40 + 165 - sub(F) * 70, sub(L) * 34 + 140 - sub(F) * 80 + sub(W) * 120]) * np.clip(1 + (hs[1] - hs[0])[..., None] * .02, .4, 1.6); v_ = v_.clip(0, 255).astype(np.uint8).copy(); H_ = v_.shape[0]
for p, c in [(q_, (255, 170, 60)) for q_ in rt]: cv2.circle(v_, (int((p[0] - 12) / .08), int((13 - p[1]) / .08)), 1, c, -1)
Image.fromarray(v_).save(D + "m4_preview.png")
