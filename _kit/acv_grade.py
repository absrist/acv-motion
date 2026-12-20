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


def gpt_day(a, haze=0.30, contrast=1.03, clay_k=0.72, clay_mix=0.75, warm=1.0):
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
    clay = lum[..., None] * np.array([0.84, 0.80, 0.62], np.float32) * clay_k + out * 0.22
    out = out * (1 - bare[..., None] * clay_mix) + clay * (bare[..., None] * clay_mix)
    # water: deep blue-teal (#102F48 in the shade, lighter where the sun hits)
    wat = np.stack([lum * 0.22 + 0.02, lum * 0.40 + 0.06, lum * 0.52 + 0.10], -1)
    out = out * (1 - water[..., None]) + wat * water[..., None]
    # warm sun on the ridges: highlights warmer, shadows a touch cooler
    hi = smooth(0.35, 0.8, lum)[..., None]
    out = out * (1 + hi * np.array([0.10, 0.04, -0.06], np.float32) * warm) + (1 - hi) * np.array([-0.004, 0.002, 0.008], np.float32)
    # contrast, then a warm haze towards the top (aerial depth)
    out = np.clip((out - 0.5) * contrast + 0.5 - 0.02, 0, 1)
    H, W = lum.shape
    yy = np.linspace(0, 1, H)[:, None, None]
    hz = (1 - smooth(0.0, 0.55, yy)) * haze
    out = out * (1 - hz) + np.array([0.74, 0.77, 0.72], np.float32) * hz
    xx, y2 = np.meshgrid(np.linspace(-1, 1, W), np.linspace(-1, 1, H))
    out *= (1 - 0.22 * smooth(0.6, 1.5, np.sqrt(xx ** 2 + y2 ** 2)))[..., None]
    return np.clip(out, 0, 1)


def gpt_overcast(a):
    """gpt_day for the overcast monsoon plates (K03, K04): less haze, more contrast, the clay fields pulled further
    back, a cooler light (no low sun that day)."""
    return gpt_day(a, haze=0.13, contrast=1.12, clay_k=0.58, clay_mix=0.85, warm=0.4)


# Rich day scene (veer_rich_day_v1, rendered at exposure 1.3): put the contrast back. The exposure lift matched the clay
# model's average brightness but squeezed the frame into 0.19-0.55 (faded blacks; user, 2026-12-19: "Dont just add the
# exposure here, it makes the blacks like a faded film. I think highlights/brightness/contrast correction would help
# more"). This curve maps the rich frames' brightness spread onto the clay model's (measured on S04 f10/33/265/280:
# darkest 10% 0.23 -> 0.12, middle 0.32 -> 0.30, brightest 10% 0.42 -> 0.50), on brightness only, so hue and
# saturation ratios stay; the 16-bit frames keep all the shadow detail.
_RC_X = np.array([0, .19, .234, .317, .419, .507, .65, 1.0]); _RC_Y = np.array([0, .07, .12, .29, .50, .62, .78, 1.0])
_RC_GRID = np.linspace(0, 1, 4097)
_k = np.exp(-np.linspace(-3, 3, 121) ** 2 / 2); _k /= _k.sum()
_RC_LUT = np.convolve(np.pad(np.interp(_RC_GRID, _RC_X, _RC_Y), 60, mode="edge"), _k, "valid")


def rich_contrast(a):
    L = a[..., 0] * .2126 + a[..., 1] * .7152 + a[..., 2] * .0722
    Ln = np.interp(L, _RC_GRID, _RC_LUT)
    return np.clip(a * (Ln / np.maximum(L, 1e-4))[..., None], 0, 1)


def rich_day(a):
    """rich day plates: the contrast curve plus our soft vignette, no colour change. (gpt_day's canopy darkening on top
    took the middle brightness from 0.31 back to 0.23, undoing the brightness the user asked for; colour grade later.)"""
    out = rich_contrast(a)
    H, W = out.shape[:2]
    xx, y2 = np.meshgrid(np.linspace(-1, 1, W), np.linspace(-1, 1, H))
    out = out * (1 - 0.18 * smooth(0.6, 1.5, np.sqrt(xx ** 2 + y2 ** 2)))[..., None]
    return np.clip(out, 0, 1)


