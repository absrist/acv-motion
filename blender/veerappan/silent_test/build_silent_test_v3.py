"""Version 3 of the silent test: the words and the length of version 2, but every picture moves (PC, 27 Dec 2026, night). Pictures: v3_pictures.py.
  python build_silent_test_v3.py plan [Part ...]      every line found? how long each picture stands, how much of its clip is used
  python build_silent_test_v3.py clips [name ...]     small working clips (1040x586, 24 fps) for all pictures that are used; only what's missing or older than its source
  python build_silent_test_v3.py sheets [Part ...]    contact sheets: each picture with its line, taken from the middle of its time
  python build_silent_test_v3.py part <Part>          renders <Part>.mp4
  python build_silent_test_v3.py join <out.mp4>
Right column: running time, the picture's number in its chapter's shot list, and "test" (small rough preview) or "sketch" (a drawing, nothing built yet)."""
import os, re, sys, glob, json, subprocess, functools; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_silent_test_v1 as B, v2_changes, v3_pictures as N
import numpy as np, cv2
from PIL import Image, ImageDraw
from concurrent.futures import ThreadPoolExecutor
F, X = B.F, B.X; PW, PH, W, HH, FPS, BW, BH = B.PW, B.PH, B.W, B.HH, B.FPS, B.BW, B.BH; O = N.S + "v3/"; WC = O + "clips/"; B.PARTS = O + "parts"; B.SHEETS = O + "sheets"; B.C = O + "stills/"
for d in (WC, B.PARTS, B.SHEETS, B.C): os.makedirs(d, exist_ok=True)
B.key = lambda p: B.C + B.hashlib.md5(p.encode()).hexdigest()[:12] + ".png"
MRE = re.compile(r"M:(\w+)@([\d.]+)(?:-([\d.]+))?(?:\*([\d.]+))?(!)?$"); SLD = re.compile(r"S:(\w+)~([\d.]+),([\d.]+),([\d.]+)>([\d.]+),([\d.]+),([\d.]+)(\^)?$"); ORE = re.compile(r"(\w+)@([\d.]+)$")
def parse(p):                       # (clip, second or None, fraction or None, speed or None, own speed, plays up to this second)
    m = MRE.match(p)
    if m: return m[1], float(m[2]), None, float(m[4]) if m[4] else None, bool(m[5]), float(m[3]) if m[3] else None
    m = ORE.match(p)
    if m and m[1] in N.MOV: return m[1], None, float(m[2]), None, False, None
