"""ACVIO two-tone night grade (Veerappan cold open, 2026-12-19).

User, 2026-12-19 22:24: "two tones like Lemmino... whites, shades of white, a pinch of grey, teal orange for lights, neon red
for showing movements of people... use the shadows, keep the physics... a bit of moonlight and wet floors by subtle teal
orange lights (street lights)". Palette from ChatGPT (22:26): night background #111917, shadow grey #303532, white #F2F0E9,
cool teal #397F78 (moon, tube lights), warm orange #F4A340 (bulbs), neon red #FF3038 (movement marks: graphics only).

What it does to a Blender render (16-bit PNG, AgX view):
  1. colour: only orange and teal survive; every other hue is turned grey (a blue TV becomes teal, a cream bulb orange).
  2. greys: a night tone curve whose black is #111917, shadows lean teal-grey (#303532), highlights warm white (#F2F0E9).
  3. halos round the lights in their own colour (small + wide), the light sources stay crisp.
  4. haze from the mist pass (rain in the air, far things fade to dark teal-grey).
  5. rain: thin slanted streaks, seen mostly where a lamp lights them, in that lamp's colour.
  6. light grain (~10%), a soft vignette.

  python -I acv_twotone.py <in.png|dir> <out.png|dir> [--mist <mist.png|dir>] [--rain 1.0] [--rainsize 1.0] [--seed 0] [--side]
"""
import os, sys, glob
import numpy as np
import cv2

PAL = dict(bg="#111917", shadow="#303532", white="#F2F0E9", teal="#397F78", orange="#F4A340", red="#FF3038")
LW = np.array([0.2126, 0.7152, 0.0722], np.float32)


def hexc(h):
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)], np.float32)


def axis(h):
    c = hexc(h); v = c - float(c @ LW); return v / np.linalg.norm(v)


def tint(h):
    c = hexc(h); return c / float(c @ LW)


def load(p):
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if im is None: raise SystemExit("cannot read " + p)
    sc = 65535.0 if im.dtype == np.uint16 else 255.0
    if im.ndim == 2: return im.astype(np.float32) / sc
    return im[..., :3][..., ::-1].astype(np.float32) / sc


def save(p, rgb, bits=8):
    rgb = np.clip(rgb, 0, 1)
    if bits == 16: cv2.imwrite(p, (rgb[..., ::-1] * 65535 + 0.5).astype(np.uint16))
    else: cv2.imwrite(p, (rgb[..., ::-1] * 255 + 0.5).astype(np.uint8))


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def rain_layer(h, w, seed, light, amount, size=1.0):
    """streaks drawn at random (a new set each frame), slanted, 1-2 px wide; brightness and colour from the light field."""
    rng = np.random.default_rng(seed); s = w / 1920.0 * size        # size: streak scale (wide aerial ~0.45, close 1.0)
    canvas = np.zeros((h, w), np.float32)
    n = int(12000 * amount * (w * h) / (1920 * 1080) / max(size, 0.3) ** 0.5)
    x0 = rng.uniform(-0.1 * w, 1.05 * w, n); y0 = rng.uniform(-0.05 * h, h, n)
    L = rng.uniform(20, 58, n) * s; ang = np.radians(rng.normal(9.0, 1.5, n))
    val = rng.uniform(0.25, 1.0, n) ** 1.5
    for i in range(n):
        x1 = x0[i] + np.sin(ang[i]) * L[i]; y1 = y0[i] + np.cos(ang[i]) * L[i]
        cv2.line(canvas, (int(x0[i] * 8), int(y0[i] * 8)), (int(x1 * 8), int(y1 * 8)), float(val[i]), 1, cv2.LINE_AA, 3)
    canvas = cv2.GaussianBlur(canvas, (0, 0), 0.6 * s)
    vis = 0.025 + 0.975 * light[..., None] ** 0.9                    # rain shows where a lamp lights it (and faintly everywhere)
    return canvas[..., None] * vis


