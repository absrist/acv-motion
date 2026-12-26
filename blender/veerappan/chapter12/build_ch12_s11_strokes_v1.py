"""Veerappan XII S11 (PC, 27 Dec 2026): a sheet of paper, 338 pencil strokes in bundles of 5, then "338, by 1 report". No Blender: numpy + OpenCV, 24 fps, 1920x1080.
  build_ch12_s11_strokes_v1.py still <out.png> <second> [second ...]      a sheet of test pictures
  build_ch12_s11_strokes_v1.py film <out.mp4> [seconds]                   the clip (16 s)
The hand starts slowly, runs, and gets slow again at the end; the camera starts low and close at the first bundle and pulls back until the whole sheet is there. Same paper, desk and light as the kit's newspaper pages (_kit/acv_news.py)."""
import sys, os, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); MOT = os.path.abspath(os.path.join(HERE, "..", "..", "..")); FF = os.path.abspath(os.path.join(MOT, "..", "bin", "ffmpeg.exe" if os.name == "nt" else "ffmpeg"))
PACK = os.environ.get("ACV_OVERLAYS") or (r"E:/Overlays" if os.name == "nt" else os.path.expanduser("~/Documents/ACV-CLAUDE-Tools/overlays")); TX = os.path.join(PACK, "Resource Boy - Crumpled Paper Textures"); FT = os.path.join(MOT, "_kit", "look-v1", "fonts")
W, H = 4200, 3300; BW, BH = 7000, 4900; OX, OY = (BW - W) // 2, (BH - H) // 2; N = 338; FPS = 24; rng = np.random.default_rng(338); smooth = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
MX, MY, PITCH, ROW, GAP, TALL = 420, 250, 497, 209, 74, 146          # margins, bundle to bundle, row to row, stroke to stroke, stroke height

def paper():
    im = Image.open(os.path.join(TX, "03.jpg")); im.draft("L", (3450, 5000)); im = im.convert("L").rotate(90, expand=True); s = H / im.height; im = im.resize((int(im.width * s) + 1, H), Image.LANCZOS).crop((0, 0, W, H)) if im.width * s >= W else im.resize((W, int(im.height * W / im.width) + 1), Image.LANCZOS).crop((0, 0, W, H))
    g = np.asarray(im).astype(np.float32) / 255; sh = (g - g.mean()) * 1.55; yy, xx = np.mgrid[0:H, 0:W]; e = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy)).astype(np.float32); age = np.clip(1 - e / 260, 0, 1) ** 2
    o = np.array([219, 210, 190], np.float32) * (1 + sh[..., None]) * (1 - .10 * age[..., None]) - np.array([0, 6, 18], np.float32) * age[..., None]; f = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.1); return o + (f * 4.4)[..., None]
def desk():
    im = Image.open(os.path.join(TX, "88.jpg")); im.draft("L", (3450, 5000)); im = im.convert("L").rotate(90, expand=True); im = im.resize((BW, int(im.height * BW / im.width) + 1), Image.LANCZOS); im = im.crop((0, 0, BW, min(BH, im.height))).resize((BW, BH))
    g = cv2.GaussianBlur(np.asarray(im).astype(np.float32) / 255, (0, 0), 8); g = (g - g.min()) / max(1e-6, g.max() - g.min()); return np.array([9, 14, 13], np.float32) + g[..., None] * np.array([26, 34, 31], np.float32)