# CH10 land v2 night (2026-12-19; user on first cut v1: "Needs a bit of moonlight light to show the night vision a bit
# better, clear"). Target = ChatGPT's night frame (GPT_05: forest L p5/50/95 = 5/11/24 of 255, teal-green, crowns lit,
# gaps black) but a little brighter. AgX squeezes a dim render into a narrow band (forest 34/40/50), so this curve opens
# that band ~2.6x (local contrast back), pulls the red out of the darks (teal-green night), keeps warm lights amber
# with a soft bloom, a cold sheen on water and a light vignette. Measured on K02 f228 (tune C light).
_N2_X = np.array([0, .10, .125, .135, .157, .18, .196, .224, .30, .45, .70, 1.0])
_N2_Y = np.array([0, .004, .018, .032, .086, .14, .19, .27, .42, .62, .85, 1.0])
_N2_LUT = np.convolve(np.pad(np.interp(_RC_GRID, _N2_X, _N2_Y), 60, mode="edge"), _k, "valid")


def night_v2(a, gain=1.0, chroma=1.7):
    lum = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    warm = smooth(0.02, 0.10, a[..., 0] - a[..., 2])
    light = smooth(0.30, 0.62, lum) * warm
    Ln = np.interp(lum, _RC_GRID, _N2_LUT) * gain
    out = a * (Ln / np.maximum(lum, 1e-4))[..., None]
    m = out.mean(-1, keepdims=True); out = m + (out - m) * chroma               # night colour stays readable
    dark = (1 - smooth(0.08, 0.45, Ln))[..., None]
    out = out * (1 - dark * (1 - np.array([0.58, 1.0, 0.97], np.float32)))      # teal-green darks (red out)
    amber = np.array([1.0, 0.56, 0.16], np.float32)
    lit = np.clip(lum[..., None] * amber * 1.45 + np.array([0.10, 0.05, 0.0]) * light[..., None], 0, 1.2)
    out = out * (1 - light[..., None]) + lit * light[..., None]
    h = (np.clip(lum - 0.32, 0, None) * warm)
    b1 = gaussian_filter(h, 3.0); b2 = gaussian_filter(h, 14.0)
    out += (b1 * 0.7 + b2 * 0.55)[..., None] * amber          # b2 was 1.3: Talavadi read as one blob (K02 v2d, 2026-12-19)
    water = smooth(0.015, 0.07, a[..., 2] - np.maximum(a[..., 0], a[..., 1])) * (1 - light)
    out += water[..., None] * np.array([0.0, 0.03, 0.06], np.float32)
    H, W = lum.shape
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    out *= (1 - 0.22 * smooth(0.55, 1.45, r))[..., None]
    return np.clip(out, 0, 1)


def demagenta(a, amt=1.0):
    """pull magenta, lilac and pink (red and blue both above green) toward warm: the night palette has teal darks and
    amber lights, no magenta. Dim warm lamps over blue-lit ground averaged to mauve, and the chroma boost made them pink
    (K01, K02, K06b, K07 v2i, 2026-12-19). Water (r < g) and teal (g high) are untouched."""
    m = np.clip(np.minimum(a[..., 0], a[..., 2]) - a[..., 1], 0, None) * amt
    out = a.copy(); out[..., 2] = a[..., 2] - m
    return out


def night_v3(a, gain=1.0, chroma=1.7):
    """night_v2 after demagenta, and dim warm surfaces (bare soil, roofs) calmed before the colour boost, so only real
    lights turn amber (bare fields read as orange light patches round Erode, K06b v2k): the CH10 kidnap plates (2026-12-19)."""
    a = demagenta(a)
    lum = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    dimwarm = ((1 - smooth(0.18, 0.35, lum)) * smooth(0.0, 0.06, a[..., 0] - a[..., 2]))[..., None]
    m = a.mean(-1, keepdims=True)
    a = m + (a - m) * (1 - 0.65 * dimwarm)
    return night_v2(a, gain, chroma)


def golden_balance(g, k=0.20, kb=0.10):
    """5 pm plates: turn salmon-pink toward golden orange. Under the low sun (1.0 / 0.72 / 0.48) with blue skylight in
    the shade, terracotta and cream roofs came out salmon (hue 17; ChatGPT's golden town idea is hue 38): Sathyamangalam
    read as a pink patch (S11a, K06a v2p, 2026-12-19). Only warm, saturated, lit pixels (red > green >= blue) move:
    green is raised and blue lowered by a share of red - green. Forest and grass (green above red) are untouched.
    k 0.20 lands the roofs near hue 31, a terracotta and cream mix; 0.36 (hue 39) turned every roof yellow."""
    r, gg, b = g[..., 0], g[..., 1], g[..., 2]
    mx = g.max(-1); mn = g.min(-1); sat = (mx - mn) / np.maximum(mx, 1e-4)
    w = ((r > gg) & (gg >= b)) * smooth(0.10, 0.28, sat) * smooth(0.10, 0.30, mx)
    d = (r - gg) * w
    out = g.copy(); out[..., 1] = gg + k * d; out[..., 2] = np.maximum(b - kb * d, 0)
    return np.clip(out, 0, 1)


