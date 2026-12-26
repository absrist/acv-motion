"""Pictures for rooms_v1.py (PIL): the only photo of him on the board (a grey shape, no face), a strip of negatives (a head without features, only the moustache), typed labels.
  python -I rooms_tex_v1.py      -> tex/photo_1986.png, tex/neg_strip.png, tex/label_1986.png"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(H, "tex"); os.makedirs(T, exist_ok=True); FT = os.path.join(H, "..", "..", "..", "_kit", "look-v1", "fonts"); rn = np.random.default_rng(6)
def person(w, h, bg, skin, hair, cloth, tash, k=4, blur=0.0, dx=0.0, scale=1.0):
    """head and shoulders from the front with nothing in the face but a moustache; greys 0..255"""
    W, HH = w * k, h * k; im = Image.new("L", (W, HH), bg); d = ImageDraw.Draw(im); cx, cy, s = W * (.5 + dx), HH * .42, HH * .235 * scale
    d.polygon([(cx - s * 2.05, HH + 9), (cx - s * 1.75, cy + s * 1.72), (cx - s * .62, cy + s * 1.20), (cx + s * .62, cy + s * 1.20), (cx + s * 1.75, cy + s * 1.72), (cx + s * 2.05, HH + 9)], fill=cloth); d.rectangle((cx - s * .36, cy + s * .6, cx + s * .36, cy + s * 1.45), fill=int(skin * .9)); [d.ellipse((cx + q * s * .70 - s * .12, cy - s * .16, cx + q * s * .70 + s * .12, cy + s * .26), fill=int(skin * .92)) for q in (-1, 1)]; d.ellipse((cx - s * .80, cy - s * 1.20, cx + s * .80, cy + s * .42), fill=hair); d.ellipse((cx - s * .67, cy - s * .74, cx + s * .67, cy + s * 1.02), fill=skin)
    up, lo = [], []      # the moustache: thick in the middle, long, its ends turned up
    for i in range(41): u = i / 40 * 2 - 1; a = abs(u); x = cx + u * s * .86; y = cy + s * .36 + s * (.10 * a ** 1.2 - .42 * max(0, a - .55) ** 1.5 * 2.0); t = s * (.135 * (1 - a ** 2.2) + .018) * (1 - .35 * math.exp(-(u / .07) ** 2)); up.append((x, y - t)); lo.append((x, y + t * 1.05))
    if tash is not None: d.polygon(up + lo[::-1], fill=tash)
    im = im.filter(ImageFilter.GaussianBlur(k * (.8 + blur))).resize((w, h), Image.LANCZOS); return np.asarray(im, float)
def grain(a, s): return np.clip(a + rn.normal(0, s, a.shape), 0, 255)
# 1. the photo of 1986: soft, faded, white border
w, h = 720, 1040; p = person(w - 80, h - 80, 150, 118, 44, 92, None, blur=2.6); y, x = np.mgrid[0:h - 80, 0:w - 80]; p = p * (1 - .22 * ((x / (w - 80) - .5) ** 2 + (y / (h - 80) - .5) ** 2) * 2) * .92 + 16; a = np.full((h, w), 214.0); a[40:-40, 40:-40] = grain(p, 5); a = grain(a, 2); im = Image.fromarray(a.astype(np.uint8)).convert("RGB"); im = Image.fromarray(np.clip(np.asarray(im, float) * (1.0, .97, .89), 0, 255).astype(np.uint8)); im.save(os.path.join(T, "photo_1986.png"))
# 2. a strip of black-and-white film, 6 frames: what is seen is how much light comes through (a negative: the moustache is the brightest)
FW, FH, PW = 900, 600, 950; n = 6; W, HH = PW * n, 875; s = np.full((HH, W), 176.0)
for i in range(n):
    f = person(600, 900, 46, 92, 196, 128, 236, blur=.6, dx=(-.03, .05, 0, .02, -.05, .03)[i], scale=(1.0, 1.06, .96, 1.1, 1.0, .93)[i]); f = np.rot90(f, 1); f = np.clip((f - 20) * (1.0, .88, 1.05, .95, 1.0, .9)[i] + 20, 14, 246); s[137:137 + FH, 25 + PW * i:25 + PW * i + FW] = f
s = np.asarray(Image.fromarray(s.astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)), float); s = grain(s, 4.5); s = np.clip(s, 0, 236); hole = np.zeros((HH, W), bool); m = Image.new("L", (W, HH), 0); d = ImageDraw.Draw(m)
for k in range(int(W / 118.75)): x0 = 118.75 * k + 34; [d.rounded_rectangle((x0, yy, x0 + 49, yy + 70), 11, fill=255) for yy in (42, HH - 112)]
s = np.where(np.asarray(m.filter(ImageFilter.GaussianBlur(.7))) > 127, 255, s); Image.fromarray(s.astype(np.uint8)).save(os.path.join(T, "neg_strip.png"))
# 3. typed labels
f = ImageFont.truetype(os.path.join(FT, [q for q in os.listdir(FT) if "SpecialElite" in q or "Special" in q][0]), 150)
for nm, t in (("label_1986", "1986"),):
    im = Image.new("L", (640, 260), 206); d = ImageDraw.Draw(im); [d.text((320 + (i - 1.5) * 96, 134 + (-3, 4, -1, 3)[i]), c, font=f, fill=34, anchor="mm") for i, c in enumerate(t)]; a = grain(np.asarray(im.filter(ImageFilter.GaussianBlur(1.1)), float), 5); a = np.stack([a, a * .97, a * .87], -1); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(T, nm + ".png"))
# 4. the board: old green felt, 1 px = 1 mm. Where papers hung for years the felt kept its colour; only their pins are left
import json
def noise(h, w, cell, r=rn): a = r.random((h // cell + 3, w // cell + 3)); return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((w + 2 * cell, h + 2 * cell), Image.BICUBIC), float)[cell:cell + h, cell:cell + w] / 255
W, HH = 2700, 1150; k = 2; base = 84 + 26 * (noise(HH, W, 260) - .5) + 16 * (noise(HH, W, 60) - .5); m = Image.new("L", (W, HH), 0); d = ImageDraw.Draw(m); rr = np.random.default_rng(23); rects, pins = [], []
for x, y, w, h in ((90, 110, 210, 297), (330, 90, 210, 297), (120, 470, 297, 210), (470, 440, 210, 297), (610, 120, 148, 210), (800, 90, 210, 297), (760, 470, 210, 297), (1060, 170, 297, 420), (1040, 690, 210, 297), (1420, 110, 210, 297), (1400, 470, 210, 297), (1660, 130, 148, 210), (130, 760, 210, 297), (400, 800, 210, 148), (680, 800, 297, 210), (1320, 830, 210, 148), (1640, 430, 210, 297), (2330, 120, 210, 297), (2300, 520, 210, 297), (1880, 760, 297, 210)):
    x, y = x + int(rr.integers(-14, 15)), y + int(rr.integers(-14, 15)); a = math.radians(rr.normal(0, 1.6)); c = [(x + (px * math.cos(a) - py * math.sin(a)), y + (px * math.sin(a) + py * math.cos(a))) for px, py in ((0, 0), (w, 0), (w, h), (0, h))]; g = Image.new("L", (W, HH), 0); ImageDraw.Draw(g).polygon(c, fill=int(rr.integers(90, 190))); m = Image.fromarray(np.maximum(np.asarray(m), np.asarray(g))); cx, cy = x + w / 2, y + h / 2
    for i, (px, py) in enumerate(c):
        if i < 2 or rr.random() < .55: pins.append((float(px + (cx - px) * .06 + rr.normal(0, 3)), float(py + (cy - py) * .05 + rr.normal(0, 3)), bool(rr.random() < .26), i))
g = np.asarray(m.filter(ImageFilter.GaussianBlur(2.2)), float) / 255; f = base * (1 - .34 * g); fib = rn.normal(0, 1, (HH, W)); fib = np.asarray(Image.fromarray(np.clip(128 + 40 * fib, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)), float) - 128; f = f + fib * .55; o = Image.fromarray(np.clip(np.stack([f * .74, f * 1.0, f * .88], -1), 0, 255).astype(np.uint8)); d = ImageDraw.Draw(o)
for _ in range(420): px, py = rr.uniform(40, W - 40), rr.uniform(40, HH - 40); d.ellipse((px - 1.2, py - 1.2, px + 1.2, py + 1.2), fill=(20, 26, 23))
o.save(os.path.join(T, "board.png")); json.dump(pins, open(os.path.join(T, "board_pins.json"), "w"))
# 5. a slate and a school blackboard, both wiped with a cloth
def wiped(w, h, dark, n, seed, s=1.0):
    r = np.random.default_rng(seed); a = np.zeros((h, w)); im = Image.new("L", (w, h), 0)
    for _ in range(n):      # 1 wipe of the cloth: many thin lines beside each other, on the same arc
        g = Image.new("L", (w, h), 0); d = ImageDraw.Draw(g); cx, cy = r.uniform(-.1, 1.1) * w, r.uniform(.3, 1.6) * h; R = r.uniform(.5, 1.1) * h * s; a0 = r.uniform(190, 280); a1 = a0 + r.uniform(35, 90); W_ = r.uniform(.10, .20) * h * s; q = 0.0
        while q < W_: t = r.uniform(.0012, .006) * h; v = r.uniform(3, 15) * math.sin(math.pi * q / W_) ** .6; d.arc((cx - R - q, cy - R - q, cx + R + q, cy + R + q), a0 + r.uniform(-2, 2), a1 + r.uniform(-4, 4), fill=int(v), width=max(1, int(t))); q += t
        a = a + np.asarray(g.filter(ImageFilter.GaussianBlur(h * .0022)), float) * r.uniform(.5, 1.0)
    return np.clip(a, 0, 46) * (.75 + .5 * noise(h, w, max(4, h // 12), r)) + dark + 9 * (noise(h, w, h // 5, r) - .5)
f = grain(wiped(1100, 1500, 40, 26, 4), 2.2); Image.fromarray(np.clip(np.stack([f * .95, f * 1.0, f * 1.01], -1), 0, 255).astype(np.uint8)).save(os.path.join(T, "slate.png"))
f = grain(wiped(2400, 1100, 38, 34, 9, .8), 2.0); Image.fromarray(np.clip(np.stack([f * .86, f * 1.0, f * .94], -1), 0, 255).astype(np.uint8)).save(os.path.join(T, "blackboard.png"))
print("ok", os.listdir(T))
