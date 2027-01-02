"""post_finish.py: lens finish on a rendered still: bloom around bright lights, optional rain, a faint chromatic
aberration toward the corners (a real lens's red/blue fringe) and a soft vignette. No grain (the edit adds it).

usage: python -I post_finish.py <in.png> <out.png> [--bloom 0.35] [--vig 0.22]
                                 [--rain PITCH_DEG LENS_MM] [--rain-amount 1.0] [--rain-bright 1.0] [--wind 4] [--seed 11] [--ca 0.7]
16-bit PNG in and out. Bloom = bright parts (over a threshold) blurred at three sizes and added back (screen-like).

Rain (the way rain shows in a night photo): thousands of short streaks in three depth layers (far: thin and short;
near: long, thick, out of focus). Every streak points along the falling direction as the camera sees it: world
vertical lines meet at the nadir vanishing point, PITCH_DEG below the horizon with a LENS_MM lens on a 36 mm
sensor, plus a little wind. A streak is only as bright as the light behind and around it (the render blurred),
so the rain glows orange in front of sodium lamps, red over tail lights, white over LEDs, and fades into the dark.
A light veil of mist softens the contrast around the lights.
"""
import sys, math
import cv2
import numpy as np

args = sys.argv[1:]
src, dst = args[0], args[1]


def opt(name, n=1, default=None, cast=float):
    if name in args:
        i = args.index(name); v = [cast(x) for x in args[i + 1:i + 1 + n]]
        return v if n > 1 else v[0]
    return default


BLOOM = opt("--bloom", default=0.35); VIG = opt("--vig", default=0.22); CA = opt("--ca", default=0.7)   # px at the corners, 1920 wide
RAIN = opt("--rain", 2); RAMT = opt("--rain-amount", default=1.0); RBRIGHT = opt("--rain-bright", default=1.0); WIND = opt("--wind", default=4.0); SEED = int(opt("--seed", default=11))
a = cv2.imread(src, cv2.IMREAD_UNCHANGED)
mx = 65535.0 if a.dtype == np.uint16 else 255.0
f = a[..., :3].astype(np.float32) / mx
h, w = f.shape[:2]


def bloom(img, amt):
    lum = img.mean(axis=2, keepdims=True)
    bright = img * np.clip((lum - 0.55) / 0.35, 0, 1)
    glow = np.zeros_like(img)
    for sig, wt in ((w / 480, 0.5), (w / 160, 0.35), (w / 50, 0.15)):
        glow += wt * cv2.GaussianBlur(bright, (0, 0), sig)
    return 1 - (1 - img) * (1 - np.clip(glow * amt * 2.2, 0, 1))


def rain_streaks(pitch, lens, amount, wind, seed, sensor=36.0):
    fpx = w * lens / sensor
    vx, vy = w / 2.0, h / 2.0 + fpx / math.tan(math.radians(pitch))      # where falling lines meet (below the frame)
    rng = np.random.default_rng(seed)
    ca, sa = math.cos(math.radians(wind)), math.sin(math.radians(wind))
    S = 8                                                                # sub-pixel positions (cv2 shift = 3)
    mp = w * h / 1e6
    total = np.zeros((h, w), np.float32)
    # count per megapixel, length (share of the width), thickness, brightness, blur (out of focus)
    # lengths from a 1/50 s shutter: a drop 30 m away streaks ~0.4 % of the width, one 3 m away ~4 %
    for cnt, (l0, l1), th, it, bl in ((4200, (0.004, 0.009), 1, 0.45, 0.0), (1800, (0.01, 0.02), 1, 0.7, 0.6), (140, (0.03, 0.06), 2, 0.8, 2.0)):
        it *= RBRIGHT
        lay = np.zeros((h, w), np.float32)
        n = int(cnt * mp * amount)
        xs = rng.uniform(-0.05 * w, 1.05 * w, n); ys = rng.uniform(-0.15 * h, h, n)
        ls = rng.uniform(l0, l1, n) * w; br = it * rng.uniform(0.45, 1.0, n)
        for x, y, l_, b_ in zip(xs, ys, ls, br):
            dx, dy = vx - x, vy - y; d = math.hypot(dx, dy); ux, uy = dx / d, dy / d
            ux, uy = ux * ca - uy * sa, ux * sa + uy * ca
            cv2.line(lay, (int(x * S), int(y * S)), (int((x + ux * l_) * S), int((y + uy * l_) * S)), float(b_), th, cv2.LINE_AA, 3)
        if bl > 0: lay = cv2.GaussianBlur(lay, (0, 0), bl)
        total += lay
    return total


out = f
if RAIN:
    light = cv2.GaussianBlur(f, (0, 0), w / 150)                         # the light each drop catches
    light = 2.4 * np.power(light, 1.5) + 0.008                        # dark sky: a faint drizzle; by the lights: bright streaks
    st = rain_streaks(RAIN[0], RAIN[1], RAMT, WIND, SEED)
    out = 1 - (1 - out) * (1 - np.clip(st[..., None] * light, 0, 1))
    veil = cv2.GaussianBlur(out, (0, 0), w / 40)                         # mist: light spreads a little in the wet air
    out = 1 - (1 - out) * (1 - 0.08 * veil)
out = bloom(out, BLOOM * (1.35 if RAIN else 1.0))
if CA > 0:                                                               # red a touch larger, blue a touch smaller
    s_ = CA * (w / 1920.0) / math.hypot(w / 2, h / 2); ca_ = out.copy()
    for ch, k in ((2, 1 + s_), (0, 1 - s_)):
        M_ = np.float32([[k, 0, (1 - k) * w / 2], [0, k, (1 - k) * h / 2]])
        ca_[..., ch] = cv2.warpAffine(np.ascontiguousarray(out[..., ch]), M_, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    out = ca_
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / np.sqrt(2)
out *= (1 - VIG * np.clip((r - 0.35) / 0.65, 0, 1) ** 1.6)[..., None]
res = np.clip(out * mx, 0, mx).astype(a.dtype)
cv2.imwrite(dst, res)
print("post_finish:", dst, "rain" if RAIN else "")