def rich_golden(a):
    """the rich day grade, then golden_balance: for the 5 pm plates (S10 day half K04g, S11a K06a)"""
    return golden_balance(np.clip(rich_day(a), 0, 1))


# ---------------- glow + colour finish (2026-12-19; user: "we can add some glow, color in color grading/correction for
# night light (city lights) and day looks??"). All post, no re-render. Test sheets: 03 Storyboard/Frames/CH10 grade tests.
def _blur3(x, s):
    return np.stack([gaussian_filter(x[..., c], s) for c in range(3)], -1)


def night_glow(a, halo=1.0, hal=1.0, breath=None):
    """night_v3, then: towns light the haze round them (two wide amber halos, soft-capped so a big city glows but never
    washes out: S11b v1 at full strength turned Erode into one amber cloud), and a thin red-orange halation fringe on the
    brightest cores (film). breath = an optional (H, W) multiplier for the light (town lights that breathe, acv_alive)."""
    out = night_v3(a)
    lum = out @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    warm = smooth(0.03, 0.15, out[..., 0] - out[..., 2])
    h = np.clip(lum - 0.30, 0, None) * warm
    if breath is not None:
        h = h * breath
    amber = np.array([1.0, 0.56, 0.16], np.float32)
    g = (gaussian_filter(h, 22) * 4.0 + gaussian_filter(h, 60) * 6.0) * halo
    g = 0.16 * (1 - np.exp(-g / 0.16))
    out = 1 - (1 - out) * (1 - np.clip(g[..., None] * amber, 0, 1))
    core = np.clip(lum - 0.55, 0, None) * warm
    if breath is not None:
        core = core * breath
    fr = np.clip(gaussian_filter(core, 4.0) * 3.0 - core, 0, None)
    out = out + fr[..., None] * np.array([1.0, 0.28, 0.06], np.float32) * 1.4 * hal
    return np.clip(out, 0, 1)


def day_glow(a, bloom=1.0, tone=1.0, base=None):
    """rich_day (or base), then a soft highlight bloom (diffusion: lit fields and roofs glow a little, screen mix so the
    blacks stay black) and a light split tone: teal-green shadows (forest #102D27 side), warm sun on the lit tops."""
    out = (base or rich_day)(a)
    W_ = np.array([0.2126, 0.7152, 0.0722], np.float32)
    lum = out @ W_
    hl = out * smooth(0.42, 0.85, lum)[..., None]
    b = _blur3(hl, 14) * 0.30 + _blur3(hl, 48) * 0.22
    out = 1 - (1 - out) * (1 - b * np.array([1.0, 0.95, 0.84], np.float32) * bloom)
    lum = out @ W_
    sh = (1 - smooth(0.04, 0.38, lum))[..., None] * tone; hi = smooth(0.40, 0.90, lum)[..., None] * tone
    out = out * (1 + sh * (np.array([0.88, 1.02, 1.03], np.float32) - 1))
    out = out * (1 + hi * (np.array([1.06, 1.00, 0.88], np.float32) - 1))
    return np.clip(out, 0, 1)


def grain(out, amt=1.0, rng=None):
    """light luma grain, strongest in the mid-tones (~3 % rms at amt 1: well under the 15-18 % cap)"""
    rng = rng or np.random.default_rng()
    lum = out @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    n = gaussian_filter(rng.normal(0, 1, lum.shape).astype(np.float32), 0.6) * 0.032 * amt
    n *= 0.35 + 0.65 * smooth(0.02, 0.35, lum) * (1 - smooth(0.6, 1.0, lum))
    return np.clip(out + n[..., None], 0, 1)



# Two-tone (2026-12-20, Veerappan Frame Rules 19:00: "one look for every 3D scene", the ambulance road colours).
# For renders made before the rule (CH01 rich day forest, reused in flashback 1): brightness goes onto the ambulance
# road ramp (dark teal-green #071C1A/#111917 -> greys #303532 #626762 #858984 #A8AAA5 -> whites #D8D7D1 #F2F0E9),
# a hint of the original colour stays (sat), a light vignette. Warm lamps don't exist in these day frames.
_TT_HEX = [(0.00, "#071C1A"), (0.10, "#111917"), (0.24, "#303532"), (0.40, "#626762"), (0.55, "#858984"),
           (0.70, "#A8AAA5"), (0.86, "#D8D7D1"), (1.00, "#F2F0E9")]