def grade(rgb, mist=None, rain=1.0, seed=0, grain=0.10, halo=1.0, rainsize=1.0):
    h, w = rgb.shape[:2]; s = w / 1920.0
    Y = rgb @ LW
    C = rgb - Y[..., None]
    # 1. colour: keep the orange and teal parts of each pixel's colour, drop the rest
    mag = np.linalg.norm(C, axis=-1) + 1e-6; dirn = C / mag[..., None]
    ao, at = axis(PAL["orange"]), axis(PAL["teal"])
    wo = np.clip(dirn @ ao, 0, 1) ** 1.3; wt = np.clip(dirn @ at, 0, 1) ** 1.3
    keep = smooth(0.015, 0.06, mag)                           # weak casts (moon, bounce) go grey: colour only from lamps
    C2 = (mag * keep)[..., None] * (wo[..., None] * ao * 1.3 + wt[..., None] * at * 1.05)
    # 2. greys: night curve, black = #111917, teal-grey shadows, warm white highlights
    b0 = float(hexc(PAL["bg"]) @ LW)
    Yc = np.clip(Y, 0, 1)
    Yt = Yc ** 1.12
    Yt = Yt + 0.10 * (smooth(0.0, 1.0, Yt) - Yt)             # gentle S
    Yn = b0 + (1.0 - b0 * 1.05) * Yt
    tb, ts, tw = tint(PAL["bg"]), tint(PAL["shadow"]), tint(PAL["white"])
    tn = np.ones(3, np.float32)                               # neutral mid-tones: whites stay white, greys stay grey
    k1 = smooth(0.05, 0.16, Yn)[..., None]; k2 = smooth(0.16, 0.34, Yn)[..., None]; k3 = smooth(0.45, 0.9, Yn)[..., None]
    T = tb * (1 - k1) + ts * k1; T = T * (1 - k2) + tn * k2; T = T * (1 - k3) + tw * k3
    out = Yn[..., None] * T + C2 * (0.35 + 0.65 * smooth(0.05, 0.35, Yn))[..., None]
    # 3. halos in the lights' own colour
    hot = np.clip((Y - 0.62) / 0.38, 0, 1)[..., None] * rgb
    if halo > 0:
        out = out + halo * (0.22 * cv2.GaussianBlur(hot, (0, 0), 5 * s) + 0.14 * cv2.GaussianBlur(hot, (0, 0), 22 * s)
                            + 0.07 * cv2.GaussianBlur(hot, (0, 0), 70 * s))
    # light field for the rain: where LAMPS light the air. Lamp light is coloured (orange / teal); moonlit surfaces are grey,
    # so a bright moonlit roof does not count. Wide blur of the bright, coloured parts.
    lit = np.clip((Y - 0.2) / 0.8, 0, 1) * smooth(0.03, 0.12, mag)
    field = cv2.GaussianBlur(lit, (0, 0), 45 * s); field = np.clip(field / max(0.04, np.percentile(field, 99.7)), 0, 1)
    fcol = cv2.GaussianBlur(rgb * lit[..., None], (0, 0), 45 * s) / (cv2.GaussianBlur(lit, (0, 0), 45 * s)[..., None] + 1e-3)
    fcol = np.clip(fcol / np.maximum(fcol.max(-1, keepdims=True), 1e-3), 0, 1)
    # 4. haze (mist pass: 0 = 15 m, 1 = 465 m): far things fade to dark teal-grey; a little glow in lit air
    if mist is not None:
        m_ = np.clip(mist, 0, 1) ** 0.85
        haze = hexc("#1b2422")
        out = out * (1 - 0.42 * m_[..., None]) + haze * 0.42 * m_[..., None]
        out = out + 0.05 * field[..., None] * fcol * m_[..., None]
    # 5. rain
    if rain > 0:
        rl = rain_layer(h, w, seed, field, rain, rainsize)
        rc = 0.55 * fcol + 0.45 * np.array([0.82, 0.86, 0.85], np.float32)
        out = out + 0.34 * rl * rc
    # 6. grain + vignette
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r2 = ((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2
    out = out * (1 - 0.16 * np.clip(r2 - 0.25, 0, 1.5))[..., None]
    if grain > 0:
        g = np.random.default_rng(seed + 991).normal(0, 1, (h, w)).astype(np.float32)
        g = cv2.GaussianBlur(g, (0, 0), 0.7 * s)
        out = out + (grain * 0.22) * g[..., None] * (0.25 + 0.75 * np.sqrt(np.clip(out.mean(-1, keepdims=True), 0, 1)))
    return np.clip(out, 0, 1)


def _one(src, dst, mist_p, rain, seed, side, rainsize=1.0):
    rgb = load(src)
    mist = load(mist_p) if mist_p and os.path.exists(mist_p) else None
    if mist is not None and mist.ndim == 3: mist = mist[..., 0]
    out = grade(rgb, mist, rain, seed, rainsize=rainsize)
    if side:
        out = np.concatenate([np.clip(rgb, 0, 1), out], 1)
    save(dst, out)
    Y = out @ LW
    print("graded", os.path.basename(dst), "mean %.3f p05 %.3f p50 %.3f p95 %.3f" % (Y.mean(), *np.percentile(Y, [5, 50, 95])), flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    opt = dict(mist=None, rain=1.0, seed=0, side=False, rainsize=1.0)
    pos = []
    i = 0
    while i < len(a):
        if a[i] == "--mist": opt["mist"] = a[i + 1]; i += 2
        elif a[i] == "--rain": opt["rain"] = float(a[i + 1]); i += 2
        elif a[i] == "--seed": opt["seed"] = int(a[i + 1]); i += 2
        elif a[i] == "--rainsize": opt["rainsize"] = float(a[i + 1]); i += 2
        elif a[i] == "--side": opt["side"] = True; i += 1
        else: pos.append(a[i]); i += 1
    src, dst = pos[0], pos[1]
    if os.path.isdir(src):
        os.makedirs(dst, exist_ok=True)
        for k, f in enumerate(sorted(glob.glob(os.path.join(src, "f_*.png")))):
            mp = os.path.join(opt["mist"], os.path.basename(f)) if opt["mist"] else None
            _one(f, os.path.join(dst, os.path.basename(f)), mp, opt["rain"], opt["seed"] + k, False, opt["rainsize"])
    else:
        _one(src, dst, opt["mist"], opt["rain"], opt["seed"], opt["side"], opt["rainsize"])
