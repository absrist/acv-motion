"""the names over a figures shot, as their own layer (PC, 25 Dec 2026). python -I names_layer_v2.py <still.png> <still_where.json> <out_layer.png> <out_together.png> [teal|red]   (v2: the name box of the leader takes his colour)"""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
still, where, layer, both = sys.argv[1:5]; LEAD = {"teal": (111, 201, 187), "red": (236, 110, 92)}[(sys.argv + ["teal"])[5]]; FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "_kit", "look-v1", "fonts"); F = ImageFont.truetype(os.path.join(FD, "CourierPrime-Bold.ttf"), 27 * 2); w = json.load(open(where)); S = 2
im = Image.new("RGBA", (1920 * S, 1080 * S)); d = ImageDraw.Draw(im)
def name(x, y, t, col, up):
    """a small solid box (as on the maps) over the head, with a thin line down to it"""
    tw = sum(F.getlength(c) + 5 for c in t) - 5; x, y = x * 1920 * S, (1 - y) * 1080 * S; b = (x - tw / 2 - 24, y - up * S - 74, x + tw / 2 + 24, y - up * S); d.line((x, b[3], x, y - 6), fill=col + (200,), width=3); d.rounded_rectangle(b, 6, fill=(7, 28, 26, 235), outline=col + (150,), width=2); c = b[0] + 24
    for ch in t: d.text((c, b[1] + 14), ch, font=F, fill=col + (255,)); c += F.getlength(ch) + 5
g = lambda *n: (sum(w[k][0] for k in n) / len(n), max(w[k][1] for k in n))
name(*g("rajkumar"), "RAJKUMAR", (255, 206, 138), 46); name(*g("veerappan"), "VEERAPPAN", LEAD, 92); x, y = g("taken_1", "taken_2", "taken_3"); name(x, y, "3 MORE", (229, 227, 220), 24)
im = im.resize((1920, 1080), Image.LANCZOS); im.save(layer); a = Image.open(still).convert("RGBA"); a.alpha_composite(im); a.convert("RGB").save(both)
