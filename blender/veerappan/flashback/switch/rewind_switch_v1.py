"""Veerappan flashback switch, test (user, 22 Dec 21:35): works from ANY scene, no cassette or log needed.
The film itself is the tape: the present freezes, runs backwards, the year rolls back over the flashback's own shots, and it
plays from the first one. Coming back: fast forward to the very frame we left. Tape look only while it winds, never in a shot.
  python -I rewind_switch_v1.py <out.mp4> [height] [in|back]
"""
import cv2, math, os, subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
cv2.setNumThreads(1)
OUT = sys.argv[1]; H = int(sys.argv[2]) if len(sys.argv) > 2 else 720; PART = sys.argv[3] if len(sys.argv) > 3 else "both"          # in | back: two halves can run side by side
W = H * 16 // 9; K = H / 1080; FPS = 24
F = "S:/ACViO/Veerappan - The Man The Forest Hid/"; B = F + "05 Videos/Blender/"; FB = B + "Flashback 1 v2/"; HERE = os.path.dirname(os.path.abspath(__file__)); MO = os.path.join(HERE, "..", "..", "..", "..")
FONT = os.path.join(MO, "hf-veerappan", "ch10-final", "S07-overlay", "assets", "fonts", "CourierPrime-Bold.ttf")
SRC = dict(cut=F + "10 Exports/Review Drafts/CH01_review_cut_v1.mp4", i08=B + "CH01_I08_talavadi_v1/CH01_I08_talavadi_plate_v1.mp4", i05=B + "CH01_I05_city_night_v1/CH01_I05_city_night_plate_v1.mp4",
           i04=B + "CH01_I04_night_drive_v1/CH01_I04_night_drive_plate_v1.mp4", i02=B + "CH01_I02_farm_from_above_v1/CH01_I02_farm_from_above_plate_v1.mp4",
           s01=FB + "FB1_S01_dam_anim_v2.mp4", s02=FB + "FB1_S02_forest_push_twotone_v1.mp4", s04=FB + "FB1_S04_kaveri_gorge_twotone_v1.mp4", s05=FB + "FB1_S05_village_anim_v2.mp4", s6a=FB + "FB1_S06a_elephants_anim_v2.mp4",
           s06=FB + "FB1_S06_hideout_v4_anim.mp4", s07=FB + "FB1_S07_tusks_anim_v3.mp4", s08=FB + "FB1_S08_checkpost_anim_v2.mp4", s09=F + "05 Videos/Graphics/Flashback 1 v2/Full graphics/FB1_S09_killings-map_plate_v3.mp4")
caps, cache = {}, {}


def fr(s, i):
    i = max(0, int(i)); k = (s, i)
    if k in cache: return cache[k]
    if s not in caps: caps[s] = [cv2.VideoCapture(SRC[s]), -1]
    c, at = caps[s]
    if not 0 <= i - at < 12: c.set(cv2.CAP_PROP_POS_FRAMES, i); at = i
    while True:
        ok, im = c.read(); assert ok, k
        if at == i: break
        at += 1
    caps[s][1] = i + 1; im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA); cache[k] = im
    if len(cache) > 80: cache.pop(next(iter(cache)))
    return im


# ------------------------------------------------------------ the timeline: (shot, frame, tape 0-1, year text, icon, year opacity)
ease = lambda t: (lambda t: t * t * (3 - 2 * t))(min(max(t, 0.), 1.)); T = []; LEAVE = int(197.5 * FPS)          # the farm, at the question
for i in range(36): T.append(("cut", LEAVE - 36 + i, 0, "", "", 0))
for i in range(8): T.append(("cut", LEAVE, .18 + .05 * i, "2000", "pause", ease(i / 4)))
p = LEAVE
for i in range(20): p -= 1.5 * 1.28 ** i if i < 15 else 34; T.append(("cut", max(p, 179 * FPS), .55 + .45 * ease(i / 12), "2000", "rew", 1))     # the question un-types itself
pres = [("i08", 400), ("i05", 360), ("i04", 200), ("i02", 600)]
for s, f0 in pres:
    for i in range(5): T.append((s, f0 - i * 14, 1, "2000", "rew", 1))
