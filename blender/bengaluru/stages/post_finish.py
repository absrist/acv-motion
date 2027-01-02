"""post_finish.py: lens finish on a rendered still: bloom around bright lights, optional rain, a faint chromatic
aberration toward the corners (a real lens's red/blue fringe) and a soft vignette. No grain (the edit adds it).

usage: python -I post_finish.py <in.png> <out.png> [--bloom 0.35] [--vig 0.22]
                                 [--rain PITCH_DEG LENS_MM] [--rain-amount 1.0] [--rain-near 1.0] [--rain-bright 1.0] [--wind 4] [--seed 11] [--ca 0.7]
                                 [--night 1.0] [--grad 0.0]
16-bit PNG in and out. --night G (>1) is a night grade, done first: brightness to the power G (colours kept), so
the walls, ground and sky go down while the lights stay (a real night photo: the median far below the mean). Bloom = bright parts (over a threshold) blurred at three sizes and added back (screen-like).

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
NIGHT = opt("--night", default=1.0); GRAD = opt("--grad", default=0.0)   # darkens the bottom third softly (a grad filter)
BTH = opt("--bloom-th", default=0.55); HALO = opt("--halo", default=0.0); GSAT = opt("--glow-sat", default=1.0)   # glow start, wide glow, glow colour
VIB = opt("--vib", default=0.0); SPLIT = opt("--split", default=0.0)   # colour in the pale tones; cool shadows and warm lights
RAIN = opt("--rain", 2); RAMT = opt("--rain-amount", default=1.0); RNEAR = opt("--rain-near", default=1.0); RBRIGHT = opt("--rain-bright", default=1.0); WIND = opt("--wind", default=4.0); SEED = int(opt("--seed", default=11))   # RNEAR: an aerial sees few drops close to the lens
a = cv2.imread(src, cv2.IMREAD_UNCHANGED)
mx = 65535.0 if a.dtype == np.uint16 else 255.0
f = a[..., :3].astype(np.float32) / mx
h, w = f.shape[:2]
if NIGHT != 1.0:                                                         # BGR: luminance weights reversed
    L_ = np.maximum((f * np.float32([0.0722, 0.7152, 0.2126])).sum(axis=2, keepdims=True), 1e-5)
    f = np.clip(f * (np.power(L_, NIGHT) / L_), 0, 1)
if VIB > 0:                                                              # more colour where there is little, none added to the strong
    hsv = cv2.cvtColor(np.ascontiguousarray(f), cv2.COLOR_BGR2HSV)
    hsv[..., 1] = np.clip(hsv[..., 1] * (1 + VIB * (1 - hsv[..., 1])), 0, 1)
    f = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)


def bloom(img, amt):
    lum = img.mean(axis=2, keepdims=True)
    bright = img * np.clip((lum - BTH) / 0.35, 0, 1)
    glow = np.zeros_like(img)
    for sig, wt in ((w / 480, 0.5), (w / 160, 0.35), (w / 50, 0.15)):
        glow += wt * cv2.GaussianBlur(bright, (0, 0), sig)
    if HALO > 0:                                                         # the wide glow of lit streets in wet air
        glow += HALO * cv2.GaussianBlur(img * np.clip((lum - BTH * 0.6) / 0.5, 0, 1), (0, 0), w / 18)
    if GSAT != 1.0:                                                      # a lamp's glow keeps its colour
        gm = glow.mean(axis=2, keepdims=True); glow = np.maximum(gm + (glow - gm) * GSAT, 0)
    return 1 - (1 - img) * (1 - np.clip(glow * amt * 2.2, 0, 1))


def rain_streaks(pitch, lens, amount, wind, seed, sensor=36.0):
    if abs(pitch) < 1: pitch = -1.0 if pitch < 0 else 1.0               # a level camera (pitch 0) would divide by zero
    fpx = w * lens / sensor
    vx, vy = w / 2.0, h / 2.0 + fpx / math.tan(math.radians(pitch))      # where falling lines meet (below the frame)
    rng = np.random.default_rng(seed)
    ca, sa = math.cos(math.radians(wind)), math.sin(math.radians(wind))
    S = 8                                                                # sub-pixel positions (cv2 shift = 3)
    k_ = w / 960.0                                                       # tuned at 960 wide: same look at any size
    mp = w * h / 1e6 / (k_ * k_)
    total = np.zeros((h, w), np.float32)
    # count per megapixel, length (share of the width), thickness, brightness, blur (out of focus)
    # lengths from a 1/50 s shutter: a drop 30 m away streaks ~0.4 % of the width, one 3 m away ~4 %
    for cnt, (l0, l1), th, it, bl in ((4200, (0.004, 0.009), 1, 0.45, 0.0), (1800, (0.01, 0.02), 1, 0.7, 0.6), (140, (0.03, 0.06), 2, 0.8, 2.0)):
        it *= RBRIGHT; th = max(1, int(round(th * k_))); bl *= k_
        lay = np.zeros((h, w), np.float32)
        n = int(cnt * mp * amount * (RNEAR if l0 >= 0.03 else 1.0))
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
if SPLIT > 0:                                                            # BGR: shadows a touch teal, lights a touch warm; black stays black
    L2 = out.mean(axis=2, keepdims=True); sh = np.clip(1 - L2 / 0.3, 0, 1); hi = np.clip((L2 - 0.45) / 0.55, 0, 1)
    out = np.clip(out * (1 + SPLIT * (sh * np.float32([0.12, 0.06, -0.08]) + hi * np.float32([-0.08, 0.0, 0.08]))), 0, 1)
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / np.sqrt(2)
out *= (1 - VIG * np.clip((r - 0.35) / 0.65, 0, 1) ** 1.6)[..., None]
if GRAD > 0:                                                             # the eye goes to the middle band, not the near roofs
    t_ = np.clip((yy / h - 0.62) / 0.38, 0, 1); out *= (1 - GRAD * t_ * t_ * (3 - 2 * t_))[..., None]
res = np.clip(out * mx, 0, mx).astype(a.dtype)
cv2.imwrite(dst, res)
print("post_finish:", dst, "rain" if RAIN else "")
