"""Pixel icons for the 1995 computer look, drawn by us on a 32x32 grid (no real system's icons)."""
import os, sys
from PIL import Image, ImageDraw
def ic(f):
    im = Image.new("RGBA", (32, 32)); d = ImageDraw.Draw(im); d.fontmode = "1"; f(d, im); return im
K = (0, 0, 0, 255); W = (255, 255, 255, 255); G = (192, 192, 192, 255); D = (128, 128, 128, 255); B = (0, 0, 168, 255); R = (208, 0, 0, 255); Y = (255, 222, 0, 255); N = (0, 128, 0, 255); T = (0, 128, 128, 255); O = (214, 130, 40, 255)
def computer(d, im):
    d.rectangle([5, 3, 25, 19], fill=G, outline=K); d.line([6, 4, 24, 4], fill=W); d.line([6, 4, 6, 18], fill=W); d.rectangle([8, 6, 22, 16], fill=B, outline=D); d.line([10, 8, 13, 8], fill=W); d.rectangle([11, 20, 19, 21], fill=D); d.rectangle([2, 22, 28, 29], fill=G, outline=K); d.line([3, 23, 27, 23], fill=W); d.rectangle([20, 25, 25, 26], fill=D); d.point([5, 26], fill=N)
def warn(d, im):
    d.polygon([(15, 2), (16, 2), (30, 28), (1, 28)], fill=Y, outline=K); d.line([1, 29, 30, 29], fill=K); d.rectangle([14, 10, 17, 19], fill=K); d.rectangle([14, 22, 17, 25], fill=K)
def err(d, im):
    d.ellipse([2, 2, 29, 29], fill=R, outline=K)
    for o in (-1, 0, 1): d.line([10 + o, 10, 21 + o, 21], fill=W); d.line([21 + o, 10, 10 + o, 21], fill=W)
def info(d, im):
    d.ellipse([2, 1, 29, 25], fill=W, outline=K); d.polygon([(16, 24), (24, 30), (22, 22)], fill=W); d.line([16, 25, 24, 30], fill=K); d.line([24, 30, 22, 23], fill=K); d.rectangle([14, 5, 17, 8], fill=B); d.rectangle([14, 11, 17, 20], fill=B); d.line([12, 11, 17, 11], fill=B); d.line([12, 20, 19, 20], fill=B)
def ques(d, im):
    d.ellipse([2, 1, 29, 25], fill=W, outline=K); d.polygon([(16, 24), (24, 30), (22, 22)], fill=W); d.line([16, 25, 24, 30], fill=K); d.line([24, 30, 22, 23], fill=K)
    for a, b in (((11, 7), (12, 10)), ((12, 5), (19, 7)), ((18, 6), (21, 11)), ((16, 11), (19, 13)), ((14, 13), (17, 16)), ((14, 18), (17, 21))): d.rectangle([a, b], fill=B)
def glass(d, im):
    for y in (2, 27): d.rectangle([6, y, 25, y + 2], fill=W, outline=K)
    d.polygon([(8, 5), (23, 5), (23, 9), (17, 15), (17, 16), (23, 22), (23, 27), (8, 27), (8, 22), (14, 16), (14, 15), (8, 9)], fill=W, outline=K)
    for y in range(10, 15):
        for x in range(8, 24):
            if (x + y) % 2 and 8 + (y - 9) < x < 23 - (y - 9): d.point([x, y], fill=K)
    d.polygon([(10, 26), (21, 26), (16, 21), (15, 21)], fill=K)
def folder(d, im):
    d.polygon([(2, 8), (4, 6), (12, 6), (14, 8), (28, 8), (28, 26), (2, 26)], fill=Y, outline=K); d.line([3, 10, 27, 10], fill=W); d.line([3, 10, 3, 25], fill=W); d.line([29, 10, 29, 27], fill=D); d.line([4, 27, 29, 27], fill=D)
