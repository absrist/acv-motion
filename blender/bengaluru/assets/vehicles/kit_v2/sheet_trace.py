"""Trace a ChatGPT vehicle turnaround sheet (front | left side facing left | rear | top with the front down, real alpha)
into the three outlines the hull builder carves a vehicle from (Bengaluru kit v2, PC, 2027-01-02).

  python -I sheet_trace.py <sheet.png> <out.json> L W H [--check check.jpg] [--wheels N] [--keep-wheels] [--full-width] [--uniform]

L W H: the real length, width and height in metres. ChatGPT's views are not drawn to one scale (a hatch came out 25% too
tall), so each view is stretched to the real size: side to L x H, front to W x H, top to L x W. Thin parts that stick out
(antennas, mirrors) are left out of the measuring.
--uniform: keep each view's own proportions (people: a rider sheet); the side view is scaled to H tall, the others to match.
--full-width: W is measured over the whole front view, mirrors included (two-wheelers: W is mirror to mirror).
--keep-wheels: the wheels stay inside the side outline (two-wheelers); otherwise they are cut out and written as circles.
Frames: X forward, Y to the vehicle's left, Z up, metres, origin on the ground under the middle of the body.
"""
import json, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw

a_ = [a for a in sys.argv[1:] if not a.startswith("--")]
flags_with_value = {"--check", "--wheels", "--arch-max"}
a_ = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith("--") and sys.argv[i - 1] not in flags_with_value]
sheet, out = a_[0], a_[1]
L_M, W_M, H_M = (float(a_[2]), float(a_[3]), float(a_[4])) if len(a_) >= 5 else (float(a_[2]), None, None)
opt = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
check = opt("--check"); NWH = int(opt("--wheels", 2)); ARCHMAX = float(opt("--arch-max", 99))   # m: the arch cut never bigger (a bus: tyre + 0.1)
KEEPW = "--keep-wheels" in sys.argv; FULLW = "--full-width" in sys.argv; UNIFORM = "--uniform" in sys.argv or W_M is None
im = np.asarray(Image.open(sheet).convert("RGBA")); H, W = im.shape[:2]; A = im[..., 3] > 128

# ---- the four views: column runs, joined over small gaps; a run holding two views is split at its weakest column
cnt = A.sum(0); cols = cnt > 0; runs = []; x = 0
while x < W:
    if cols[x]:
        x0 = x
        while x < W and cols[x]: x += 1
        runs.append([x0, x - 1])
    else: x += 1
merged = []
for r in runs:
    if merged and r[0] - merged[-1][1] < 14: merged[-1][1] = r[1]
    else: merged.append(r)
merged = [r for r in merged if r[1] - r[0] > 40]
while len(merged) < 4:
    i = max(range(len(merged)), key=lambda k: merged[k][1] - merged[k][0]); x0, x1 = merged[i]; w_ = x1 - x0
    lo, hi = x0 + int(0.12 * w_), x0 + int(0.45 * w_)
    cut = lo + int(np.argmin(cnt[lo:hi]))
    merged[i:i + 1] = [[x0, cut - 1], [cut + 1, x1]]
assert len(merged) == 4, merged
V = {}
for n, (x0, x1) in zip(["front", "side", "rear", "top"], merged):
    rows = np.where(A[:, x0:x1 + 1].any(1))[0]; V[n] = dict(x0=int(x0), x1=int(x1), y0=int(rows[0]), y1=int(rows[-1]))


def crop(v):
    M = A[v["y0"]:v["y1"] + 1, v["x0"]:v["x1"] + 1].copy()
    n_, cc, st, _ = cv2.connectedComponentsWithStats(M.astype(np.uint8), connectivity=8)   # only the view itself, no stray bits
    if n_ > 2:
        big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); keep = np.zeros_like(M)
        for i in range(1, n_):
            if st[i, cv2.CC_STAT_AREA] > 0.02 * st[big, cv2.CC_STAT_AREA]: keep |= cc == i
        M = keep
    return M