def edge():      # the sheet's mask with a slightly uneven edge, on the big table
    m = np.zeros((BH, BW), np.float32); y, x = np.mgrid[0:BH, 0:BW].astype(np.float32); n = cv2.resize(cv2.GaussianBlur(rng.normal(0, 1, (BH // 8, BW // 8)).astype(np.float32), (0, 0), 2.2), (BW, BH), interpolation=cv2.INTER_CUBIC); n = n / n.std() * 5.0; d = np.minimum(np.minimum(x - OX, OX + W - x), np.minimum(y - OY, OY + H - y)) + n; return np.clip(d / 3 + .5, 0, 1)

def plan():      # every stroke: 2 ends, its curve, width, pressure and when it's drawn
    S = []
    for i in range(N):
        b, k = divmod(i, 5); r, c = divmod(b, 7); x0 = OX + MX + c * PITCH + rng.normal(0, 9) + 6 * math.sin(r * 1.7); y0 = OY + MY + r * ROW + rng.normal(0, 5) + 7 * math.sin(c * .9 + r)
        if k == 0: bx, by, lean = x0, y0, rng.normal(9, 4)
        if k < 4: a = (bx + k * GAP + lean + rng.normal(0, 4), by + rng.normal(0, 7)); z = (bx + k * GAP - lean + rng.normal(0, 4), by + TALL + rng.normal(0, 9))
        else: a = (bx - 52 + rng.normal(0, 7), by + TALL * .80 + rng.normal(0, 8)); z = (bx + 3 * GAP + 56 + rng.normal(0, 8), by + TALL * .17 + rng.normal(0, 8))
        S.append([a, z, rng.normal(0, 3.2), rng.normal(0, 1.6), rng.uniform(6.2, 7.6), rng.uniform(.50, .64)])
    i = np.arange(N); v = 7 + 64 * smooth(2, 46, i) * (1 - .965 * smooth(215, 333, i)); d = 1 / v; d[-3:] = (.40, .46, .56); t = np.cumsum(d) - d[0]; t = np.where(i < N - 3, t * (8.35 / t[N - 4]), 0); t[-3:] = t[N - 4] + np.cumsum(d[-3:]); t += .30
    for s, a, b in zip(S, t, np.append(t[1:], t[-1] + .5)): s += [float(a), float(np.clip((b - a) * .8, .035, .20))]
    return S
def stroke(s, G):      # its darkness on the paper: (box, alpha, place along the stroke)
    (x0, y0), (x1, y1), c1, c2, w, pr = s[:6]; L = math.hypot(x1 - x0, y1 - y0); dx, dy = (x1 - x0) / L, (y1 - y0) / L; p = 24; bx = (int(min(x0, x1)) - p, int(min(y0, y1)) - p, int(max(x0, x1)) + p, int(max(y0, y1)) + p); Y, X = np.mgrid[bx[1]:bx[3], bx[0]:bx[2]].astype(np.float32); u = ((X - x0) * dx + (Y - y0) * dy) / L; q = -(X - x0) * dy + (Y - y0) * dx; uc = np.clip(u, 0, 1)
    q = q - c1 * np.sin(math.pi * uc) - c2 * np.sin(2 * math.pi * uc); over = np.maximum(np.maximum(-u, u - 1), 0) * L; r = np.sqrt(q * q + over * over); ww = w * (.80 + .30 * np.sin(math.pi * np.clip(uc * .9 + .08, 0, 1))); core = 1 - smooth(ww - 3.0, ww + 2.2, r); g = G[bx[1]:bx[3], bx[0]:bx[2]]
    dark = np.clip((pr + .26 - .22 * uc - g) * 3.2 + .35, 0, 1) * (.72 + .28 * (1 - r / (ww + 3))); return bx, core * np.clip(dark, 0, 1) * .93, u
def letters(tx, size, x, y, font="SpecialElite"):
    f = [n for n in os.listdir(FT) if font.lower() in n.lower().replace("-", "").replace(" ", "")]; F = ImageFont.truetype(os.path.join(FT, f[0]), size); O = []
    for k, c in enumerate(tx):
        w = F.getlength(c); 
        if c != " ": im = Image.new("L", (int(w) + 80, int(size * 1.5))); ImageDraw.Draw(im).text((40, 20), c, font=F, fill=255); O.append((int(x) - 40, int(y) - 20, np.asarray(im).astype(np.float32) / 255))
        else: O.append(None)
        x += w + size * .035
    return O

KEY = [(0.0, (OX + MX + 330, OY + MY + 120), 2250, 50, -13), (3.2, (OX + 1500, OY + MY + 560), 3750, 37, -8), (6.6, (OX + 2010, OY + 1180), 5600, 20, -3), (9.9, (OX + 2100, OY + 1535), 7300, 7, .4), (16.0, (OX + 2100, OY + 1550), 7120, 4, 1.0)]
def track(t):      # smooth path through the keys (monotone cubic, so nothing overshoots)
    T = np.array([k[0] for k in KEY]); V = np.array([[*k[1], math.log(k[2]), k[3], k[4]] for k in KEY], np.float64); h = np.diff(T); d = np.diff(V, axis=0) / h[:, None]; m = np.zeros_like(V); m[0] = d[0] * .35; m[-1] = d[-1]
    for j in range(1, len(T) - 1): w1, w2 = 2 * h[j] + h[j - 1], h[j] + 2 * h[j - 1]; m[j] = np.where(d[j - 1] * d[j] > 0, (w1 + w2) / (w1 / np.where(d[j - 1] == 0, 1e-9, d[j - 1]) + w2 / np.where(d[j] == 0, 1e-9, d[j])), 0)
    t = min(max(t, 0), T[-1]); j = min(int(np.searchsorted(T, t, "right")) - 1, len(T) - 2); u = (t - T[j]) / h[j]; v = (2 * u**3 - 3 * u**2 + 1) * V[j] + (u**3 - 2 * u**2 + u) * h[j] * m[j] + (-2 * u**3 + 3 * u**2) * V[j + 1] + (u**3 - u**2) * h[j] * m[j + 1]; return v[0], v[1], math.exp(v[2]), math.radians(v[3]), math.radians(v[4])
def homography(t, k, FO=2600):
    tx, ty, d, th, ph = track(t); C = np.array([tx + d * math.sin(ph) * math.sin(th), ty + d * math.cos(ph) * math.sin(th), d * math.cos(th)]); f = (np.array([tx, ty, 0]) - C) / d; r = np.array([math.cos(ph), -math.sin(ph), 0]); y = np.array([math.sin(ph), math.cos(ph), 0]); dn = y - (y @ f) * f; dn /= np.linalg.norm(dn)
    M = np.array([[r[0], r[1], -C @ r], [dn[0], dn[1], -C @ dn], [f[0], f[1], -C @ f]]); return np.array([[FO * k, 0, 960 * k], [0, FO * k, 540 * k], [0, 0, 1]]) @ M, d
YY, XX = np.mgrid[0:1080, 0:1920].astype(np.float32)
def rad(cx, cy, rx, ry): return np.sqrt(((XX / 1920 - cx) / rx) ** 2 + ((YY / 1080 - cy) / ry) ** 2)
def lamp():
    r = rad(.38, .30, .70, .80); c0, c1, c2 = np.array([255, 250, 240.]), np.array([40, 32, 22.]), np.array([14, 10, 6.]); a = np.interp(r, [0, .55, 1], [0, .10, .42]); col = np.stack([np.interp(r, [0, .55, 1], [c0[i], c1[i], c2[i]]) for i in range(3)], -1) / 255; mul = 1 - a[..., None] * (1 - col); w = np.interp(rad(.40, .32, .60, .60), [0, .7], [.32, 0])[..., None]; v = np.interp(rad(.5, .48, .707, .707), [.48, 1.0], [0, .62])[..., None]; return mul.astype(np.float32), w.astype(np.float32), v.astype(np.float32)
LM = lamp(); WARM = np.array([255, 214, 160], np.float32) / 255
def shade(im, f):      # the kit's light: warm soft light, darker away from the lamp, dark corners, grain
    x = im / 255; sl = np.where(WARM > .5, x + (2 * WARM - 1) * (np.sqrt(np.clip(x, 0, 1)) - x), x); x = x + (sl - x) * LM[1]; x = x * LM[0]; x = x * (1 - LM[2]); r = np.random.default_rng(1000 + f); g = cv2.GaussianBlur(r.normal(0, 1, (1080, 1920)).astype(np.float32), (0, 0), .75); lum = x.mean(-1, keepdims=True); return np.clip(x + (g / g.std() * .017)[..., None] * (.35 + 1.1 * lum), 0, 1)

class Sheet:
    def __init__(s):
        s.tab = desk(); m = edge(); sh = cv2.GaussianBlur(cv2.resize(m, (BW // 8, BH // 8), interpolation=cv2.INTER_AREA), (0, 0), 22); sh = cv2.warpAffine(cv2.resize(sh, (BW, BH)), np.float32([[1, 0, 25], [0, 1, 95]]), (BW, BH)); s.tab *= (1 - .78 * sh)[..., None]; p = np.zeros((BH, BW, 3), np.float32); p[OY:OY + H, OX:OX + W] = paper(); s.tab = (s.tab * (1 - m[..., None]) + p * m[..., None]).clip(0, 255); del p
        n = cv2.GaussianBlur(rng.normal(0, 1, (BH, BW)).astype(np.float32), (0, 0), 1.5); n2 = cv2.GaussianBlur(rng.normal(0, 1, (BH, BW)).astype(np.float32), (0, 0), 4.0); s.G = np.clip(.5 + .17 * n / n.std() + .10 * n2 / n2.std(), 0, 1); s.S = plan(); s.at = 0; s.tab = s.tab.astype(np.uint8); s.keep = None
        base = OY + 2520; T0 = s.S[-1][6] + .75; s.L = [(q, T0 + k * .17) for k, q in enumerate(letters("338", 330, OX + MX - 20, base))]; s.L += [(q, T0 + .95 + k * .075 + .05 * (k > 2)) for k, q in enumerate(letters("by 1 report", 150, OX + MX + 760, base + 128))]; s.li = 0
    def lay(s, bx, a, col): r = s.tab[bx[1]:bx[3], bx[0]:bx[2]].astype(np.float32); s.tab[bx[1]:bx[3], bx[0]:bx[2]] = (r * (1 - a[..., None]) + np.array(col, np.float32) * a[..., None]).clip(0, 255).astype(np.uint8)
    def to(s, t):      # draws everything up to second t
        if s.keep: bx, old = s.keep; s.tab[bx[1]:bx[3], bx[0]:bx[2]] = old; s.keep = None
        while s.at < N:
            q = s.S[s.at]
            if t < q[6]: break
            bx, a, u = stroke(q, s.G)
            if t >= q[6] + q[7]: s.lay(bx, a, (52, 50, 49)); s.at += 1; continue
            s.keep = (bx, s.tab[bx[1]:bx[3], bx[0]:bx[2]].copy()); s.lay(bx, a * (u < (t - q[6]) / q[7]), (52, 50, 49)); break
        while s.li < len(s.L) and t >= s.L[s.li][1]:
            q = s.L[s.li][0]; s.li += 1
            if q: x, y, a = q; g = s.G[y:y + a.shape[0], x:x + a.shape[1]]; s.lay((x, y, x + a.shape[1], y + a.shape[0]), a * np.clip(1.25 - .45 * g, .7, .96), (30, 27, 23))
    def shot(s, f):
        t = f / FPS; s.to(t); Hm, d = homography(t, 2); im = cv2.warpPerspective(s.tab, Hm, (3840, 2160), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); im = cv2.resize(im, (1920, 1080), interpolation=cv2.INTER_AREA).astype(np.float32); H1, _ = homography(t, 1); I = np.linalg.inv(H1); zi = I[2, 0] * XX + I[2, 1] * YY + I[2, 2]; coc = np.abs(zi - 1 / d) * 2600 * 26.0      # blur in px away from the focus
        a1 = np.clip(coc / 2.2, 0, 1)[..., None]; a2 = np.clip((coc - 2.2) / 5.0, 0, 1)[..., None]; b1 = cv2.GaussianBlur(im, (0, 0), 2.0); im = im + (b1 - im) * a1
        if a2.max() > 0: b2 = cv2.GaussianBlur(im, (0, 0), 5.5); im = im + (b2 - im) * a2
        return shade(im, f)

if __name__ == "__main__":
    cv2.setNumThreads(int(os.environ.get("THREADS", "4"))); mode, out, rest = sys.argv[1], sys.argv[2], sys.argv[3:]; P = Sheet(); print("strokes", len(P.S), "last one at", round(P.S[-1][6], 2), "s; text from", round(P.L[0][1], 2), "to", round(P.L[-1][1], 2), flush=True)
    if mode == "still":
        R = [cv2.resize((P.shot(round(float(t) * FPS)) * 255).astype(np.uint8), (960, 540), interpolation=cv2.INTER_AREA) if len(rest) > 1 else (P.shot(round(float(t) * FPS)) * 255).astype(np.uint8) for t in rest]; n = 2 if len(R) > 1 else 1; R += [np.zeros_like(R[0])] * (-len(R) % n); Image.fromarray(np.vstack([np.hstack(R[i:i + n]) for i in range(0, len(R), n)])).save(out)
    else:
        n = round(float(rest[0] if rest else 16) * FPS); p = subprocess.Popen([FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", "1920x1080", "-r", "24", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709", "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-movflags", "+faststart", "-threads", "4", out], stdin=subprocess.PIPE)
        for f in range(n): p.stdin.write((P.shot(f) * 65535).astype(np.uint16).tobytes()); f % 48 or print("frame", f, flush=True)
        p.stdin.close(); print("DONE", n, "frames, ffmpeg", p.wait())
