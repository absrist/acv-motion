"""2 stills under each other with a small label, to choose from. python -I compare_v1.py <out.png> <A.png> "label A" <B.png> "label B\""""
import sys, os
from PIL import Image, ImageDraw, ImageFont
out, a, la, b, lb = sys.argv[1:6]; F = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "_kit", "look-v1", "fonts", "CourierPrime-Bold.ttf"), 34); im = Image.new("RGB", (1920, 1080 * 2 + 24), (0, 0, 0)); d = ImageDraw.Draw(im)
for i, (p, l) in enumerate(((a, la), (b, lb))): y = i * 1104; im.paste(Image.open(p).convert("RGB"), (0, y)); w = d.textlength(l, font=F); d.rounded_rectangle((32, y + 32, 72 + w, y + 90), 6, fill=(7, 28, 26)); d.text((52, y + 45), l, font=F, fill=(242, 240, 233))
im.save(out)
