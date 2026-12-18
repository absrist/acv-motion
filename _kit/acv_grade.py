"""Colour passes for rendered plates, so a new look needs no new Blender frames.

  python -I acv_grade.py <in.png|dir> <out.png|dir> [look]

look "gpt_night" (user, 2026-12-19: "Lets use those colors as ChatGPT has given"; ChatGPT's night frame for the
Veerappan film): the darks go teal-blue, the beige clay fields fall back into the night, the village and street
lights turn amber with a soft bloom, a light vignette. Works on any night plate (16-bit PNG in, 8-bit PNG out).
look "gpt_day": ChatGPT's "brigand's rise" frame (see gpt_day). Clouds and mist go on top as overlays (acv_clouds.py).
"""
import sys, os, glob
import numpy as np
from PIL import Image

try:
    from scipy.ndimage import gaussian_filter
except Exception:                      # small fallback: box blurs
    def gaussian_filter(a, s):
        r = max(1, int(s * 1.7)); k = np.ones(2 * r + 1) / (2 * r + 1)
        for ax in (0, 1):
            for _ in range(3):
                a = np.apply_along_axis(lambda m: np.convolve(m, k, "same"), ax, a)
        return a


def _load(p):
    im = Image.open(p)
    a = np.asarray(im).astype(np.float32)
    a = a / (65535.0 if a.max() > 255 else 255.0)
    return a[..., :3]


def _save(a, p):
    a = np.clip(a, 0, 1)
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    Image.fromarray((a * 255 + 0.5).astype(np.uint8)).save(p)


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)


def gpt_night(a):
    lum = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    warm = smooth(0.02, 0.10, a[..., 0] - a[..., 2])                 # warm pixels (lamp light, lit windows)
    light = smooth(0.30, 0.62, lum) * warm                           # the lights themselves
    # 1. the night: desaturate, a teal-blue tint, darker mids (the beige fields fall back)
    grey = lum[..., None]
    base = grey * 0.62 + a * 0.38
    base = base * np.array([0.74, 0.98, 1.06], np.float32)
    base = np.power(np.clip(base, 0, 1), 1.18) * 0.92
    base += np.array([0.004, 0.012, 0.016], np.float32) * (1 - smooth(0.0, 0.25, lum))[..., None]  # teal in the blacks
    # 2. the lights: amber, a little hotter
    amber = np.array([1.0, 0.56, 0.16], np.float32)
    lit = np.clip(lum[..., None] * amber * 1.55 + np.array([0.10, 0.05, 0.0]) * light[..., None], 0, 1.2)
    out = base * (1 - light[..., None]) + lit * light[..., None]
    # 3. bloom from the lights only (two sizes), amber
    h = (np.clip(lum - 0.32, 0, None) * warm)
    b1 = gaussian_filter(h, 3.0); b2 = gaussian_filter(h, 14.0)
    out += (b1 * 0.9 + b2 * 1.6)[..., None] * amber
    # 4. rivers and reservoirs keep a faint cold sheen, as in ChatGPT's frame (water = blue-leaning pixels)
    water = smooth(0.015, 0.07, a[..., 2] - np.maximum(a[..., 0], a[..., 1])) * (1 - light)
    out += water[..., None] * np.array([0.0, 0.05, 0.085], np.float32)
    # 5. a light vignette
    H, W = lum.shape
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    out *= (1 - 0.28 * smooth(0.55, 1.45, r))[..., None]
    return np.clip(out, 0, 1)


def gpt_day(a):
    """ChatGPT's "brigand's rise" frame: deep, rich forest greens, a deep blue river, warm low sun on the ridges,
    the bare clay fields pulled back to a dusty olive, a soft warm haze towards the top of the frame."""
    lum = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    r, g, b_ = a[..., 0], a[..., 1], a[..., 2]
    green = smooth(0.01, 0.08, g - np.maximum(r, b_) * 0.92)          # canopy
    water = smooth(0.03, 0.12, b_ - np.maximum(r, g) * 0.9)           # river, reservoir
    bare = (1 - green) * (1 - water)
    out = a.copy()
    # canopy: deeper and richer, darker shadows (ground #102D27 in its palette)
    can = np.stack([r * 0.66, g * 0.84, b_ * 0.70], -1)
    can = np.power(np.clip(can, 0, 1), 1.10)
    can = can * 0.78 + (can @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None] * 0.22   # less candy
    out = out * (1 - green[..., None]) + can * green[..., None]
    # bare clay: a dusty olive, less bright
    clay = lum[..., None] * np.array([0.84, 0.80, 0.62], np.float32) * 0.72 + out * 0.22
    out = out * (1 - bare[..., None] * 0.75) + clay * (bare[..., None] * 0.75)
    # water: deep blue-teal (#102F48 in the shade, lighter where the sun hits)
    wat = np.stack([lum * 0.22 + 0.02, lum * 0.40 + 0.06, lum * 0.52 + 0.10], -1)
    out = out * (1 - water[..., None]) + wat * water[..., None]
    # warm sun on the ridges: highlights warmer, shadows a touch cooler
    hi = smooth(0.35, 0.8, lum)[..., None]
    out = out * (1 + hi * np.array([0.10, 0.04, -0.06], np.float32)) + (1 - hi) * np.array([-0.004, 0.002, 0.008], np.float32)
    # contrast, then a warm haze towards the top (aerial depth)
    out = np.clip((out - 0.5) * 1.03 + 0.5 - 0.02, 0, 1)
    H, W = lum.shape
    yy = np.linspace(0, 1, H)[:, None, None]
    hz = (1 - smooth(0.0, 0.55, yy)) * 0.30
    out = out * (1 - hz) + np.array([0.74, 0.77, 0.72], np.float32) * hz
    xx, y2 = np.meshgrid(np.linspace(-1, 1, W), np.linspace(-1, 1, H))
    out *= (1 - 0.22 * smooth(0.6, 1.5, np.sqrt(xx ** 2 + y2 ** 2)))[..., None]
    return np.clip(out, 0, 1)


LOOKS = {"gpt_night": gpt_night, "gpt_day": gpt_day}

if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]; look = LOOKS[sys.argv[3] if len(sys.argv) > 3 else "gpt_night"]
    files = sorted(glob.glob(os.path.join(src, "*.png"))) if os.path.isdir(src) else [src]
    if os.path.isdir(src):
        os.makedirs(dst, exist_ok=True)
    for f in files:
        o = os.path.join(dst, os.path.basename(f)) if os.path.isdir(src) else dst
        if os.path.exists(o) and os.path.isdir(src):
            continue
        _save(look(_load(f)), o)
    print("graded", len(files))
