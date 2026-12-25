"""Chapter XII, S08, TEST (PC, 25 Dec 2026, user: "all black but lets show some gun flashes so it looks more intense and chaotic"): black, the clock runs, gun flashes light the mist between the trees for 1 or 2 frames.
Fair to both accounts: the first flash comes from several places in the same frame, so the picture never says who fired first. No people, no hits. Safe for the eyes: never more than 3 big flashes in any second (checked at the end).
  python -I black_flashes_test_v2.py <folder with flash_*.npy> <van lights on, with the clock .png> <out.mp4>        layers: flash_layers_v2.py. v2: the Mac's darker road (van-far v4), 12 places instead of 7, uneven bursts, stronger light"""
import sys, os, random, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
LD, VAN, OUT = sys.argv[1:4]; HERE = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(HERE, "..", "..", "..", "_kit", "look-v1", "fonts"); font = lambda n, s: ImageFont.truetype(os.path.join(FD, n), s); CB, SE = "CourierPrime-Bold.ttf", "SpecialElite-Regular.ttf"
FPS = 24; END = 25.0; T0 = 2.5; STOP = 12.6; N = int(END * FPS); K_ = {2: 1.6, 3: 2.2, 4: 3.2, 5: 2.8, 6: 2.0, 7: 2.6, 8: 3.4, 9: 2.2, 10: 1.6, 11: 3.4, 12: 3.4, 13: 3.6}
LY = {i: np.load(os.path.join(LD, f"flash_{i}.npy")).astype(np.float32) * k for i, k in K_.items()}
def text(cx, y, t, f, col, space=0.0, glow=False):
    """a layer of type: (rgb, alpha)"""
    w = [f.getlength(c) + space for c in t]; x = cx - (sum(w) - space) / 2; m = Image.new("L", (1920, 1080)); d = ImageDraw.Draw(m)
    for c, k in zip(t, w): d.text((x, y), c, font=f, fill=255); x += k
    a = np.asarray(m, np.float32)[..., None] / 255; g = np.zeros_like(a)
    if glow: g = np.asarray(m.filter(ImageFilter.GaussianBlur(7)), np.float32)[..., None] / 255 * (.55 + .5 * np.random.default_rng(1).random(a.shape).astype(np.float32))
    ys, xs = np.nonzero((a[..., 0] > 0) | (g[..., 0] > .002)); b = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1)); return a[b], np.array(col, np.float32), g[b] * np.array([246, 140, 40], np.float32), b      # only the box round the words: 20 times faster
def put(im, L, al=1.0): a, c, g, b = L; im[b] = (im[b] + g * al) * (1 - a * al) + c * a * al; return im
CLK = [text(960, 178, f"{10 + (50 + m) // 60}.{(50 + m) % 60:02d} PM", font(CB, 78), (255, 206, 138), 8, True) for m in range(21)]
TWO = [text(cx, y, s, font(n, z), c, sp) for cx, k, v in ((500, "THE POLICE CHIEF", "The gang fired first."), (1420, "THE OFFICER IN THE VAN", "The grenade came first.")) for y, s, n, z, c, sp in ((800, k, CB, 27, (165, 170, 163), 4), (846, v, SE, 50, (242, 240, 233), 0))]
SAY = [(0.2, 2.5, "Then the men in the van fired, he said."), (3.0, 5.4, "And the police fired back."), (11.2, 13.6, "From 10.50 to 11.10.")]; SAYL = [(a, b, text(960, 985, s, font(CB, 26), (150, 154, 148))) for a, b, s in SAY]
# ---------------------------------------------------------------- the storm: bursts and single shots, 2 waves, then it thins out
rn = random.Random(1810); ev = {}                              # frame -> {layer: strength}
def shot(t, l, s=1.0):
    f = int(round(t * FPS)); ev.setdefault(f, {}); ev[f][l] = max(ev[f].get(l, 0), s); ev.setdefault(f + 1, {}); ev[f + 1][l] = max(ev[f + 1].get(l, 0), s * .22)
