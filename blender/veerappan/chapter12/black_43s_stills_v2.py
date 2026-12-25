"""Chapter XII, S08: the 2 ways for the 43 seconds of black, as stills with their words (Mac, 25 Dec 2026). Same words, same places in both.
  python -I black_43s_stills_v2.py <van lights on.png> <van lights out.png> <out folder>"""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ON, OFF, O = sys.argv[1:4]; FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "_kit", "look-v1", "fonts"); font = lambda n, s: ImageFont.truetype(os.path.join(FD, n), s); CB, SE = "CourierPrime-Bold.ttf", "SpecialElite-Regular.ttf"
def text(im, cx, y, t, f, col, space=0.0, glow=False, alpha=1.0):
    w = [f.getlength(c) + space for c in t]; x = cx - (sum(w) - space) / 2; m = Image.new("L", im.size); d = ImageDraw.Draw(m)
    for c, k in zip(t, w): d.text((x, y), c, font=f, fill=255); x += k
    a = np.asarray(im, np.float32); q = np.asarray(m, np.float32)[..., None] / 255 * alpha
    if glow:
        rn = np.random.default_rng(1).random(q.shape); g = np.asarray(m.filter(ImageFilter.GaussianBlur(7)), np.float32)[..., None] / 255; a = np.clip(a + g * np.array([246, 140, 40]) * (.55 + .5 * rn), 0, 255)
    else: g = np.asarray(m.filter(ImageFilter.GaussianBlur(10)), np.float32)[..., None] / 255; a = a * (1 - .55 * g)
    return Image.fromarray(np.clip(a * (1 - q) + np.array(col, np.float32) * q, 0, 255).astype(np.uint8))
clock = lambda im, t: text(im, 960, 178, t, font(CB, 78), (255, 206, 138), 8, True)
def two(im):
    for cx, k, v in ((500, "THE POLICE CHIEF", "The gang fired first."), (1420, "THE OFFICER IN THE VAN", "The grenade came first.")): im = text(text(im, cx, 800, k, font(CB, 27), (165, 170, 163), 4), cx, 846, v, font(SE, 50), (242, 240, 233))
    return im
bl = Image.new("RGB", (1920, 1080)); on, off = (Image.open(p).convert("RGB") for p in (ON, OFF)); P = {"1_van-from-far_10-50": clock(on, "10.50 PM"), "2_black_clock-runs": clock(bl, "10.57 PM"), "3A_black_2-lines": two(clock(bl, "11.10 PM")), "3B_van-lights-out_2-lines": two(clock(off, "11.10 PM"))}
for n, im in P.items(): im.save(f"{O}/CH12_S08_{n}_v2.png")
s = Image.new("RGB", (1940, 1240), (18, 22, 22)); d = ImageDraw.Draw(s); f = font(CB, 26); lab = ("1. BOTH WAYS: until \"the men in the van fired\"", "2. BOTH WAYS: 2:37, the lights go out, the clock runs", "3. WAY A: it stays black until 3:20", "3. WAY B: it opens at 2:59 on the van, its lights out")
for i, (im, t) in enumerate(zip(P.values(), lab)): x, y = 10 + (i % 2) * 970, 50 + (i // 2) * 610; s.paste(im.resize((950, 534), Image.LANCZOS), (x, y)); d.text((x, y - 36), t, font=f, fill=(216, 215, 209))
s.save(f"{O}/CH12_S08_43-seconds_2-ways_sheet_v2.jpg", quality=92)
