"""Chapter IX, M1: the land between Gajanur and Kamagere (PC, 27 Dec 2026). Makes data/m9_land.npz for map9_v1.py.
Heights: AWS Terrarium tiles, zoom 10 (chapter1/data/terrarium10). Forest, open land and water: read from Google's satellite view (gmap_capture, never shown on screen).
The road: data/m9_route.json, OSRM on OSM roads through the places of Google's first route (27 Dec 2026: 78.9 km through Chamarajanagar, Yelandur and round Kollegal; ours 79.0).
1 unit = 1 km, x east, y north, 0,0 = 11.96 N 77.12 E.   Run with the ComfyUI venv python: python -I map9_prep_v1.py"""
import json, math, os, sys
import numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); D = HERE + "/data/"; TI = HERE + "/../chapter1/data/terrarium10/"; G = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/acv-remotion/public/gmap/veer_ix_kamagere_sat"
CLAT, CLON = 11.96, 77.12; MX, MY = 111.320 * math.cos(math.radians(CLAT)), 110.574; X0, X1, Y0, Y1, ST = -82.0, 82.0, -84.0, 70.0, .25
fs = [f[:-4].split("_") for f in os.listdir(TI) if f.endswith(".png")]; xs, ys = sorted({int(f[1]) for f in fs}), sorted({int(f[2]) for f in fs}); mos = np.zeros((len(ys) * 256, len(xs) * 256), np.float32)
for x in xs:
    for y in ys: a = np.asarray(Image.open(f"{TI}10_{x}_{y}.png").convert("RGB"), np.float32); mos[(y - ys[0]) * 256:(y - ys[0] + 1) * 256, (x - xs[0]) * 256:(x - xs[0] + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
nx, ny = round((X1 - X0) / ST) + 1, round((Y1 - Y0) / ST) + 1; gx, gy = np.meshgrid(np.linspace(X0, X1, nx), np.linspace(Y0, Y1, ny)); lat, lon = CLAT + gy / MY, CLON + gx / MX; my_ = lambda la: (1 - np.arcsinh(np.tan(np.radians(la))) / np.pi) / 2; mx_ = lambda lo: (lo + 180) / 360
u, v = (mx_(lon) * 1024 - xs[0]) * 256 - .5, (my_(lat) * 1024 - ys[0]) * 256 - .5; h = cv2.remap(mos, u.astype(np.float32), v.astype(np.float32), cv2.INTER_CUBIC); print("heights", h.min(), h.max(), (nx, ny))
J = json.load(open(G + ".json")); im = np.asarray(Image.open(G + ".png").convert("RGB"), np.float32); ih, iw = im.shape[:2]; sc = 256 * 2 ** J["zoom"] * J["dsf"]; su, sv = iw / 2 + (mx_(lon) - mx_(J["lon"])) * sc, ih / 2 + (my_(lat) - my_(J["lat"])) * sc; b = cv2.GaussianBlur(im, (0, 0), 5.0); r, g, bl = b[..., 0], b[..., 1], b[..., 2]; val = b.max(2)
# measured on known spots: forest is 38 to 90 bright, open land 91 to 164. The watered fields north-west of Kollegal are dark too, but they aren't forest
wat = ((bl > r * 1.12) & (bl > g * .98) & (val < 110)).astype(np.float32); fo = np.clip((98 - val) / 16, 0, 1) * np.clip((.03 - (r - g) / (r + g + 1e-3)) / .03, 0, 1); fo = cv2.GaussianBlur(cv2.medianBlur((fo * 255).astype(np.uint8), 11).astype(np.float32) / 255, (0, 0), 3); R = lambda a: cv2.remap(a, su.astype(np.float32), sv.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
F, W = R(fo) * (1 - np.clip((gy - 24) / 8, 0, 1) * np.clip((6 - gx) / 10, 0, 1)), np.clip(R(cv2.GaussianBlur(wat, (0, 0), 2)) * 1.6, 0, 1); L = R(cv2.GaussianBlur(im.mean(2), (0, 0), 1.2)); L = (L - cv2.GaussianBlur(L, (0, 0), 14)) / 40; rt = json.load(open(D + "m9_route.json"))["ll"]; P = np.array([((lo - CLON) * MX, (la - CLAT) * MY) for la, lo in rt], np.float32)
np.savez_compressed(D + "m9_land.npz", x0=X0, y0=Y0, st=ST, h=h.astype(np.float32), forest=F.astype(np.float32), water=W.astype(np.float32), fine=np.clip(L, -1, 1).astype(np.float32), route=P); print("forest share", float((F > .5).mean()), "water", float((W > .5).mean()), "route pts", len(P))
v_ = np.dstack([L * 60 + 150 - F * 110, L * 60 + 150 - F * 70, L * 50 + 130 - F * 80 + W * 120]).clip(0, 255).astype(np.uint8)[::-1].copy(); hs = np.gradient(cv2.GaussianBlur(h, (0, 0), 1)); v_ = (v_ * np.clip(1 + (hs[1][::-1] - hs[0][::-1])[..., None] * .010, .4, 1.6)).clip(0, 255).astype(np.uint8); [cv2.circle(v_, (int((p[0] - X0) / ST), int((Y1 - p[1]) / ST)), 1, (255, 170, 60), -1) for p in P]; Image.fromarray(v_).save(D + "m9_preview.png")
