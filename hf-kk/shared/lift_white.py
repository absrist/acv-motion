"""X-ray pictures: lift the off-white to pure white and blank the outer rim (PIL; the ffmpeg filter sliced the pictures into strips)"""
import sys
from PIL import Image, ImageDraw
a = Image.open(sys.argv[1]).convert("RGB")
a = a.point([min(255, round(v * 255 / 232)) for v in range(256)] * 3)
ImageDraw.Draw(a).rectangle((0, 0, a.width - 1, a.height - 1), outline="white", width=8)
a.save(sys.argv[2], quality=95, subsampling=0)
