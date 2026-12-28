"""shots_with_words.py <timeline name> <film.mp4> OUTFOLDER [CH,CH,...]      every shot of the film: 1 picture (its middle) and all the words spoken over it, 20 on a sheet, numbered as in the cut list
For the question "does the picture say something its words don't?" (29 Dec 2026: a clean mark in the dust said the cassette had been in the court; the voice said it never got there). Give the sheets to a fresh helper."""
import cv2, csv, os, re, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ThreadPoolExecutor
T, FILM, OUT = sys.argv[1:4]; ONLY = sys.argv[4].split(",") if len(sys.argv) > 4 else None; F = "S:/ACViO/Veerappan - The Man The Forest Hid/08 Premiere Pro/Project Files/"; os.makedirs(OUT, exist_ok=True)
sec = lambda t: sum(float(x) * m for x, m in zip(reversed(t.replace(",", ".").split(":")), (1, 60, 3600)))
srt = [(sec(b.group(1)), sec(b.group(2)), " ".join(b.group(3).split())) for b in re.finditer(r"([\d:,]+) --> ([\d:,]+)\s*\n(.*?)(?:\n\s*\n|\Z)", open(F + T + ".srt", encoding="utf-8-sig").read().replace("\r\n", "\n"), re.S)]
C = [(i + 1, sec(r["from"]), float(r["seconds"]), r["chapter"], r["file"].rsplit("/", 1)[-1]) for i, r in enumerate(csv.DictReader(open(F + T + "_cut-list.csv", encoding="utf-8-sig")))]; C = [c for c in C if not ONLY or c[3] in ONLY]
f1, f2 = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 19), ImageFont.truetype("C:/Windows/Fonts/seguisb.ttf", 20); W, H, TX = 470, 264, 104
def wrap(d, t, w):
    o = [""]
    for x in t.split(): o[-1:] = [(o[-1] + " " + x).strip()] if d.textlength((o[-1] + " " + x).strip(), font=f1) <= w else [o[-1], x]
    return o
def cell(c):
    n, a, L, ch, name = c; v = cv2.VideoCapture(FILM); fps = v.get(5); v.set(1, int((a + L * .55) * fps)); ok, f = v.read(); f = f if ok else np.zeros((720, 1280, 3), np.uint8); h, w = f.shape[:2]; f = f[:int(h * .8125 + .5), int(w * .09375):int(w * .90625)] if abs(w / h - 16 / 9) < .01 else f
    im = Image.new("RGB", (W + 10, H + TX + 8), (24, 28, 27)); im.paste(Image.fromarray(cv2.cvtColor(cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)), (5, 0)); d = ImageDraw.Draw(im); d.rectangle((5, 0, 5 + 14 + d.textlength(str(n), font=f2), 26), fill=(0, 0, 0)); d.text((11, 0), str(n), font=f2, fill=(255, 214, 154))
    t = " ".join(s[2] for s in srt if min(s[1], a + L) - max(s[0], a) >= .4 * (s[1] - s[0])); q = wrap(d, t or "(nobody speaks)", W - 6)
    for k, l in enumerate(q[:4]): d.text((8, H + 3 + k * 24), l + (" ..." if k == 3 and len(q) > 4 else ""), font=f1, fill=(235, 235, 228))
    return np.asarray(im)
with ThreadPoolExecutor(6) as e: R = list(e.map(cell, C))
for s in range(0, len(R), 20):
    q = R[s:s + 20]; q += [np.zeros_like(R[0])] * (-len(q) % 4); Image.fromarray(np.vstack([np.hstack(q[i:i + 4]) for i in range(0, len(q), 4)])).save(os.path.join(OUT, "shots_%02d.jpg" % (s // 20 + 1)), quality=88)
print(len(R), "shots,", (len(R) + 19) // 20, "sheets; numbers", C[0][0], "to", C[-1][0])