# the flashback's own shots, last to first, each with the years it stands for
back = [("s09", 1000, 1998, 1983, 9), ("s06", 300, 1982, 1979, 5), ("s08", 300, 1978, 1975, 5), ("s07", 300, 1974, 1969, 5), ("s6a", 300, 1968, 1962, 6), ("s05", 300, 1961, 1950, 6), ("s04", 240, 1948, 1944, 5), ("s02", 240, 1943, 1939, 5)]
for s, f0, y0, y1, m in back:
    for i in range(m): T.append((s, f0 - i * 14, 1, str(round(y0 + (y1 - y0) * i / (m - 1))), "rew", 1))
for i in range(12): T.append(("s01", 70 * (1 - ease(i / 11)), 1 - .75 * ease(i / 11), str(round(1938 - 4 * ease(i / 8))), "rew", 1))
for i in range(96): T.append(("s01", i, max(0, .25 - i * .035), "1934", "play" if i < 26 else "none", 1))
OUTIN = len(T)
for i in range(30): T.append(("s09", 1010 + i, 0, "9 APRIL 1990", "none", 1))
for i in range(6): T.append(("s09", 1040, .2 + .06 * i, "1990", "pause", 1))
for i in range(20): T.append(("s09", 1040 + min(150, 2 * 1.35 ** i), min(1, .6 + .05 * i), str(1990 + min(10, max(0, i - 6))), "ff", 1))
fwd = pres[::-1]
for j, (s, f0) in enumerate(fwd):
    for i in range(4): T.append((s, f0 - 42 + i * 14, 1, "2000", "ff", 1))
for i in range(16): T.append(("cut", LEAVE - 300 * (1 - ease(i / 15)), 1 - .78 * ease(i / 15), "2000", "ff", 1))
for i in range(60): T.append(("cut", LEAVE + i, max(0, .22 - i * .035), "2000", "play" if i < 26 else "none", 1 - ease((i - 20) / 12)))