def bin_(d, im):
    d.polygon([(7, 9), (24, 9), (22, 29), (9, 29)], fill=G, outline=K)
    for x in (11, 15, 19): d.line([x, 12, x + (15 - x) // 6, 27], fill=D); d.line([x + 1, 12, x + 1 + (15 - x) // 6, 27], fill=W)
    d.rectangle([5, 6, 26, 9], fill=G, outline=K); d.line([6, 7, 25, 7], fill=W); d.rectangle([13, 4, 18, 6], outline=K)
def key(d, im):
    d.ellipse([2, 8, 15, 21], fill=Y, outline=K); d.ellipse([6, 12, 10, 16], fill=(0, 0, 0, 0), outline=K); d.rectangle([14, 13, 29, 16], fill=Y, outline=K); d.rectangle([22, 16, 24, 21], fill=Y, outline=K); d.rectangle([27, 16, 29, 20], fill=Y, outline=K)
def lock(d, im):
    d.arc([8, 2, 23, 22], 180, 360, fill=K, width=5); d.arc([9, 3, 22, 21], 180, 360, fill=G, width=3); d.rectangle([8, 11, 12, 15], fill=G, outline=K); d.rectangle([19, 11, 23, 15], fill=G, outline=K); d.rectangle([5, 14, 26, 29], fill=Y, outline=K); d.line([6, 15, 25, 15], fill=W); d.ellipse([13, 18, 18, 23], fill=K); d.rectangle([15, 22, 16, 26], fill=K)
def mail(d, im):
    d.rectangle([2, 7, 29, 25], fill=W, outline=K); d.line([2, 7, 15, 18], fill=K); d.line([29, 7, 16, 18], fill=K); d.line([2, 25, 11, 15], fill=D); d.line([29, 25, 20, 15], fill=D); d.rectangle([24, 3, 31, 10], fill=R, outline=K)
def cal(d, im):
    d.rectangle([4, 5, 27, 28], fill=W, outline=K); d.rectangle([5, 6, 26, 11], fill=R)
    for x in (9, 15, 21): d.rectangle([x, 3, x + 1, 8], fill=K)
    for y in (14, 18, 22):
        for x in (8, 13, 18, 23): d.rectangle([x, y, x + 1, y + 1], fill=D)
    d.rectangle([12, 17, 15, 20], outline=R)
def phone(d, im):
    d.polygon([(4, 14), (27, 14), (30, 28), (1, 28)], fill=G, outline=K); d.rectangle([3, 5, 28, 10], fill=G, outline=K); d.rectangle([2, 7, 9, 13], fill=G, outline=K); d.rectangle([22, 7, 29, 13], fill=G, outline=K); d.line([4, 6, 27, 6], fill=W)
    for y in (17, 20, 23):
        for x in (11, 15, 19): d.rectangle([x, y, x + 1, y + 1], fill=K)
def mute(d, im):
    d.rectangle([3, 12, 9, 19], fill=G, outline=K); d.polygon([(9, 12), (16, 5), (16, 26), (9, 19)], fill=G, outline=K)
    for o in (0, 1, 2): d.line([20 + o, 11, 28 + o, 20], fill=R); d.line([28 + o, 11, 20 + o, 20], fill=R)
def disk(d, im):
    d.rectangle([3, 3, 28, 28], fill=B, outline=K); d.rectangle([8, 3, 22, 12], fill=G, outline=K); d.rectangle([17, 5, 20, 10], fill=K); d.rectangle([7, 16, 24, 28], fill=W, outline=K)
    for y in (19, 22, 25): d.line([9, y, 22, y], fill=D)
def chakli(d, im):
    for r in (13, 9, 5): d.ellipse([16 - r, 16 - r, 16 + r, 16 + r], outline=K, width=3); d.ellipse([16 - r + 1, 16 - r + 1, 15 + r, 15 + r], outline=O, width=1)
    d.rectangle([14, 15, 17, 16], fill=O)
def note(d, im):
    d.polygon([(5, 2), (21, 2), (27, 8), (27, 29), (5, 29)], fill=W, outline=K); d.line([21, 2, 21, 8], fill=K); d.line([21, 8, 27, 8], fill=K)
    for y in (12, 15, 18, 21, 24): d.line([8, y, 24 - (y % 4) * 2, y], fill=B)
def dog(d, im):
    d.rectangle([8, 8, 23, 22], fill=O, outline=K); d.rectangle([4, 6, 9, 17], fill=(120, 66, 20, 255), outline=K); d.rectangle([22, 6, 27, 17], fill=(120, 66, 20, 255), outline=K); d.rectangle([11, 12, 13, 14], fill=K); d.rectangle([18, 12, 20, 14], fill=K); d.rectangle([11, 17, 20, 25], fill=W, outline=K); d.rectangle([14, 17, 17, 19], fill=K); d.line([13, 23, 18, 23], fill=K); d.line([10, 10, 14, 11], fill=K); d.line([21, 10, 17, 11], fill=K)
def heart(d, im):
    d.polygon([(16, 28), (3, 14), (3, 9), (8, 5), (12, 5), (16, 9), (20, 5), (24, 5), (29, 9), (29, 14)], fill=R, outline=K); d.rectangle([7, 9, 9, 11], fill=W)
def kite(d, im):
    d.polygon([(16, 2), (28, 13), (16, 24), (4, 13)], fill=R, outline=K); d.polygon([(16, 2), (28, 13), (16, 13)], fill=Y, outline=K); d.polygon([(4, 13), (16, 13), (16, 24)], fill=N, outline=K); d.line([16, 24, 20, 27, 15, 29, 19, 31], fill=K)
def arrow(d, im):
    d.polygon([(4, 2), (4, 23), (9, 18), (13, 27), (17, 25), (13, 17), (20, 17)], fill=W, outline=K)
def hand(d, im):
    d.polygon([(11, 3), (14, 3), (14, 13), (17, 12), (18, 14), (21, 13), (22, 15), (25, 15), (25, 24), (22, 29), (12, 29), (6, 20), (7, 17), (11, 20)], fill=W, outline=K)
def smile(d, im):
    d.ellipse([3, 3, 28, 28], fill=Y, outline=K); d.rectangle([10, 10, 12, 14], fill=K); d.rectangle([19, 10, 21, 14], fill=K); d.arc([9, 11, 22, 23], 20, 160, fill=K, width=2)
def sad(d, im):
    d.ellipse([3, 3, 28, 28], fill=Y, outline=K); d.rectangle([10, 10, 12, 14], fill=K); d.rectangle([19, 10, 21, 14], fill=K); d.arc([9, 18, 22, 28], 200, 340, fill=K, width=2); d.rectangle([10, 16, 11, 20], fill=B)
ALL = dict(computer=computer, warn=warn, err=err, info=info, ques=ques, glass=glass, folder=folder, bin=bin_, key=key, lock=lock, mail=mail, cal=cal, phone=phone, mute=mute, disk=disk, chakli=chakli, note=note, dog=dog, heart=heart, kite=kite, arrow=arrow, hand=hand, smile=smile, sad=sad)
if __name__ == "__main__":
    o = sys.argv[1]; S = Image.new("RGB", (8 * 140, 3 * 140), "#008080")
    for i, (n, f) in enumerate(ALL.items()): im = ic(f); im.save(os.path.join(o, f"ic_{n}.png")); b = im.resize((128, 128), 0); S.paste(b, (i % 8 * 140 + 6, i // 8 * 140 + 6), b)
    S.save(sys.argv[2])
