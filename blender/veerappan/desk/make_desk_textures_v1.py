"""Printed things for the desk in lamplight (PC, 26 Dec 2026): 4 typed slips, the form with NO, the list of May 2000, a plain magazine cover, a receipt page, 2 notes.
Nothing here copies a real paper: no name, no number, no emblem, no portrait. Unreadable lines are made of random letters and then blurred.   python -I make_desk_textures_v1.py"""
import os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "tex"); FN = os.path.join(HERE, "..", "..", "..", "_kit", "look-v1", "fonts"); rs = random.Random(5); fs = os.listdir(FN)
pick = lambda *k: os.path.join(FN, next(f for f in fs if all(x.lower() in f.lower() for x in k)))
TYPE = pick("elite") if any("elite" in f.lower() for f in fs) else pick("courier"); F = lambda s: ImageFont.truetype(TYPE, s); INK = (38, 38, 36)
def paper(w, h, base=(226, 221, 208), v=7, seed=1):
    r = np.random.default_rng(seed); a = np.zeros((h, w), np.float32)
    for k in (3, 9, 40, 160): a += np.asarray(Image.fromarray(r.normal(0, 1, (max(2, h // k), max(2, w // k))).astype(np.float32)).resize((w, h), Image.BICUBIC)) * (1 if k < 20 else .8)
    e = np.minimum(np.minimum(np.arange(w)[None], w - 1 - np.arange(w)[None]) / w, np.minimum(np.arange(h)[:, None], h - 1 - np.arange(h)[:, None]) / h); a = a * v * .45 - 16 * np.exp(-e / .035); return Image.fromarray(np.clip(np.array(base, np.float32)[None, None] + a[..., None], 0, 255).astype(np.uint8))
def typed(im, xy, s, size, ink=INK, sp=1.5, alpha=235):      # every letter a little off its line and a little lighter or darker, like a typewriter's
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x, y = xy; f = F(size)
    for ch in s: d.text((x + rs.uniform(-.7, .7), y + rs.uniform(-1.6, 1.6)), ch, font=f, fill=(*ink, int(alpha * rs.uniform(.78, 1)))); x += f.getlength(ch) + sp
    im.paste(lay, (0, 0), lay); return x
wid = lambda s, size, sp=1.5: sum(F(size).getlength(c) + sp for c in s)
for i, s in enumerate(("16 CRORE RUPEES", "40 CRORE RUPEES", "30 CRORE RUPEES", "20 CRORE RUPEES")):
    im = paper(1500, 460, seed=20 + i); typed(im, ((1500 - wid(s, 128, 3)) / 2, 165), s, 128, sp=3); im.save(os.path.join(OUT, f"slip_{i}.png"))
junk = lambda n: "".join(rs.choice("aeiounrstlmdkgh") for _ in range(n))
im = paper(1500, 2120, seed=31); bl = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(bl)      # the form: 9 questions nobody can read, 9 times the same answer
for q in range(9):
    y = 190 + q * 205; d.text((110, y), " ".join(junk(rs.randint(3, 9)) for _ in range(5)), font=F(44), fill=(*INK, 190)); d.text((110, y + 58), " ".join(junk(rs.randint(3, 8)) for _ in range(rs.randint(2, 4))), font=F(44), fill=(*INK, 190))
bl = bl.filter(ImageFilter.GaussianBlur(9)); im.paste(bl, (0, 0), bl); dr = ImageDraw.Draw(im)
for q in range(9): y = 190 + q * 205; dr.line((1130, y + 92, 1400, y + 92), fill=(120, 118, 110), width=3); typed(im, (1190 + rs.uniform(-8, 8), y + 4), "NO", 96, sp=6)
im.save(os.path.join(OUT, "form_no.png"))
rows = ["RAJKUMAR, GAJANUR", None, "H. NAGAPPA, KAMAGERE"] + [None] * 7; base = paper(1500, 2120, seed=41); jk = [junk(rs.randint(7, 11)).upper() + ", " + junk(rs.randint(6, 10)).upper() for _ in rows]      # the list of May 2000: he stands 1st, H. Nagappa 3rd (Rediff, 3 Aug 2000)
for st in range(3):
    im = base.copy(); soft = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(soft); d.text((130, 150), junk(9).upper() + "  " + junk(6).upper(), font=F(66), fill=(*INK, 200)); sharp = []; rs.seed(77)
    for i, s in enumerate(rows):
        y = 420 + i * 158; on = s and ((i == 0 and st >= 1) or (i == 2 and st >= 2))
        if on: sharp.append((y, s))
        else: d.text((130, y), f"{i + 1}.  " + (s or jk[i]), font=F(82), fill=(*INK, 225))
    soft = soft.filter(ImageFilter.GaussianBlur(17)); im.paste(soft, (0, 0), soft)
    for y, s in sharp: typed(im, (130, y), f"{1 if y == 420 else 3}.  " + s, 82)
    im.save(os.path.join(OUT, f"list_{st}.png"))
for k in range(3):      # a plain weekly of the 1990s: a dark picture block, 1 pale band, grey lines: no title, no face
    im = paper(1080, 1440, ((150, 150, 144), (176, 172, 160), (128, 134, 130))[k], seed=50 + k); d = ImageDraw.Draw(im); g = ((66, 70, 68), (84, 82, 76), (56, 62, 60))[k]; d.rectangle((70, 330, 1010, 1180), fill=g); d.rectangle((70, 90, 1010, 270), fill=(205, 200, 186)); a = np.asarray(im).copy(); a[330:1180, 70:1010] = np.clip(a[330:1180, 70:1010] + np.linspace(26, -14, 850)[:, None, None], 0, 255); im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    for j in range(3): d.rectangle((70, 1230 + j * 46, 70 + (820, 640, 720)[(j + k) % 3], 1250 + j * 46), fill=(88, 90, 86))
    im.save(os.path.join(OUT, f"cover_{k}.png"))
im = paper(1500, 1000, seed=61); d = ImageDraw.Draw(im)      # a page of a receipt book, blank
for y in range(250, 900, 92): d.line((100, y, 1400, y), fill=(150, 150, 140), width=3)
d.rectangle((90, 80, 1410, 930), outline=(130, 130, 122), width=4); d.line((1080, 158, 1080, 930), fill=(140, 140, 130), width=3); d.line((90, 158, 1410, 158), fill=(140, 140, 130), width=3); im.save(os.path.join(OUT, "receipt.png"))
for n, c in (("100", (150, 156, 158)), ("50", (168, 158, 146))):      # money as an idea: a big number and a fine frame, nothing of a real note
    im = paper(1500, 700, c, seed=70 + len(n)); d = ImageDraw.Draw(im); k = tuple(int(v * .62) for v in c); d.rectangle((50, 50, 1450, 650), outline=k, width=9); d.rectangle((78, 78, 1422, 622), outline=k, width=3)
    for r in range(60, 230, 14): d.ellipse((750 - r * 1.5, 350 - r, 750 + r * 1.5, 350 + r), outline=k, width=2)
    f = F(170); d.text((120, 110), n, font=f, fill=k); d.text((1400 - f.getlength(n), 430), n, font=f, fill=k); im.save(os.path.join(OUT, f"note_{n}.png"))
print(sorted(os.listdir(OUT)))