wc = lambda n: WC + (n if n.islower() else "T_" + n) + ".mp4"          # Windows: door.mp4 and DOOR.mp4 are the same file
def ends(n):
    """(first, last) second at which a clip has its full brightness: a page that fades out is held before the fade"""
    f = wc(n); j = f + ".ends"
    if os.path.exists(j) and os.path.getmtime(j) > os.path.getmtime(f): return json.load(open(j))
    v = cv2.VideoCapture(f); N_ = int(v.get(7)); P = []; T = []
    for i in range(N_):
        if not v.grab(): break
        if i % 4 == 0 or i == N_ - 1: ok, im = v.retrieve(); P.append(float(np.percentile(cv2.cvtColor(cv2.resize(im, (260, 146), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY), 99.6))); T.append(i / 24)
    P, T = np.array(P), np.array(T); D = T[-1]; mid = P[(T > min(2.5, D * .3)) & (T < D - min(2.6, D * .3))]; r = [0.0, D]
    if len(mid) > 3:
        hi = np.median(mid[-8:]); lo = np.median(mid[:8])
        if P[-1] < .6 * hi and hi > 12: r[1] = float(T[np.where(P >= .95 * hi)[0][-1]])
        if P[0] < .6 * lo and lo > 12: r[0] = float(T[np.where(P >= .95 * lo)[0][0]])
    json.dump(r, open(j, "w")); return r
def length(n):
    v = cv2.VideoCapture(wc(n)); k = int(v.get(7)); v.release(); return k / 24
def segs(k):                        # [start, end, picture, first words, number]
    T = B.timed(k); E = T[-1][1]
    S = [(0, E, "M:C@0", "")] if k == "I" else B.segs0(k); out = []; TT = [x[0] for x in T if x[2]]
    def cut(a, b, p, l, nr, tight):
        m = [t for t in TT if a + 4 < t < b - 4]
        if b - a > 13.5 and m and p[:2] in ("G:", "S:") and p[-1] != "^" and "~" not in p: t = min(m, key=lambda q: abs(q - (a + b) / 2)); cut(a, t, p, l, nr, tight); cut(t, b, p, next(x[2] for x in T if x[0] == t), nr, not tight)
        else: out.append([a, b, p + ("^" if tight else ""), l, nr])
    for s, nr in zip(S, N.NUM[k]): cut(*s, nr, False)
    return out
def make(n):
    o = wc(n); L = N.MOV[n]; t = o + ".tmp.mp4"
    if L[0][:2] in ("1:", "2:"):
        fr = [f for f in sorted(glob.glob(L[0][2:] + "/f_*.png")) if os.path.getsize(f)]
        if not fr: return n, "NO FRAMES"
        if os.path.exists(o) and os.path.getmtime(o) > os.path.getmtime(fr[-1]) and abs(length(n) * 24 - len(fr) * int(L[0][0])) < 4: return n, ""
        st = int(L[0][0]); open(o + ".txt", "w").write("".join(f"file '{f}'\nduration {st / 24:.7f}\n" for f in fr)); a = ["-r", str(24 // st), "-f", "concat", "-safe", "0", "-i", o + ".txt"]
        fc = f"[0:v]setpts=N/{24 // st}/TB," + ("scale=640:360,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=fdiff:scd_threshold=6," if st == 2 else "") + "scale=1040:586:flags=bicubic:out_color_matrix=bt709:out_range=tv,format=yuv420p[v]"
    else:
        for f in L:
            if not os.path.exists(f): return n, "MISSING " + f
        if os.path.exists(o) and os.path.getmtime(o) > max(map(os.path.getmtime, L)): return n, ""
        a = [q for f in L for q in ("-i", f)]; fc = "[0:v]fps=24,scale=1040:586:in_color_matrix=bt709:flags=bicubic+accurate_rnd+full_chroma_int,format=gbrp[b0]"
        for i in range(1, len(L)): fc += f";[{i}:v]fps=24,scale=1040:586:in_color_matrix=bt709,format=gbrap[l{i}];[b{i - 1}][l{i}]overlay=format=gbrp:eof_action=pass[b{i}]"
        fc += f";[b{len(L) - 1}]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]"
    r = subprocess.run([B.FF, "-v", "error", "-y", "-threads", "2", *a, "-filter_complex", fc, "-map", "[v]", "-an", "-r", "24", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-bf", "0", "-g", "12", "-threads", "3", "-colorspace", "bt709", t], capture_output=True, text=True)
    if r.returncode: return n, r.stderr[:300]
    os.replace(t, o); return n, f"ok {length(n):.1f} s"
class Mov:                          # a clip that plays while its picture stands
    def __init__(s, p, L, prev=None):
        n, sec, fr, sp, own, to = parse(p); s.n = n; s.v = cv2.VideoCapture(wc(n)); s.N = int(s.v.get(7)); D = (s.N - 1) / 24; assert s.N > 1, n; E0, E1 = ends(n) if fr is not None else (0, D); D = min(D, E1, to or 1e9)
        s.a = sec if fr is None else max(0, min(fr * D - min(2., L * .35), max(0, D - L)) if N.MOV[n][0].find("/Pages/") < 0 else fr * D - min(2., L * .35)); s.a = min(max(s.a, E0 if fr is not None and fr > .14 else 0), D)
        av = D - s.a; s.sp = sp or (1. if own or L <= av + .3 else max(.6, av / L)); s.cont = False
        if prev is not None and isinstance(prev, Mov) and prev.n == n:
            q = min(prev.a + prev.L * prev.sp, D)
            if abs(q - s.a) < (1.2 if fr is None else 3) and q + L * s.sp <= D + 1: s.a = q; s.cont = True
        s.L = L; s.D = D; s.i = -1; s.f = None
    def at(s, t):
        x = s.a + t * s.sp; k = min(int(x * 24 + 1e-6), s.N - 1, int(s.D * 24 + .5))
        if s.i < 0 or k < s.i: s.v.set(1, k); s.i = k - 1
        while s.i < k:
            ok, f = s.v.read(); s.i += 1
            if ok: s.f = f[:PH, :PW]
        ov = x - s.D
        if ov > 0: z = 1 + min(.05, .0045 * ov); return cv2.warpAffine(s.f, np.float32([[z, 0, PW / 2 * (1 - z)], [0, z, PH / 2 * (1 - z)]]), (PW, PH), flags=cv2.INTER_LINEAR)
        return s.f
class Still:                        # "=" behind the name: it stands without any push (letters lie on it)
    def __init__(s, p, L, i): s.fix = p[-1] == "="; p = p.rstrip("="); B.grab(p); s.im = cv2.imread(B.key(p)); s.L = L; s.odd = i % 2; s.cont = False
    def at(s, t):
        u = min(max(t / max(s.L, .1), 0), 1); amt = 0 if s.fix else min(.05, .0045 * s.L); z = 1 + amt * (1 - u if s.odd else u); q = PW / BW * z
        return cv2.warpAffine(s.im, np.float32([[q, 0, PW / 2 - BW / 2 * q], [0, q, PH / 2 - BH / 2 * q]]), (PW, PH), flags=cv2.INTER_LINEAR)
class Slide:                        # "S:still~x,y,w>x,y,w": the camera slides over a big still (middle and width as a part of the picture)
    def __init__(s, p, L):
        m = SLD.match(p); s.k = [float(m[i]) for i in range(2, 8)]; s.L = L; s.cont = False; im = cv2.imread(X.STILL[m[1]]); h, w = im.shape[:2]; q = min(1, 2 * PW / min(s.k[2], s.k[5]) / w); s.im = cv2.resize(im, None, fx=q, fy=q, interpolation=cv2.INTER_AREA) if q < 1 else im
    def at(s, t):
        x = min(max(t / max(s.L, .1), 0), 1); r = .16; u = x * x / (2 * r * (1 - r)) if x < r else (x - r / 2) / (1 - r) if x < 1 - r else 1 - (1 - x) ** 2 / (2 * r * (1 - r)); a, b = s.k[:3], s.k[3:]; w = a[2] * (b[2] / a[2]) ** u; h, W_ = s.im.shape[:2]
        cx, cy = [(a[i] + (b[i] - a[i]) * u) for i in (0, 1)]; z = PW / (w * W_); hh = PH / (z * h); cx = min(max(cx, w / 2), 1 - w / 2); cy = min(max(cy, hh / 2), 1 - hh / 2) if hh < 1 else .5
        return cv2.warpAffine(s.im, np.float32([[z, 0, PW / 2 - cx * W_ * z], [0, z, PH / 2 - cy * h * z]]), (PW, PH), flags=cv2.INTER_AREA if z < .7 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
class Over:                         # a date layer or typed letters that lie over the picture from second a to b
    def __init__(s, a, b, w):
        s.a, s.b = a, b; s.c = {}; s.n = 0
        if w[:2] == "D:":
            n = w[2:]; f = lay(n); o = O + "over/" + n + ".png"; os.makedirs(O + "over", exist_ok=True)
            if not os.path.exists(o) or os.path.getmtime(o) < os.path.getmtime(f): subprocess.run([B.FF, "-v", "error", "-y", "-ss", "2", "-i", f, "-frames:v", "1", "-pix_fmt", "rgba", o], check=True)
            i = cv2.imread(o, cv2.IMREAD_UNCHANGED).astype(np.float32); al = i[:, :, 3:] / 255; s.c[0] = s.crop(cv2.resize(i[:, :, :3] * al, (PW, PH), interpolation=cv2.INTER_AREA), cv2.resize(al, (PW, PH), interpolation=cv2.INTER_AREA)); s.t = None
        elif w[:2] == "L:":         # a typed layer: it plays (24 fps, *speed), then its last picture stands
            n, _, sp = w[2:].partition("*"); s.sp = float(sp or 1); s.t = None; s.L = []; pr = subprocess.Popen([B.FF, "-v", "error", "-i", N.TY + n + ".mov", "-vf", f"scale={PW}:{PH}:flags=area,format=rgba", "-f", "rawvideo", "-"], stdout=subprocess.PIPE); old = None
            while len(q := pr.stdout.read(PW * PH * 4)) == PW * PH * 4:
                if q != old: i = np.frombuffer(q, np.uint8).reshape(PH, PW, 4); al = i[:, :, 3:].astype(np.float32) / 255; c = i[:, :, 2::-1].astype(np.float32) * al; it = s.crop(c, al) if al.max() > .004 else None; old = q
                s.L.append(it)
            assert s.L, n
        else: s.t, x, y, z, s.al, *e_ = w[2:].split("|"); s.x, s.y, s.f = float(x) * PW, float(y) * PH, B.FT("SpecialElite-Regular.ttf" if e_ else "CourierPrime-Bold.ttf", round(float(z) * PW / 1920)); s.n = len(s.t)
    L = None
    def crop(s, c, al): al = al if al.ndim == 2 else al[:, :, 0]; r = np.where(al.max(1) > .004)[0]; q = np.where(al.max(0) > .004)[0]; y0, y1, x0, x1 = r[0], r[-1] + 1, q[0], q[-1] + 1; return y0, y1, x0, x1, c[y0:y1, x0:x1], al[y0:y1, x0:x1, None]
    def put(s, v, t):
        if not s.a <= t < s.b: return v
        if s.L is not None:
            it = s.L[min(int((t - s.a) * s.sp * 24 + 1e-6), len(s.L) - 1)]
            if it is None: return v
            y0, y1, x0, x1, c, al = it; q = min(1, (s.b - t) / .3); v = v.copy(); r = v[y0:y1, x0:x1].astype(np.float32); v[y0:y1, x0:x1] = np.clip(r * (1 - al * q) + c * q, 0, 255).astype(np.uint8); return v
        k = min(s.n, int((t - s.a) * 15) + 1) if s.t else 0; q = min(1, (s.b - t) / .3, 1 if s.t else (t - s.a) / .3 + .01)
        if k not in s.c:
            i = Image.new("L", (PW, PH), 0); L = s.f.getlength(s.t); ImageDraw.Draw(i).text((s.x - (L / 2 if s.al == "m" else 0), s.y), s.t[:k], font=s.f, fill=255, anchor="lm"); m = np.asarray(i).astype(np.float32) / 255; sh = np.clip(cv2.GaussianBlur(m, (0, 0), 5) * 2.2, 0, .72); al = m + sh * (1 - m); s.c[k] = s.crop(m[..., None] * np.float32([225, 232, 235]), al)
        y0, y1, x0, x1, c, al = s.c[k]; v = v.copy(); r = v[y0:y1, x0:x1].astype(np.float32); v[y0:y1, x0:x1] = np.clip(r * (1 - al * q) + c * q, 0, 255).astype(np.uint8); return v
lay = lambda n: N.G + ("ENDING v1" if n[:6] == "ENDING" else n.split("_")[0] + " v1") + f"/Overlays/{n}_dates_v1.mov"
def overs(k, S):
    T = [x for x in B.timed(k) if x[2]]; out = []
    for l, off, dur, w in N.OVER.get(k, []):
        if w[:2] == "L:" and not os.path.exists(N.TY + w[2:].partition("*")[0] + ".mov"): print("LAYER MISSING", k, w[2:], flush=True); continue
        if w[:2] == "D:" and not os.path.exists(lay(w[2:])): print("LAYER MISSING", k, w[2:], flush=True); continue
        h = [x for x in T if x[2].startswith(l)]; assert len(h) == 1, (k, l, len(h)); a = h[0][0]; e = next(z[1] for z in S if z[0] - .01 <= a < z[1] - .01); out.append(Over(a + off, min(e, a + off + dur) if dur and w[:2] in ("D:", "L:") else a + off + dur if dur else e, w))
    return out
def pic(S, i, prev): a, b, p = S[i][:3]; return Mov(p, b - a, prev) if parse(p) else Slide(p, b - a) if SLD.match(p) else Still(p, b - a, i)
def label(p): m = parse(p); return "sketch" if p[:2] == "G:" else "test" if (m and m[0] in N.TEST) or (p[:2] == "S:" and "/b/" in N.STILL.get(re.split(r"[~^=]", p[2:])[0], "")) else ""
def render(k):
    T = B.timed(k); S = segs(k); OV = overs(k, S); D = T[-1][1]; a0 = B.start(k); n0, n1 = round(a0 * FPS), round((a0 + D) * FPS); FT = B.FT; ft = FT("CourierPrime-Bold.ttf", 30); fs = FT("CourierPrime-Bold.ttf", 26); fr = FT("SpecialElite-Regular.ttf", 38); fl = FT("CourierPrime-Bold.ttf", 13); fn = FT("CourierPrime-Bold.ttf", 17); ftm = FT("CourierPrime-Bold.ttf", 22); ch, nm = B.NAME[k]; out = B.PARTS + f"/{k}.mp4"
    pr = subprocess.Popen([B.FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-g", "48", "-threads", "3", "-movflags", "+faststart", out + ".tmp.mp4"], stdin=subprocess.PIPE)
    base = np.zeros((HH, W, 3), np.uint8); i = Image.fromarray(base); d = ImageDraw.Draw(i)
    if ch: d.text((60, 40), ch, font=fr, fill=(150, 152, 150), anchor="mm")
    y = 72 if ch else 34
    for l in B.wrap(nm, fl, 112): d.text((60, y), l, font=fl, fill=(110, 112, 110), anchor="mm"); y += 17
    base = np.asarray(i).copy(); si = -1; ti = 0; ltxt = strip = lsec = tm = card = cur = old = None; tag = np.zeros((52, 120, 3), np.uint8)
    if ch: i = Image.new("L", (PW, PH), 0); d = ImageDraw.Draw(i); d.text((PW / 2, PH - 118), ch, font=FT("SpecialElite-Regular.ttf", 54), fill=255, anchor="mm"); d.text((PW / 2, PH - 66), nm, font=FT("SpecialElite-Regular.ttf", 34), fill=255, anchor="mm"); m = np.asarray(i).astype(np.float32) / 255; sh = cv2.GaussianBlur(m, (0, 0), 7) * 1.6; card = (m[..., None], np.clip(sh, 0, .8)[..., None])
    for n in range(n0, n1):
        t = n / FPS - a0; new = si < 0
        while si + 1 < len(S) and (si < 0 or t >= S[si + 1][0]): si += 1; new = True
        if new:
            old = v.copy() if cur is not None else None; cur = pic(S, si, cur); old = None if cur.cont else old
            p = Image.new("RGB", (120, 52), (0, 0, 0)); q = ImageDraw.Draw(p); nr, lb = S[si][4], label(S[si][2])
            if nr: q.text((60, 14), f"{ch or 'End'} {nr}", font=fn, fill=(190, 186, 172), anchor="mm")
            if lb: q.text((60, 36), lb, font=fl, fill=(105, 108, 106), anchor="mm")
            tag = np.asarray(p)[:, :, ::-1]
        while ti + 1 < len(T) and t >= T[ti + 1][0]: ti += 1
        e = t - S[si][0]; v = cur.at(e)
        if old is not None and e < .35: v = cv2.addWeighted(v, e / .35, old, 1 - e / .35, 0)
        for o in OV: v = o.put(v, t)
        if card is not None and t < 3.6: q = min(1, t / .5, (3.6 - t) / .6); f = v.astype(np.float32) * (1 - card[1] * q); v = (f * (1 - card[0] * q) + np.float32([210, 220, 222]) * card[0] * q).astype(np.uint8)
        fr_ = base.copy(); fr_[0:PH, 120:120 + PW] = v; j = ti
        while j > 0 and T[j][2] is None: j -= 1
        x = T[j]
        if x[2] and not (T[ti][2] is None and t - x[1] > 2.6):
            tx = B.clean(x[2]); u = min(1, (t - x[0]) / max(.4, (x[1] - x[0]) * .8)); c = max(1, round(len(tx) * u)); kk = (j, c)
            if kk != ltxt:
                f = ft if len(B.wrap(tx, ft, 1100)) < 3 else fs; L = B.wrap(tx, f, 1140); p = Image.new("RGB", (W, HH - PH), (0, 0, 0)); d = ImageDraw.Draw(p); lh = 38; y = (HH - PH) / 2 - (len(L) - 1) * lh / 2; r = c
                for l in L:
                    if r <= 0: break
                    x0 = W / 2 - f.getlength(l) / 2; d.text((x0, y), l[:r], font=f, fill=(232, 230, 222), anchor="lm"); r -= len(l) + 1; y += lh
                strip = np.asarray(p)[:, :, ::-1]; ltxt = kk
            fr_[PH:] = strip
        s = int(n / FPS)
        if s != lsec: p = Image.new("RGB", (120, 40), (0, 0, 0)); ImageDraw.Draw(p).text((60, 20), f"{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}", font=ftm, fill=(255, 212, 154), anchor="mm"); tm = np.asarray(p)[:, :, ::-1]; lsec = s
        fr_[20:60, W - 120:] = tm; fr_[62:114, W - 120:] = tag; pr.stdin.write(fr_.tobytes())
    pr.stdin.close(); assert pr.wait() == 0; os.replace(out + ".tmp.mp4", out); print(k, "frames", n1 - n0, flush=True)
def used(K): return sorted({parse(s[2])[0] for k in K for s in segs(k) if parse(s[2])})
def main():
    a = sys.argv[1]; K = [k for k in sys.argv[2:] if k in B.ORDER] or B.ORDER
    if a == "plan":
        for k in K:
            print("==", k, F.c.mm(B.start(k)), "+", F.c.mm(B.timed(k)[-1][1])); prev = None
            for q, e, p, l, nr in segs(k):
                m = parse(p); x = ""
                if m and os.path.exists(wc(m[0])): prev = Mov(p, e - q, prev); en = prev.a + (e - q) * prev.sp; x = f"clip {prev.a:4.1f}-{min(en, prev.D):4.1f} of {prev.D:4.1f}" + (f" speed {prev.sp:.2f}" if prev.sp != 1 else "") + (f" HOLDS {en - prev.D:.1f}" if en > prev.D + .5 else "") + (" (goes on)" if prev.cont else "")
                elif m: x = "NO CLIP YET"; prev = None
                else:
                    prev = None
                    if p[:2] == "S:" and not os.path.exists(X.STILL[re.split(r"[~^=]", p[2:])[0]]): x = "STILL MISSING"
                print(f"{q:6.1f} {e - q:5.1f} {str(nr or ''):>3} {p[:26]:26} {x:44} | {l[:40]}")
    if a == "clips":
        L = [n for n in sys.argv[2:] if n in N.MOV] or used(B.ORDER)
        with ThreadPoolExecutor(int(os.environ.get("J", "4"))) as ex:
            for n, r in ex.map(make, L):
                if r: print(n, r, flush=True)
        print("CLIPS DONE", len(L))
    if a == "sheets":
        f = B.ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)
        for k in K:
            S = segs(k); OV = overs(k, S); o = Image.new("RGB", (8 * 246, ((len(S) + 7) // 8) * 174)); d = ImageDraw.Draw(o); prev = None
            for i, (q, e, p, l, nr) in enumerate(S):
                x, y = (i % 8) * 246, (i // 8) * 174
                try: prev = pic(S, i, prev); im = prev.at((e - q) * .6); im = functools.reduce(lambda v, w: w.put(v, q + (e - q) * .6), OV, im)
                except Exception as er: print(p, repr(er)[:120]); prev = None; im = np.zeros((PH, PW, 3), np.uint8); cv2.putText(im, "MISSING", (300, 300), 0, 3, (0, 0, 255), 5)
                o.paste(Image.fromarray(cv2.resize(im, (242, 136), interpolation=cv2.INTER_AREA)[:, :, ::-1]), (x, y)); d.text((x + 2, y + 137), f"{nr or ''} {e - q:.0f}s {p[:26]} {label(p)}", font=f, fill=(255, 210, 90)); d.text((x + 2, y + 153), l[:38], font=f, fill=(230, 230, 230))
            o.save(B.SHEETS + f"/{k}.png"); print(k, len(S), "pictures", flush=True)
    if a == "part": render(sys.argv[2])
    if a == "join": open(B.PARTS + "/list.txt", "w").write("".join(f"file '{k}.mp4'\n" for k in B.ORDER)); subprocess.run([B.FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", B.PARTS + "/list.txt", "-c", "copy", "-movflags", "+faststart", sys.argv[2]], check=True)
    if a == "page":                 # page <out.html> <name of the mp4 next to it>
        L = []
        for k in B.ORDER:
            for q, e, p, l, nr in segs(k): m = parse(p); L.append([round(B.start(k) + q, 1), (f"{B.NAME[k][0] or 'Ending' if k != 'Open' else 'Opening'} {nr}" if nr else (m[0] if m else re.split(r"[~^*]", p[2:])[0]) if p != "K" else "")])
        t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "watch_v3_template.html"), encoding="utf8").read(); P = [[round(B.start(k), 1), " ".join(x for x in B.NAME[k] if x)] for k in B.ORDER]
        t = re.sub(r"const P=\[\[.*?\]\];", lambda _: "const P=" + json.dumps(P) + ";", t, count=1).replace("@@PICS@@", json.dumps(L)).replace("@@FILE@@", sys.argv[3]); open(sys.argv[2], "w", encoding="utf8", newline="\n").write(t); print("page", len(L), "pictures", len(t))
if __name__ == "__main__": main()
