"""Textures for the painted compound wall (Maga Ellidya?, Dec 30 2026): rough cement, lime-wash patches, a letter mask, glass shards on top."""
import os, sys
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
R = np.random.default_rng(7)


def noise(w, h, cells, tile=True):
    """smooth noise 0..1; repeats left to right so the wall can go on for ever"""
    out = np.zeros((h, w), np.float32); amp = 1; tot = 0
    for c in cells:
        gw, gh = max(2, w // c), max(2, h // c + 2)
        g = R.random((gh, gw)).astype(np.float32)
        if tile: g = np.concatenate([g[:, -4:], g, g[:, :4]], 1)
        im = np.asarray(Image.fromarray(g).resize((round(w * (gw + 8) / gw) if tile else w, h), Image.BICUBIC))
        if tile: o = round(w * 4 / gw); im = im[:, o:o + w]
        out += im * amp; tot += amp; amp *= .62
    return np.clip(out / tot, 0, 1)


def wall(p, w=2400, h=560):
    a = noise(w, h, (420, 160, 60, 22, 8)); f = R.normal(0, 1, (h, w)).astype(np.float32)
    f = (f + np.roll(f, 1, 0) + np.roll(f, 1, 1) + np.roll(f, 1, (0, 1))) * .5
    v = 128 + (a - .5) * 120 + f * 9
    # damp at the foot, rain streaks from the top
    y = np.linspace(0, 1, h)[:, None]; v -= 34 * np.clip((y - .62) / .38, 0, 1) * (.5 + noise(w, h, (200, 50)))
    st = noise(w, 6, (30, 12))[0]; v -= 46 * np.clip(st - .56, 0, 1)[None] * 4 * np.exp(-y * 2.2)
    rgb = np.stack([v * 1.03, v * 1.0, v * .94], -1)
    moss = np.clip((noise(w, h, (240, 70, 20)) - .6) * 5, 0, 1) * np.clip((y - .55) * 2.4, 0, 1)
    rgb = rgb * (1 - moss[..., None] * .5) + np.array([70, 84, 48]) * moss[..., None] * .5
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, w, 600): d.line([(x, 0), (x + 3, h)], fill=(30, 28, 26, 120), width=5); d.line([(x + 5, 0), (x + 8, h)], fill=(220, 215, 205, 40), width=3)
    # hairline cracks
    for _ in range(7):
        x, yy = R.integers(60, w - 60), R.integers(0, h // 2); pts = [(x, yy)]
        for _ in range(12): x += int(R.integers(-16, 17)); yy += int(R.integers(8, 30)); pts.append((x, yy))
        d.line(pts, fill=(38, 36, 34, 150), width=2)
    im.save(p, quality=90)


def mask(p, w=1600, h=500):
    """worn paint: mostly solid, small bald spots and dry brush lines"""
    a = noise(w, h, (90, 34, 12, 5)); br = noise(w, h, (26, 9)); s = np.asarray(Image.fromarray(R.random((h // 3, 40)).astype(np.float32)).resize((w, h), Image.BICUBIC))
    v = .98 - np.clip((a - .66) * 6, 0, .6) - np.clip((s - .72) * 1.1, 0, .3) - np.clip((br - .7) * 2, 0, .4)
    A = (np.clip(v, 0, 1) * 255).astype(np.uint8); Image.merge("RGBA", [Image.new("L", (w, h), 255)] * 3 + [Image.fromarray(A)]).save(p, optimize=True)


def glass(p, w=2400, h=96):
    """coping stone with broken bottle glass, like on every old compound wall"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im, "RGBA"); x = 6
    cols = [(38, 104, 58), (112, 62, 22), (190, 214, 212), (30, 84, 50), (134, 78, 26), (112, 62, 22)]
    while x < w - 80:
        c = cols[R.integers(0, 6)]; bw = int(R.integers(26, 62)); hh = int(R.integers(26, 74)); b = h - 14; n = int(R.integers(2, 4))
        top = sorted((x + int(R.integers(2, bw - 2)), b - int(hh * R.uniform(.45, 1))) for _ in range(n)); pts = [(x + 3, b)] + top + [(x + bw, b)]
        d.polygon(pts, fill=c + (205,)); d.polygon([(x + 3, b), top[0], (top[0][0] + 6, b)], fill=(255, 255, 255, 60)); d.line(pts, fill=(225, 240, 230, 105), width=2)
        x += bw + int(R.integers(16, 120)) if R.random() < .7 else bw - 6
    c = np.asarray(Image.fromarray(R.random((4, 300)).astype(np.float32)).resize((w, 18), Image.BICUBIC)) * 40 + 150
    im.paste(Image.fromarray(np.stack([c, c * .98, c * .92], -1).astype(np.uint8)), (0, h - 18)); d.line([(0, h - 1), (w, h - 1)], fill=(30, 28, 26, 255), width=3)
    im.save(p, optimize=True)


if __name__ == "__main__":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    wall(o + "/wall.jpg"); mask(o + "/paint.png"); glass(o + "/glass.png")
    print({f: os.path.getsize(o + "/" + f) // 1024 for f in ("wall.jpg", "paint.png", "glass.png")}, "KB")
