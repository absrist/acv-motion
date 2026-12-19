"""Trace a vehicle from ChatGPT's four-view turnaround sheet (front | left side | rear | top, transparent PNG) into numbers
the Blender builder uses: the side outline in metres (wheels and roof light bar cut out), the wheels, the light bar, and
each view's box and scale for the four-way blueprint texture.

  python -I van_profile.py <sheet.png> <out.json> <length_m> [--check check.png] [--wheels N] [--no-lightbar]
"""
import json, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw

sheet, out, L_M = sys.argv[1], sys.argv[2], float(sys.argv[3])
check = sys.argv[sys.argv.index("--check") + 1] if "--check" in sys.argv else None
NWH = int(sys.argv[sys.argv.index("--wheels") + 1]) if "--wheels" in sys.argv else 2
NOLB = "--no-lightbar" in sys.argv
im = np.asarray(Image.open(sheet).convert("RGBA")).astype(np.float32)
H, W = im.shape[:2]; A = im[..., 3] > 128
lum = (0.299 * im[..., 0] + 0.587 * im[..., 1] + 0.114 * im[..., 2])

cols = A.any(0); runs = []; x = 0
while x < W:
    if cols[x]:
        x0 = x
        while x < W and cols[x]: x += 1
        runs.append([x0, x - 1])
    else: x += 1
merged = []
for r in runs:                                                  # join runs split by gaps under 12 px (antennas, mirrors)
    if merged and r[0] - merged[-1][1] < 12: merged[-1][1] = r[1]
    else: merged.append(r)
merged = [r for r in merged if r[1] - r[0] > 40]
assert len(merged) == 4, merged
names = ["front", "side", "rear", "top"]; V = {}
for n, (x0, x1) in zip(names, merged):
    rows = np.where(A[:, x0:x1 + 1].any(1))[0]; V[n] = dict(x0=int(x0), x1=int(x1), y0=int(rows[0]), y1=int(rows[-1]))

# ---- side: roof line, light bar, wheels
s = V["side"]; sx0, sx1, sy0, sy1 = s["x0"], s["x1"], s["y0"], s["y1"]
M = A[sy0:sy1 + 1, sx0:sx1 + 1].copy(); h, w = M.shape
cnt = M.sum(1); roof = int(np.argmax(cnt > 0.35 * w))           # first row that is mostly roof
lb = M[:roof].copy(); ly, lx = np.where(lb)
light = None
if len(ly) and not NOLB:
    light = dict(x0=int(lx.min()), x1=int(lx.max()), y0=int(ly.min()), y1=int(roof))
    M[:roof] = False
bottom = np.array([np.where(M[:, x])[0].max() if M[:, x].any() else -1 for x in range(w)])
touch = bottom >= h - 4                                          # only the tyres reach the ground row
truns = []; x = 0
while x < w:
    if touch[x]:
        x0 = x
        while x < w and touch[x]: x += 1
        truns.append((x0, x - 1))
    else: x += 1
truns = sorted(truns, key=lambda r: r[1] - r[0], reverse=True)[:NWH]
wheels = []
for (a, b) in truns:
    cx0 = (a + b) / 2.0; pts = []
    for y in range(h - 2, int(h * 0.6), -1):                       # tyre edges row by row until the body (arch) joins in
        row = M[y]; xs = np.where(row)[0]
        if not len(xs): break
        # the alpha run that contains the contact centre
        k = int(round(cx0)); 
        if not row[k]: break
        l = k
        while l > 0 and row[l - 1]: l -= 1
        r = k
        while r < w - 1 and row[r + 1]: r += 1
        if r - l > 2 * 0.09 * w: break                             # wider than any tyre: the body has joined
        pts += [(l, y), (r, y)]
    P = np.array(pts, float); X, Y = P[:, 0], P[:, 1]
    Am = np.c_[2 * X, 2 * Y, np.ones(len(X))]; bv = X ** 2 + Y ** 2
    cxf, cyf, c3 = np.linalg.lstsq(Am, bv, rcond=None)[0]; rf = float(np.sqrt(c3 + cxf ** 2 + cyf ** 2))
    wheels.append(dict(cx=float(cxf), cy=float(cyf), r=rf, n=len(pts)))
wheels.sort(key=lambda d: d["cx"])
for wh in wheels:                                                # cut the wheel and its gap out of the body
    cv2.circle(M.view(np.uint8), (int(round(wh["cx"])), int(round(wh["cy"]))), int(round(wh["r"] + 5)), 0, -1)