def outline(M, eps=1.4):
    M8 = cv2.morphologyEx(M.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    cs, _ = cv2.findContours(M8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)
    return cv2.approxPolyDP(c, eps, True)[:, 0, :].astype(float)


def row_ext(M):
    e = np.zeros(M.shape[0])
    for y in range(M.shape[0]):
        r = np.where(M[y])[0]
        if len(r): e[y] = r[-1] - r[0] + 1
    return e


FULL = FULLW or UNIFORM          # two-wheelers and riders: measure the whole drawing (mirrors, helmet and all)


def body_top(M, wide):
    e = row_ext(M); t = np.where(e > (0 if FULL else 0.3 * wide))[0]
    return int(t[0]) if len(t) else 0


# ---- side view: body length and height in pixels, wheels
s = V["side"]; M = crop(s); h, w = M.shape; ground = h - 1
e = row_ext(M); band = e[int(0.35 * h):int(0.85 * h)]
len_px = float(w) if FULL else (float(band.max()) if len(band) else float(w))
ht_px = float(ground - body_top(M, len_px))
if UNIFORM:
    sx = sz = (H_M / ht_px) if H_M else L_M / w
else:
    sx, sz = L_M / len_px, H_M / ht_px
# the body's middle: the middle of its longest rows (the outline's origin)
xm = []
for y in range(int(0.35 * h), int(0.85 * h)):
    r = np.where(M[y])[0]
    if len(r) and (r[-1] - r[0] + 1) >= 0.97 * len_px: xm.append((r[0] + r[-1]) / 2.0)
cxs = float(np.median(xm)) if (xm and not FULL) else (w - 1) / 2.0
bottom = np.array([np.where(M[:, xx])[0].max() if M[:, xx].any() else -1 for xx in range(w)])
for slack in (4, 8, 12, 16, 20, 24, int(0.045 * h)):              # a wheel drawn a little above the others still counts
    touch = bottom >= h - slack
    truns = []; x = 0
    while x < w:
        if touch[x]:
            x0 = x
            while x < w and touch[x]: x += 1
            truns.append((x0, x - 1))
        else: x += 1
    truns = [r for r in truns if (r[1] - r[0]) >= 3]
    if len(truns) >= NWH: break
truns = sorted(truns, key=lambda r: r[1] - r[0], reverse=True)[:NWH]
L_real = len_px * sx
tyre_max = 1.12 * min(1.15, max(0.55, 0.08 * L_real + 0.3))
wheels = []
for (a, b) in truns:
    cx0 = (a + b) / 2.0; pts = []
    for y in range(int(bottom[int(round(cx0))]) - 1, int(h * 0.4), -1):
        row = M[y]; k = int(round(cx0))
        if not row[k]: break
        l = k
        while l > 0 and row[l - 1]: l -= 1
        r = k
        while r < w - 1 and row[r + 1]: r += 1
        if (r - l) * sx > tyre_max: break
        pts += [(l * sx, y * sz), (r * sx, y * sz)]                  # fit in metres: the view may be stretched
    if len(pts) < 8: continue
    P = np.array(pts, float); X, Y = P[:, 0], P[:, 1]
    Am = np.c_[2 * X, 2 * Y, np.ones(len(X))]; bv = X ** 2 + Y ** 2
    cxf, cyf, c3 = np.linalg.lstsq(Am, bv, rcond=None)[0]; rf = float(np.sqrt(c3 + cxf ** 2 + cyf ** 2))
    rf = min(rf, (ground * sz - cyf) + 2.0 * sz)
    wheels.append(dict(cx=float(cxf / sx), cy=float((ground * sz - rf) / sz), r=rf))   # cx, cy in px; r in metres
wheels.sort(key=lambda d: d["cx"])
Mb = M.copy()
if not KEEPW:
    for wh in wheels:
        ra_ = min(wh["r"], ARCHMAX); ax_ = (int(round((ra_ + 0.02) / sx)), int(round((ra_ + 0.02) / sz)))
        cy_ = wh["cy"] + (wh["r"] - ra_) / sz                           # a smaller arch still sits on the ground line
        cv2.ellipse(Mb.view(np.uint8), (int(round(wh["cx"])), int(round(cy_))), ax_, 0, 0, 360, 0, -1)
    Mb = cv2.morphologyEx(Mb.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
sp = outline(Mb)
H_m = ht_px * sz


def side_m(px, py): return ((cxs - px) * sx, (ground - py) * sz)


out_d = dict(sheet=sheet, img_w=W, img_h=H, length_m=L_real, height_m=H_m, views=V, keep_wheels=KEEPW, uniform=UNIFORM,
             side=dict(sx=sx, sz=sz, x0=s["x0"], y0=s["y0"], cx_px=s["x0"] + cxs, ground_px=s["y0"] + ground),
             side_poly=[side_m(px, py) for px, py in sp],
             wheels=[dict(x=side_m(wh["cx"], 0)[0], r=wh["r"]) for wh in wheels])
# ---- front and rear: width and height
for n in ("front", "rear"):
    v = V[n]; Mv = crop(v); hh, ww = Mv.shape; ev = row_ext(Mv)
    wb = float(ev.max()) if FULLW else float(ev[int(0.45 * hh):int(0.9 * hh)].max())
    hb = float(hh - 1 - body_top(Mv, wb))
    if UNIFORM: sy_, sz_ = H_m / hb, H_m / hb
    else: sy_, sz_ = W_M / wb, H_M / hb
    rows_c = [y for y in range(int(0.45 * hh), int(0.9 * hh)) if ev[y] >= 0.97 * wb] or list(range(hh))
    cxv = float(np.median([(np.where(Mv[y])[0][0] + np.where(Mv[y])[0][-1]) / 2.0 for y in rows_c if Mv[y].any()]))
    out_d[n] = dict(sy=sy_, sz=sz_, x0=v["x0"], y0=v["y0"], ground_px=v["y1"], cx_px=v["x0"] + cxv, body_w_m=wb * sy_)
    if n == "front":
        fp = outline(Mv); out_d["front_poly"] = [((px - cxv) * sy_, (hh - 1 - py) * sz_) for px, py in fp]
# ---- top: length and width
v = V["top"]; Mt = crop(v); ht, wt = Mt.shape; et = row_ext(Mt)
lt_rows = np.where(et > (0 if FULL else 0.25 * et.max()))[0]; y_top0, y_top1 = int(lt_rows[0]), int(lt_rows[-1]); lt = float(y_top1 - y_top0 + 1)
wt_b = float(et.max()) if FULLW else float(np.percentile(et[y_top0 + int(0.15 * lt):y_top0 + int(0.95 * lt)], 80))
if UNIFORM: stx = sty = L_real / lt
else: stx, sty = L_M / lt, W_M / wt_b
rows_c = [y for y in range(y_top0, y_top1 + 1) if abs(et[y] - wt_b) < 0.03 * wt_b] or list(range(y_top0, y_top1 + 1))
cxt = float(np.median([(np.where(Mt[y])[0][0] + np.where(Mt[y])[0][-1]) / 2.0 for y in rows_c if Mt[y].any()]))
tp = outline(Mt)
# the top view's front row (y_top1) lines up with the side view's front
x_front = max(p[0] for p in out_d["side_poly"])
out_d["top"] = dict(sx=stx, sy=sty, x0=v["x0"], y0=v["y0"], front_px=v["y0"] + y_top1, cx_px=v["x0"] + cxt, x_front=x_front)
out_d["top_poly"] = [(x_front - (y_top1 - py) * stx, (px - cxt) * sty) for px, py in tp]
out_d["width_m"] = float(W_M if (FULLW and W_M) else max(out_d["front"]["body_w_m"], out_d["rear"]["body_w_m"]))
json.dump(out_d, open(out, "w"), indent=1)
print("views", V)
print("scales side %.5f x %.5f, front %.5f x %.5f, top %.5f x %.5f (m/px)" % (sx, sz, out_d["front"]["sy"], out_d["front"]["sz"], stx, sty),
      "| L %.2f H %.2f W %.2f" % (L_real, H_m, out_d["width_m"]), "| wheels", [(round(d["x"], 3), round(d["r"], 3)) for d in out_d["wheels"]],
      "| points", len(sp), len(out_d["front_poly"]), len(tp))
if check:
    ci = Image.open(sheet).convert("RGBA"); bg = Image.new("RGBA", ci.size, (40, 44, 42, 255)); bg.alpha_composite(ci); d = ImageDraw.Draw(bg)
    pts = [(s["x0"] + px, s["y0"] + py) for px, py in sp]; d.line(pts + [pts[0]], fill=(255, 40, 60, 255), width=2)
    for wh in wheels:
        cx, cy = s["x0"] + wh["cx"], s["y0"] + wh["cy"]; rx, ry = wh["r"] / sx, wh["r"] / sz
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=(60, 220, 255, 255), width=2)
    for n, poly in (("front", fp), ("top", tp)):
        vv = V[n]; pts = [(vv["x0"] + px, vv["y0"] + py) for px, py in poly]; d.line(pts + [pts[0]], fill=(255, 200, 0, 255), width=2)
    bg.convert("RGB").save(check, quality=88)
