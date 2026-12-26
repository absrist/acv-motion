"""A typed sheet nobody can read (PC, 27 Dec 2026): the lines have the rhythm of typing, the letters are only marks. Used on both stacks of XII S13, the same picture for both sides.  -> tex/statement.png"""
import os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(H, "..", "..", "..", "_kit", "look-v1", "fonts"); W, Hh = 1600, 2234; r = random.Random(12); im = Image.new("L", (W, Hh), 255); d = ImageDraw.Draw(im)
fn = next(os.path.join(F, n) for n in os.listdir(F) if n.lower().startswith("courierprime") and "bold" not in n.lower() and "ital" not in n.lower()); ft = ImageFont.truetype(fn, 34); cw = d.textlength("n", font=ft); y = 250
def line(y, chars, x=210):
    k = 0
    while k < chars:
        n = min(chars - k, r.choice((2, 3, 3, 4, 5, 5, 6, 7, 8, 9)))
        for i in range(n): d.text((x + (k + i) * cw + r.uniform(-.7, .7), y + r.uniform(-.9, .9)), r.choice("aeoncsurmwx" if r.random() < .72 else "hldtbkpgy"), font=ft, fill=int(r.uniform(38, 88)))
        k += n + 1
line(y, 18, 210 + 19 * cw); y += 120
for p in range(5):
    n = r.choice((3, 4, 5, 6))
    for i in range(n): line(y, 57 if i < n - 1 else r.randint(14, 44), 210 + (4 * cw if i == 0 else 0)); y += 56
    y += 40
im = im.filter(ImageFilter.GaussianBlur(2.6)); a = np.asarray(im, float); a = 255 - (255 - a) * 1.15      # the marks run into each other: typing, not words
q = np.random.default_rng(3); g = np.asarray(Image.fromarray((q.random((Hh // 8, W // 8)) * 255).astype(np.uint8)).resize((W, Hh), 3), float) / 255; a = np.clip(a * (.985 + .015 * g), 0, 255)
os.makedirs(os.path.join(H, "tex"), exist_ok=True); Image.fromarray(a.astype(np.uint8)).convert("RGB").save(os.path.join(H, "tex", "statement.png")); print("ok", y)
