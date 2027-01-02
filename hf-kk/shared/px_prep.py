"""photos for the 1995 look: <name>.jpg (sharp) + lo_<name>.png (16 fixed colours, dithered, 1/10 size). python px_prep.py <in folder> <out folder> [crop right share]"""
import sys, os, glob
from PIL import Image
s, o = sys.argv[1:3]; c = float(sys.argv[3]) if len(sys.argv) > 3 else 0
P = [0,0,0, 128,0,0, 0,128,0, 128,128,0, 0,0,128, 128,0,128, 0,128,128, 192,192,192, 128,128,128, 255,0,0, 0,255,0, 255,255,0, 0,0,255, 255,0,255, 0,255,255, 255,255,255, 210,150,110, 150,95,60, 90,55,35, 120,160,210]
pal = Image.new("P", (1, 1)); pal.putpalette(P + [0] * (768 - len(P)))
for f in sorted(glob.glob(os.path.join(s, "*.png")) + glob.glob(os.path.join(s, "*.jpg"))):
    n = os.path.splitext(os.path.basename(f))[0]; im = Image.open(f).convert("RGB"); im = im.crop((0, 0, round(im.width * (1 - c)), im.height)); im.thumbnail((1920, 1920), Image.LANCZOS); im.save(os.path.join(o, n + ".jpg"), quality=92)
    im.resize((192, round(192 * im.height / im.width)), Image.BOX).quantize(palette=pal, dither=Image.Dither.FLOYDSTEINBERG).convert("RGB").save(os.path.join(o, f"lo_{n}.png")); print(n, im.size, end=" | ")