_TT_X = np.array([x for x, _ in _TT_HEX])
_TT_C = np.array([[int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)] for _, h in _TT_HEX])


def twotone(a, sat=0.10, lift=1.0, gamma=1.20):
    a = rich_contrast(a)
    L = a[..., 0] * .2126 + a[..., 1] * .7152 + a[..., 2] * .0722
    t = np.clip(L * lift, 0, 1) ** gamma
    out = np.stack([np.interp(t, _TT_X, _TT_C[:, c]) for c in range(3)], -1)
    out = out + sat * (a - L[..., None])
    H, W = out.shape[:2]
    xx, y2 = np.meshgrid(np.linspace(-1, 1, W), np.linspace(-1, 1, H))
    out = out * (1 - 0.16 * smooth(0.6, 1.5, np.sqrt(xx ** 2 + y2 ** 2)))[..., None]
    return np.clip(out, 0, 1)


LOOKS = {"night_glow": night_glow, "day_glow": day_glow, "golden_glow": lambda a: day_glow(a, base=rich_golden),
         "rich_golden": rich_golden, "night_v2": night_v2, "night_v3": night_v3, "gpt_night": gpt_night, "gpt_day": gpt_day, "gpt_overcast": gpt_overcast, "rich_contrast": rich_contrast,
         "rich_day": rich_day, "twotone": twotone, "twotone_grain": lambda a: grain(twotone(a)), "none": lambda a: a}


# ---------------- whole plates: grade every frame and encode straight to a video (no graded PNGs on disk) ----------------
def _ffmpeg():
    import shutil
    g = glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_*\ffmpeg-*\bin\ffmpeg.exe"))
    return g[0] if g else (shutil.which("ffmpeg") or "ffmpeg")


def _grade_file(job):
    f, look = job
    return (np.clip(LOOKS[look](_load(f)), 0, 1) * 255 + 0.5).astype(np.uint8).tobytes()


def _grade_arr(job):
    a, look = job
    return (np.clip(LOOKS[look](a.astype(np.float32) / 255.0), 0, 1) * 255 + 0.5).astype(np.uint8).tobytes()


def _enc_cmd(out_mp4, fps, crf, w=1920, h=1080):
    return [_ffmpeg(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
            "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", str(crf),
            "-preset", "medium", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", out_mp4]


def encode(src, out_mp4, look, first=1, last=None, hold=0, fps=24, crf=12, workers=None):
    """Grade a plate and write it as an H.264 video. src = a folder of f_NNNN.png frames (16-bit is fine) or a video
    file; first/last = frame numbers (1-based) to use; hold = extra frames repeating the last one. Runs on the CPU,
    one frame per worker (about 20 frames a second with 12 workers on the PC's i9)."""
    import subprocess, multiprocessing as mp
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    workers = workers or max(2, min(12, (os.cpu_count() or 4) - 4))
    p = subprocess.Popen(_enc_cmd(out_mp4, fps, crf), stdin=subprocess.PIPE)
    n = 0
    with mp.Pool(workers) as pool:
        if os.path.isdir(src):
            files = sorted(glob.glob(os.path.join(src, "f_*.png")))
            files = [f for f in files if first <= int(os.path.basename(f)[2:6]) <= (last or 10 ** 6)]
            it = pool.imap(_grade_file, [(f, look) for f in files], chunksize=2)
        else:
            dec = subprocess.Popen([_ffmpeg(), "-v", "error", "-i", src, "-vf", f"select=between(n\\,{first - 1}\\,{(last or 10 ** 6) - 1}),scale=1920:1080",
                                    "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)

            def frames():
                while True:
                    b = dec.stdout.read(1920 * 1080 * 3)
                    if len(b) < 1920 * 1080 * 3:
                        return
                    yield np.frombuffer(b, np.uint8).reshape(1080, 1920, 3), look
            it = pool.imap(_grade_arr, frames(), chunksize=2)
        lastb = None
        for b in it:
            p.stdin.write(b); lastb = b; n += 1
        for _ in range(hold if lastb else 0):
            p.stdin.write(lastb); n += 1
    p.stdin.close(); p.wait()
    return out_mp4, n


def encode_still(png, out_mp4, look, seconds, fps=24, crf=10):
    """A graded still as a video of `seconds` (for the still plates: S10, S12)."""
    import subprocess
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    b = _grade_file((png, look)); n = int(round(seconds * fps))
    p = subprocess.Popen(_enc_cmd(out_mp4, fps, crf), stdin=subprocess.PIPE)
    for _ in range(n):
        p.stdin.write(b)
    p.stdin.close(); p.wait()
    return out_mp4, n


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