# ------------------------------------------------------------ year + icon in the film's date style (gold, inner white, amber halo)
def osd(txt, icon, slide, memo={}):
    key = (txt, icon, round(slide, 2))
    if key in memo: return memo[key]
    q = 2; w, h = int(760 * K * q), int(190 * K * q); m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m); u = K * q; ft = ImageFont.truetype(FONT, round(50 * u)); x0, y0, s = 70 * u, 52 * u, 34 * u
    ic = Image.new("L", (w, h), 0); e = ImageDraw.Draw(ic); tri = lambda x, dr: e.polygon([(x, y0 + s / 2), (x + s * .86, y0), (x + s * .86, y0 + s)] if dr < 0 else [(x + s * .86, y0 + s / 2), (x, y0), (x, y0 + s)], fill=255)   # the logo's triangle
    if icon == "rew": tri(x0, -1); tri(x0 + s * .92, -1)
    if icon == "ff": tri(x0, 1); tri(x0 + s * .92, 1)
    if icon == "play": tri(x0 + s * .46, 1)
    if icon == "pause": e.rectangle((x0 + s * .5, y0, x0 + s * .74, y0 + s), fill=255); e.rectangle((x0 + s * 1.05, y0, x0 + s * 1.29, y0 + s), fill=255)
    x = x0 + slide * 88 * u
    for c in txt: d.text((x, y0 - 5 * u), c, font=ft, fill=255); x += d.textlength(c, font=ft) + 3 * u
    m = Image.fromarray(np.maximum(np.asarray(m), np.asarray(ic).astype(np.float32) * 1).astype(np.uint8)); a = np.asarray(m.resize((w // q, h // q), Image.LANCZOS)).astype(np.float32) / 255
    g = 0.95 * cv2.GaussianBlur(a, (0, 0), 3.0 * K) + 1.15 * cv2.GaussianBlur(a, (0, 0), 7.5 * K); core = cv2.erode(a, np.ones((3, 3))) if K > .6 else a
    memo[key] = (a, np.clip(g, 0, 1), core); return memo[key]


rng = np.random.default_rng(3); yy = np.arange(H, dtype=np.float32); XX, YY = np.meshgrid(np.arange(W, dtype=np.float32), yy)
rad = np.clip(1 - np.hypot((XX - .13 * W) / (.42 * W), (YY - .1 * H) / (.42 * H)), 0, 1)[..., None]


def tape(im, a, t, d):
    """a = 0 clean ... 1 winding. d = direction of the noise bars. No colour smears, blacks stay black."""
    if a <= 0: return im
    dx = cv2.GaussianBlur(np.repeat(rng.normal(0, 1, (H, 1)).astype(np.float32), 3, 1), (0, 0), 5 * K)[:, 1] * 9 * a * K
    im = im.astype(np.float32); bars = np.zeros(H, np.float32)
    for k, (sp, hh) in enumerate(((.021, 44), (.033, 26), (.013, 70))):
        c = ((k * .37 + d * t * sp) % 1.25 - .12) * H; b = np.exp(-((yy - c) / (hh * K * .55)) ** 2) * (a if k else a ** .5); bars = np.maximum(bars, b); dx += b * (34 if k != 2 else 70) * K * np.sin((yy - c) / (hh * K) * 2.2 + k)
    im = cv2.remap(im, XX + dx[:, None], YY + math.sin(t * 2.4) * 2.2 * a * K, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    y = im @ np.array([.114, .587, .299], np.float32); c = cv2.blur(im - y[..., None], (max(3, int(17 * K * a)) | 1, 1)); im = y[..., None] * (1 + .10 * a) + c * (1 - .38 * a)          # softer, paler colour, same blacks
    st = cv2.blur(rng.normal(0, 1, (H, W)).astype(np.float32), (int(46 * K) | 1, 1)) * 6.0; im += (np.clip(st, 0, 1.6) * (bars[:, None] ** 1.3) * 120)[..., None] * np.array([.98, 1, .94], np.float32)
    dr = (rng.random((H, 1)) < .012 * a).astype(np.float32) * np.clip(cv2.blur(rng.normal(0, 1, (H, W)).astype(np.float32), (int(120 * K) | 1, 1)) * 12, 0, 1); im += dr[..., None] * 80 * a
    return np.clip(im, 0, 255)


enc = subprocess.Popen(["C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
    "-c:v", "libx264", "-threads", "1", "-crf", "16", "-preset", "medium", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", OUT], stdin=subprocess.PIPE)
prev = None; slide = 0.; sheet = []; pick = {20, 40, 52, 62, 70, 82, 96, 112, 126, 136, 150, 200, OUTIN + 20, OUTIN + 42, OUTIN + 54, OUTIN + 62, OUTIN + 85, OUTIN + 125}
for t, (s, f, a, txt, icon, op) in enumerate(T):
    if (PART == "in" and t >= OUTIN) or (PART == "back" and t < OUTIN): continue
    im = fr(s, f); d = -1 if icon in ("rew",) else 1
    if a > .5 and prev is not None and t != OUTIN: im = cv2.addWeighted(im, .72, prev, .28, 0)
    prev = im; x = tape(im, a, t, d).astype(np.float32)
    want = 0. if icon == "none" else 1.; slide = want if (T[t - 1][3] == "" or t == OUTIN or icon in ("pause",)) else slide + (want - slide) * .28
    if txt and op > 0:
        A, G, C = osd(txt, icon, slide if abs(slide - want) > .01 else want); h, w = A.shape; x *= 1 - .45 * op * rad; r = x[:h, :w]
        r = r + (G * op)[..., None] * np.array([26, 120, 235], np.float32) * .62; r = r * (1 - (A * op)[..., None]) + (A * op)[..., None] * np.array([150, 208, 255], np.float32); r += (C * op)[..., None] * np.array([26, 14, 0], np.float32); x[:h, :w] = np.minimum(r, 255)
    x = np.clip(x, 0, 255).astype(np.uint8); enc.stdin.write(x.tobytes())
    if t in pick: sheet.append(cv2.resize(x, (640, 360), interpolation=cv2.INTER_AREA))
enc.stdin.close(); assert enc.wait() == 0
cv2.imwrite(OUT[:-4] + "_sheet.jpg", np.vstack([np.hstack(sheet[i:i + 3]) for i in range(0, len(sheet), 3)])); print(len(T), "frames", round(len(T) / FPS, 1), "s, back starts at", round(OUTIN / FPS, 1), "s")