M = cv2.morphologyEx(M.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
cs, _ = cv2.findContours(M, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
c = max(cs, key=cv2.contourArea); poly = cv2.approxPolyDP(c, 1.3, True)[:, 0, :].astype(float)

sc = L_M / w                                                     # metres per pixel (bumper to bumper = L_M)
ground = h - 1

def side_m(px, py):                                               # image (side-local) -> X forward (front = image left), Z up
    return (w / 2.0 - px) * sc, (ground - py) * sc

prof = [side_m(px, py) for px, py in poly]
arch = []
for px, py in poly:
    on = any(abs(np.hypot(px - wh["cx"], py - wh["cy"]) - (wh["r"] + 5)) < 3.5 and py < wh["cy"] + 6 for wh in wheels)
    arch.append(bool(on))
H_m = (ground - (light["y0"] if light else 0)) * sc

def view_scale(v, total_h):                                       # front / rear / top: scale from their own height or length
    return total_h / (v["y1"] - v["y0"] + 1)

out_d = dict(sheet=sheet, img_w=W, img_h=H, length_m=L_M, side_scale=sc, views=V, height_m=H_m,
             side=dict(ground_px=sy0 + ground, front_px=sx0, w_px=w),
             profile=prof, arch=arch,
             wheels=[dict(x=side_m(wh["cx"], wh["cy"])[0], z=wh["r"] * sc, r=wh["r"] * sc) for wh in wheels],
             light=(dict(x0=side_m(light["x1"], 0)[0], x1=side_m(light["x0"], 0)[0], z0=(ground - light["y1"]) * sc,
                         z1=(ground - light["y0"]) * sc) if light else None))
for n in ("front", "rear"):
    v = V[n]; s_ = view_scale(v, H_m); A_ = A[v["y0"]:v["y1"] + 1, v["x0"]:v["x1"] + 1]
    hh = A_.shape[0]; rowsw = []
    for fr in (0.55, 0.62, 0.70, 0.78):                          # body width between the lamps and the bumper (no mirrors)
        rr = np.where(A_[int(hh * fr)])[0]; rowsw.append((rr.min(), rr.max()))
    bx0 = int(np.median([a for a, b in rowsw])); bx1 = int(np.median([b for a, b in rowsw]))
    out_d[n] = dict(scale=s_, ground_px=v["y1"], cx_px=v["x0"] + (bx0 + bx1) / 2.0, body_w_m=(bx1 - bx0 + 1) * s_)
v = V["top"]; s_ = L_M / (v["y1"] - v["y0"] + 1)
At = A[v["y0"]:v["y1"] + 1, v["x0"]:v["x1"] + 1]; mid = np.where(At[At.shape[0] // 2])[0]
out_d["top"] = dict(scale=s_, front_px=v["y1"], cx_px=v["x0"] + (mid.min() + mid.max()) / 2.0, body_w_m=(mid.max() - mid.min() + 1) * s_)
out_d["width_m"] = float(np.median([out_d["rear"]["body_w_m"], out_d["front"]["body_w_m"], out_d["top"]["body_w_m"]]))
json.dump(out_d, open(out, "w"), indent=1)
print("views", V); print("side scale", round(sc, 5), "m/px  height", round(H_m, 3), "width", round(out_d["width_m"], 3),
      "front/rear/top widths", [round(out_d[k]["body_w_m"], 3) for k in ("front", "rear", "top")])
print("wheels", [(round(d["x"], 3), round(d["r"], 3)) for d in out_d["wheels"]], "light", out_d["light"], "profile pts", len(prof),
      "arch pts", sum(arch))
if check:
    ci = Image.open(sheet).convert("RGBA"); bg = Image.new("RGBA", ci.size, (40, 44, 42, 255)); bg.alpha_composite(ci)
    d = ImageDraw.Draw(bg)
    pts = [(sx0 + px, sy0 + py) for px, py in poly]; d.line(pts + [pts[0]], fill=(255, 40, 60, 255), width=2)
    for wh in wheels:
        cx, cy, r_ = sx0 + wh["cx"], sy0 + wh["cy"], wh["r"]; d.ellipse([cx - r_, cy - r_, cx + r_, cy + r_], outline=(60, 220, 255, 255), width=2)
    if light: d.rectangle([sx0 + light["x0"], sy0 + light["y0"], sx0 + light["x1"], sy0 + light["y1"]], outline=(255, 200, 0, 255), width=2)
    for n in ("front", "rear", "top"):
        vv = V[n]; d.rectangle([vv["x0"], vv["y0"], vv["x1"], vv["y1"]], outline=(120, 255, 120, 255), width=1)
    bg.convert("RGB").save(check)
