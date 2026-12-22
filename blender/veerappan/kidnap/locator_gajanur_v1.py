"""Cold open, scene 2: the small locator, Dodda Gajanur and the Karnataka border (2026-12-22, Mac). STILL for the user's yes.
Land: region_grid.npz (35 m heights), forest, water, roads; towns lit from land_v2's real houses. New map look (22 Dec): plain border,
lit towns, gloss 0.48, names in boxes, red dot. Border: TRACED FROM GOOGLE MAPS (terrain view, captures g13a/g13b in
01 Research/Images/Google Maps checks 2026-12-22): OSM's line is up to a few hundred metres off, and Google decides.
Google's scale in the captures is 6900 px a degree (fitted on Talavadi and the old house), not the zoom number's 5825.
  uv run --with numpy --with pillow --with opencv-python-headless python -I locator_gajanur_v1.py <out folder> <plate frame.png> [<layer.mov>]     with a third name: only the transparent layer
Measured on Google's line: the old house is 3.1 km from the nearest border in a straight line, so card and script say "about 3 km" (user, 22 Dec; Frontline wrote 4 km).
"""
import json, math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(HERE, "..", "..", "..", "_kit"); sys.path.insert(0, KIT)
FONTS = os.path.join(HERE, "..", "..", "..", "acv-remotion", "public", "veer", "fonts")
OUT, PLATE = sys.argv[1], sys.argv[2]
HOUSE = (76.99564, 11.76402)
# ---- Google's border: points in the 4x crops of the two captures -> capture px -> lon, lat
A = [(0,652),(110,663),(240,640),(350,637),(380,665),(480,703),(590,752),(680,773),(750,747),(850,668),(945,655),(1015,683),(1060,775),(1110,880),(1165,965),(1280,1040),(1395,1083),(1465,1005),(1485,930),(1480,870),(1530,810),(1545,720),(1640,660),(1690,580),(1705,520),(1690,480),(1740,430),(1775,375),(1735,330),(1745,270),(1755,190),(1735,105),(1800,95),(1900,110),(1980,135)]
B = [(160,178),(290,125),(390,92),(520,64),(530,150),(560,215),(640,226),(690,195),(780,245),(930,325),(985,345),(1005,410),(1100,475),(1065,590),(1130,640),(1225,650),(1180,790),(1150,930),(1100,1010),(1040,1060),(960,1185),(1130,1318),(1170,1220),(1230,1080),(1290,990),(1340,980),(1385,900),(1395,850),(1550,768),(1650,782),(1750,785),(1890,745)]
C = [(950,180),(1020,240),(1060,330),(1065,378),(1040,400),(1010,480),(930,500),(845,555),(810,630),(800,680),(740,695),(740,790),(780,840),(860,940),(930,1025),(1090,1210),(1240,1380),(1435,1560)]
CAP = [(85 + x / 4, 240 + y / 4) for x, y in A] + [(600 + x / 4, 230 + y / 4) for x, y in B] + [(851 + x / 4, 380 + y / 4) for x, y in C]
PXD = 6900.0
m = lambda la: math.degrees(math.asinh(math.tan(math.radians(la))))
inv = lambda y: math.degrees(math.atan(math.sinh(math.radians(y))))
BORDER = [(76.995 + (x - 605.5) / PXD, inv(m(11.785) - (y - 454) / PXD)) for x, y in CAP]

g = np.load(os.path.join(HERE, "data", "region_grid.npz")); V = json.load(open(os.path.join(HERE, "data", "region_vectors.json"))); G = V["grid"]
L = np.load(os.path.join(HERE, "data", "land_v2.npz"))
xy = lambda p: ((p[0] - G["clon"]) * G["mx"], (p[1] - G["clat"]) * G["my"])
hx, hy = xy(HOUSE); bxy = [xy(p) for p in BORDER]
near = min(math.dist((hx, hy), (a[0] + (b[0] - a[0]) * t / 50, a[1] + (b[1] - a[1]) * t / 50)) for a, b in zip(bxy, bxy[1:]) for t in range(51)); print("house to border %.2f km" % (near / 1000))

