"""The typed sheet of XII S13 (PC, 27 Dec 2026): the same page on both stacks. Real words, not letters without sense: the Indian Evidence Act, 1872, section 3 (public domain; read on indiankanoon.org/doc/1031309), on what a court calls proved, disproved and not proved. Nothing invented, no paper's name, no person, and it takes no side.  -> tex/statement_v2.png"""
import os, random, textwrap
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(H, "..", "..", "..", "_kit", "look-v1", "fonts"); W, Hh = 1600, 2234; r = random.Random(12); im = Image.new("L", (W, Hh), 255); d = ImageDraw.Draw(im)
fn = next(os.path.join(F, n) for n in os.listdir(F) if n.lower().startswith("courierprime") and "bold" not in n.lower() and "ital" not in n.lower()); ft = ImageFont.truetype(fn, 36); cw = d.textlength("n", font=ft); X = 200; NC = int((W - 2 * X) / cw); y = 250
def line(y, s, x=X):
    for i, c in enumerate(s):
        if c != " ": d.text((x + i * cw + r.uniform(-.7, .7), y + r.uniform(-.9, .9)), c, font=ft, fill=int(r.uniform(34, 80)))
for s in ("THE INDIAN EVIDENCE ACT, 1872", "3. Interpretation-clause."): line(y, s, (W - len(s) * cw) / 2); y += 66
y += 54
for p in ('"Proved".- A fact is said to be proved when, after considering the matters before it, the Court either believes it to exist, or considers its existence so probable that a prudent man ought, under the circumstances of the particular case, to act upon the supposition that it exists.',
          '"Disproved".- A fact is said to be disproved when, after considering the matters before it, the Court either believes that it does not exist, or considers its non-existence so probable that a prudent man ought, under the circumstances of the particular case, to act upon the supposition that it does not exist.',
          '"Not proved".- A fact is said not to be proved when it is neither proved nor disproved.'):
    for s in textwrap.wrap(p, NC, initial_indent="    ", break_on_hyphens=False): line(y, s); y += 62
    y += 46
im = im.filter(ImageFilter.GaussianBlur(1.1)); a = np.asarray(im, float); a = 255 - (255 - a) * 1.10
q = np.random.default_rng(3); g = np.asarray(Image.fromarray((q.random((Hh // 8, W // 8)) * 255).astype(np.uint8)).resize((W, Hh), 3), float) / 255; a = np.clip(a * (.985 + .015 * g), 0, 255)
Image.fromarray(a.astype(np.uint8)).convert("RGB").save(os.path.join(H, "tex", "statement_v2.png")); print("ok", y, NC)