for l in (4, 5, 6, 7): shot(T0 + .25, l, .8)                       # the first: near and far, left and right, in the same frame
def burst(t, l, n, gap=.125, s=1.0):
    for k in range(n): shot(t + k * gap + rn.uniform(-.015, .015), l, s * rn.uniform(.55, 1))
for t, l, n in ((2.92, 5, 3), (3.00, 12, 2), (3.20, 4, 5), (3.40, 9, 1), (3.62, 7, 3), (3.78, 8, 2), (4.02, 11, 4), (4.10, 2, 1), (4.35, 6, 3), (4.52, 5, 5), (4.86, 13, 2), (4.95, 3, 3), (5.05, 4, 3)): burst(t, l, n, rn.choice((.083, .125, .125)))
for t, l, n in ((5.95, 7, 5), (6.12, 8, 3), (6.30, 6, 2), (6.55, 11, 5), (6.70, 4, 4), (6.92, 10, 1), (7.05, 3, 2), (7.18, 12, 4), (7.32, 5, 6), (7.62, 9, 2), (7.75, 2, 1), (7.95, 8, 4), (8.20, 13, 3), (8.42, 7, 3)): burst(t, l, n, rn.choice((.083, .125, .125)))
for t, l, s in ((9.20, 5, .8), (9.33, 5, .5), (10.15, 4, .7), (11.05, 7, .6), (11.18, 7, .35), (STOP, 11, .45)): shot(t, l, s)
van = np.asarray(Image.open(VAN).convert("RGB"), np.float32); FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe" if os.name == "nt" else "ffmpeg"
p = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,noise=c0s=5:c0f=t+u,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709", "-c:v", "libx264", "-crf", "15", "-preset", "fast", "-movflags", "+faststart", "-threads", "6", OUT], stdin=subprocess.PIPE)
small, keep = [], []
for i in range(N):
    t = i / FPS
    if t < T0: im = van.copy()
    else:
        im = np.zeros((1080, 1920, 3), np.float32); e = ev.get(i)
        if e: lin = sum(LY[l] * s for l, s in e.items()); im = ((1 - np.exp(-lin)) ** (1 / 2.2)) * 255; im *= np.array([1.0, .97, .90], np.float32)
        m = min(20, int((t - T0) / (13.6 - T0) * 21)); im = put(im, CLK[m]); al = min(1, max(0, (t - 16.2) / .9))
        if al > 0:
            for L in TWO: im = put(im, L, al)
    for a, b, L in SAYL:
        if a <= t < b: im = put(im, L)
    im = np.clip(im, 0, 255).astype(np.uint8); p.stdin.write(im.tobytes()); g = cv2.resize(im[::2, ::2], (320, 180), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; small.append(np.where(g <= .04045, g / 12.92, ((g + .055) / 1.055) ** 2.4) @ np.array([.2126, .7152, .0722], np.float32))
    if (t >= T0 and i in ev and i - 1 not in ev) or i in (30, 360, 500): keep.append(im[::3, ::3])
p.stdin.close(); print("encode", p.wait(), OUT, N, "frames")
# ---------------------------------------------------------------- the eye check: a big flash = 10 % of full light on more than a quarter of the picture, up and down again
A = np.stack(small); up = [(np.abs(A[i] - A[i - 1]) >= .10).mean() for i in range(1, N)]; big = [i for i, v in enumerate(up, 1) if v > .25 and i > int(T0 * FPS) + 1]; rises = [i for i in big if A[i].mean() > A[i - 1].mean()]; worst = max([sum(1 for r in rises if 0 <= r - q < FPS) for q in rises] or [0])
print("biggest area that jumps: %.0f %%, big flashes: %d, most in any second: %d (limit 3)" % (100 * max(up[int(T0 * FPS) + 1:]), len(rises), worst)); K2 = keep[:24]; cv2.imwrite(os.path.join(LD, "flash_sheet.jpg"), np.vstack([np.hstack([cv2.resize(k[..., ::-1], (480, 270), interpolation=cv2.INTER_AREA) for k in K2[r:r + 6]]) for r in range(0, len(K2) // 6 * 6, 6)]), [1, 90])