W, H = 600, 372; SS = 4; KM = 15.0                                   # on-screen size of the locator, supersampling, width in km
w, h = W * SS, H * SS; mpp = KM * 1000 / w; cx, cy = hx + 900, hy + 1150   # the house sits left of the middle and low: the border is north
P = lambda p: ((p[0] - cx) / mpp + w / 2, h / 2 - (p[1] - cy) / mpp)
north_up = lambda a: a                                              # row 0 = ? found below from the heights
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); X = cx + (xx - w / 2) * mpp; Y = cy - (yy - h / 2) * mpp
col = (X + G["w"] / 2) / G["step"]
def row(flip): return (G["h"] / 2 - Y) / G["step"] if flip else (Y + G["h"] / 2) / G["step"]
def samp(a, flip, interp=cv2.INTER_CUBIC): return cv2.remap(a.astype(np.float32), col, row(flip).astype(np.float32), interp)
# which way up: the water mask must hold the Suvarnavathy reservoir (Google: 11.822, 77.03)
rx, ry = xy((77.033, 11.8245)); ci = int((rx + G["w"] / 2) / G["step"])
box = lambda flip: g["water"][(lambda r: slice(r - 12, r + 12))(int(((G["h"] / 2 - ry) if flip else (ry + G["h"] / 2)) / G["step"])), ci - 20:ci + 20].mean()
FLIP = box(True) > box(False); print("reservoir water", box(True), box(False), "flip", FLIP)
z = cv2.GaussianBlur(samp(g["height"], FLIP), (0, 0), 6)
field = np.clip(cv2.GaussianBlur(samp(g["field"], FLIP, cv2.INTER_LINEAR), (0, 0), 7), 0, 1)
WB = cv2.morphologyEx(g["water"], cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))   # lakes only, the rivers are drawn as lines
water = cv2.GaussianBlur(samp(WB, FLIP, cv2.INTER_LINEAR), (0, 0), 3)
ex = 2.6; dzx = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3) / 8 / mpp * ex; dzy = cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3) / 8 / mpp * ex
n = np.dstack([-dzx, -dzy, np.ones_like(z)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
sun = np.array([-.55, -.60, .58]); sun /= np.linalg.norm(sun); sh = (n @ sun) / sun[2]
rng = np.random.default_rng(4); tex = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.8) * 3.0
land = np.array([26, 35, 33], np.float32); forest = np.array([21, 47, 41], np.float32)
img = (forest + (land - forest) * field[..., None]) * np.clip(1 + (sh - 1) * .95, .35, 2.1)[..., None] + (tex * (1.5 + 2.0 * (1 - field)))[..., None]
sheen = np.clip((sh - 1.12) / .55, 0, 1) ** 1.5 * (1 - field * .7)                                                           # moonlit gloss on ridges, never on flat land
img += 0.48 * sheen[..., None] * np.array([96, 128, 122], np.float32)
wm = np.clip((water - .35) / .3, 0, 1)[..., None]; img = img * (1 - wm) + np.array([52, 98, 136], np.float32) * wm
im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
ov = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
for i, r in enumerate(V["rivers"]):
    if i == 3: continue                                             # the south-west branch: OSM has it, Google's map doesn't
    q = [P(p) for p in r["pts"]]
    for a, b in zip(q, q[1:]):
        fade = min(1, max(0, (h * .89 - a[1]) / (h * .18))) if i == 2 else 1   # Google's line runs out south of the village: fade it
        d.line([a, b], fill=(58, 104, 142, int(225 * fade)), width=8)
for r in V["roads"]: d.line([P(p) for p in r["pts"]], fill=(150, 156, 150, 60 if r["cls"] == "tertiary" else 95), width=4 if r["cls"] == "tertiary" else 6, joint="curve")
d.line([P(p) for p in bxy], fill=(216, 215, 209, 205), width=7, joint="curve")
im = Image.alpha_composite(im, ov).convert("RGB")
# towns: a lamp on a share of the real houses, warm white with the soft bloom
hs = L["houses"]; e = np.zeros((h, w), np.float32); r2 = np.random.default_rng(9); k = 0
vil = r2.normal(0, 1, (150, 2)) * (170, 130) + (hx, hy)             # Dodda Gajanur has no houses in the data; Google shows the village about 350 m around the old house
for x, y in np.vstack([hs[:, :2], vil]):
    if r2.random() > .32: continue
    u, v = P((x, y)); u, v = int(u), int(v)
    if 0 <= u < w and 0 <= v < h: e[v, u] += r2.uniform(.4, 1); k += 1
print("lamps", k); s = SS / 4
f = np.asarray(im).astype(np.float32) / 255
for sig, gain, c in ((1.9 * s, 11, (1, .90, .70)), (7 * s, 26, (1, .72, .38)), (26 * s, 60, (1, .58, .22))):
    lay = 1 - np.exp(-cv2.GaussianBlur(e, (0, 0), sig) * gain * (1 if sig < 3 else .55)); f = 1 - (1 - f) * (1 - (lay * (1 if sig < 3 else .42 if sig < 10 else .20))[..., None] * np.array(c, np.float32))
vg = np.clip(1 - .42 * (((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) ** 1.4 / 2, 0, 1); f *= vg[..., None]
MAP = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8))
# ---- the red dot and the boxed names, in screen px * k
SE = lambda px: ImageFont.truetype(os.path.join(FONTS, "SpecialElite-Regular.ttf"), px); CP = lambda px: ImageFont.truetype(os.path.join(FONTS, "CourierPrime-Bold.ttf"), px)
def dot(im, x, y, q):
    a = np.asarray(im).astype(np.float32) / 255; Y_, X_ = np.mgrid[0:im.height, 0:im.width]; r = np.hypot(X_ - x, Y_ - y) / q
    ring = lambda R, t: np.clip(1 - np.abs(r - R) / t, 0, 1)
    for m_, c in ((np.exp(-(r / 13) ** 2) * .55, (1, .12, .06)), (ring(19, 1.3) * .45, (1, .23, .16)), (ring(12, 1.3) * .8, (1, .23, .16)), (np.clip(6.2 - r, 0, 1), (.95, .16, .10)), (np.clip(1 - r / 4.2, 0, 1) ** .7, (1, .96, .92))): a = a * (1 - m_[..., None]) + np.array(c) * m_[..., None]
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
def box_(im, x, y, title, sub=None, q=1, size=20, anchor="lt"):
    ft, fs = SE(int(size * q)), CP(int(size * .66 * q)); dd = ImageDraw.Draw(im, "RGBA"); tr = 1.3 * q
    tw = dd.textlength(title, font=ft); sw = sum(dd.textlength(c, font=fs) + tr for c in sub) if sub else 0
    bw, bh = max(tw, sw) + 20 * q, (size * 1.0 + 11) * q + ((size * .66 + 7) * q if sub else 0)
    if anchor == "ct": x -= bw / 2
    if anchor == "rt": x -= bw
    dd.rounded_rectangle((x, y, x + bw, y + bh), 3 * q, fill=(17, 25, 23, 226), outline=(242, 240, 233, 90 if not sub else 107), width=max(1, int(1.3 * q)))
    dd.text((x + 10 * q, y + 7 * q), title, font=ft, fill=(242, 240, 233) if sub else (216, 215, 209))
    if sub:
        cxx = x + 10 * q
        for c in sub: dd.text((cxx, y + (size + 12) * q), c, font=fs, fill=(176, 178, 172)); cxx += dd.textlength(c, font=fs) + tr
    return bw, bh
def finish(W2, H2, q):
    im = MAP.resize((W2, H2), Image.LANCZOS); kx = W2 / w; u, v = P((hx, hy)); u, v = u * kx, v * kx
    im = dot(im, u, v, q); dd = ImageDraw.Draw(im, "RGBA")
    dd.line([(u, v + 9 * q), (u, v + 44 * q), (u + 26 * q, v + 44 * q)], fill=(242, 240, 233, 140), width=max(1, int(1.2 * q)))
    box_(im, u + 26 * q, v + 20 * q, "Dodda Gajanur", "ABOUT 3 KM FROM THE BORDER", q, 22)
    box_(im, W2 * .16, H2 * .10, "Karnataka", None, q, 17, "ct"); box_(im, W2 * .16, H2 * .80, "Tamil Nadu", None, q, 17, "ct")
    return im
big = finish(1920, 1190, 2.2); big.save(os.path.join(OUT, "INTRO_S02_locator_map_enlarged_v1.png"))
sm = finish(W * 2, H * 2, 2).resize((W, H), Image.LANCZOS)
x0, y0 = 70, 1080 - 66 - H
if len(sys.argv) > 3:                                                # the layer: the same map on transparent, 40 s like the plate, in at 6.8 s, out at 16 s (user approved the still, 22 Dec)
    import subprocess
    ly = Image.new("L", (1920, 1080), 0); ImageDraw.Draw(ly).rounded_rectangle((x0 - 2, y0 + 4, x0 + W + 2, y0 + H + 8), 6, fill=150)
    lay = Image.new("RGBA", (1920, 1080), (4, 8, 8, 0)); lay.putalpha(Image.fromarray(cv2.GaussianBlur(np.asarray(ly), (0, 0), 12)))
    mk = Image.new("L", (W * 4, H * 4), 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, W * 4 - 1, H * 4 - 1), 16, fill=255)
    top = Image.new("RGBA", (1920, 1080), (4, 8, 8, 0)); m2 = sm.convert("RGBA"); m2.putalpha(mk.resize((W, H), Image.LANCZOS)); top.paste(m2, (x0, y0))
    edge = Image.new("RGBA", (1920, 1080), (242, 240, 233, 0)); ImageDraw.Draw(edge).rounded_rectangle((x0, y0, x0 + W - 1, y0 + H - 1), 4, outline=(242, 240, 233, 120), width=2)
    png = os.path.join(OUT, "INTRO_S02_locator_layer_v1.png"); Image.alpha_composite(Image.alpha_composite(lay, top), edge).save(png)
    subprocess.run(["ffmpeg", "-v", "error", "-n", "-loop", "1", "-framerate", "24", "-i", png, "-vf",
                    "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuva444p10le,fade=in:st=6.8:d=0.5:alpha=1,fade=out:st=16:d=0.5:alpha=1,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709",
                    "-frames:v", "960", "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-alpha_bits", "8", "-qscale:v", "6", "-vendor", "apl0",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", sys.argv[3]], check=True); print("layer saved"); sys.exit()
fr = Image.open(PLATE).convert("RGB")
shd = Image.new("L", fr.size, 0); ImageDraw.Draw(shd).rounded_rectangle((x0 - 2, y0 + 4, x0 + W + 2, y0 + H + 8), 6, fill=150)
fr = Image.composite(Image.new("RGB", fr.size, (4, 8, 8)), fr, Image.fromarray(cv2.GaussianBlur(np.asarray(shd), (0, 0), 12)))
mask = Image.new("L", (W * 4, H * 4), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, W * 4 - 1, H * 4 - 1), 16, fill=255); fr.paste(sm, (x0, y0), mask.resize((W, H), Image.LANCZOS))
ImageDraw.Draw(fr, "RGBA").rounded_rectangle((x0, y0, x0 + W - 1, y0 + H - 1), 4, outline=(242, 240, 233, 120), width=2)
fr.save(os.path.join(OUT, "INTRO_S02_locator_still_v1.png")); print("saved")
