"""Moving water on a rendered river, pinned to the ground (Veerappan CH10 S14, 2026-12-19).

User, 2026-12-19 17:35: "a little bit of water reflection (Like waves, maybe use overlays instead of blender. Track the
overlay with the shot/river make it look like the water is moving, or if its too much work, we drop it)".

Needs the plate's water pass (kidnap/water_pass.py): w_####.png per frame (red = river, green/blue = the ground X, Y
each pixel sees), bounds.json and terrain_water.npz. Every pattern below lives on the ground in metres, so it stays on
the river while the camera flies, and moves the way water does:
  current  - soft streaks drawn out along the river, carried downstream (faster in the middle, still at the banks),
             re-drawn every few seconds as a flow map (two half-cycles cross-fading), so they never smear
  gusts    - broad patches where wind roughens the water, drifting with the wind across the river
  ripples  - fine texture that flickers inside the gusts (wind ripples catching the sky)
They brighten or darken the river by a little sky reflection (zero on average, so the approved water colour stays);
the shaded banks stay calm (nothing within ~6 m of the shore, full strength from ~40 m).

  python -I acv_water.py <frames_dir> <water_dir> <out.mp4|out_dir> [--kind day] [--hold 240 --seconds 6]
         [--deliver]   (the plate for the edit: graded, no grain, x264 crf 12; without it a review clip with grain)
         [--frames 240,241] [--first 1 --last N] [--strength 1.0] [--compare <png>]
As a module (acv_alive.py --water <water_dir>): Wt = Water(water_dir); a = Wt.apply(a, frame_no)  (a: float RGB 0-1)
"""
import os, sys, json, argparse
import numpy as np, cv2
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates

SKY = {"day": (0.55, 0.68, 0.80), "golden": (0.86, 0.74, 0.58), "night": (0.24, 0.30, 0.40)}   # sRGB of the reflected sky
AMP = {"day": 0.040, "golden": 0.040, "night": 0.018}


def _lin(a):
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def _srgb(a):
    a = np.clip(a, 0, None)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)


def _hash(ix, iy, seed):
    h = (ix * np.int64(0x27D4EB2D) + iy * np.int64(0x165667B1) + np.int64(seed) * np.int64(0x9E3779B1)) & 0xFFFFFFFF
    h ^= h >> 15; h = (h * 0x2C1B3C6D) & 0xFFFFFFFF
    h ^= h >> 12; h = (h * 0x297A2D39) & 0xFFFFFFFF
    h ^= h >> 15
    return h


def gnoise(x, y, seed):
    """2-D gradient noise, about -1..1"""
    x0 = np.floor(x); y0 = np.floor(y); fx = x - x0; fy = y - y0
    ix = x0.astype(np.int64); iy = y0.astype(np.int64)

    def g(i, j, dx, dy):
        a = _hash(i, j, seed).astype(np.float64) * (2 * np.pi / 4294967296.0)
        return np.cos(a) * dx + np.sin(a) * dy
    u = fx * fx * fx * (fx * (fx * 6 - 15) + 10); v = fy * fy * fy * (fy * (fy * 6 - 15) + 10)
    n0 = g(ix, iy, fx, fy) * (1 - u) + g(ix + 1, iy, fx - 1, fy) * u
    n1 = g(ix, iy + 1, fx, fy - 1) * (1 - u) + g(ix + 1, iy + 1, fx - 1, fy - 1) * u
    return (n0 * (1 - v) + n1 * v) * 1.41


def fbm(x, y, seed, octaves=2):
    s = 0.0; a = 1.0; nrm = 0.0
    for o in range(octaves):
        k = 2.03 ** o
        s = s + a * gnoise(x * k + 17.3 * o, y * k - 9.1 * o, seed + 101 * o); nrm += a * a; a *= 0.5
    return s / np.sqrt(nrm)


def evolving(fn, t, T, seed):
    """a noise that changes over time: cross-fade between independent fields every T seconds"""
    q = t / T; k = int(np.floor(q)); s = q - k; s = s * s * (3 - 2 * s)
    return (fn(seed + 7 * k) * (1 - s) + fn(seed + 7 * k + 7) * s) / np.sqrt((1 - s) ** 2 + s ** 2)


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


class Water:
    # Speeds are about 5x a real river's on purpose (2026-12-19): from 5-7 km up a real 3-4 m/s current moves ~1 px a
    # second and reads as a still stripe; at 18 m/s the streaks travel their own length in ~5 s, a calm visible drift.
    def __init__(self, wdir, fps=24.0, kind="day", strength=1.0, flow_ms=18.0, wind_ms=9.0, wind_deg=68.0, seed=11,
                 streak=(110.0, 40.0), cycle=5.0, gust_m=300.0, mix=(0.70, 0.30, 0.30)):
        self.wdir = wdir; self.fps = fps; self.kind = kind; self.seed = seed
        self.streak = streak; self.cycle = cycle; self.gust_m = gust_m; self.mix = mix
        B = self.B = json.load(open(os.path.join(wdir, "bounds.json")))
        self.S = B["S"]; self.cx = (B["x0"] + B["x1"]) / 2; self.cy = (B["y0"] + B["y1"]) / 2
        self.amp = AMP.get(kind, 0.04) * strength
        self.sky = _lin(np.array(SKY.get(kind, SKY["day"]), np.float64))
        a = np.radians(wind_deg); self.wind = np.array([np.sin(a), np.cos(a)]) * wind_ms    # towards, m/s (x east, y north)
        g = np.load(os.path.join(wdir, "terrain_water.npz"))
        grid = np.nan_to_num(g["w"].astype(np.float64)); self.gx0 = float(g["x0"]); self.gy0 = float(g["y0"]); self.cell = float(g["cell"])
        cm = self.cell / self.S
        wg = grid > 0.5
        D = distance_transform_edt(wg) * cm                       # metres to the bank, on the ground grid
        Ds = gaussian_filter(D, 1.5)
        gy_, gx_ = np.gradient(Ds)
        mag = np.hypot(gx_, gy_); ang = np.arctan2(gy_, gx_)        # across the river
        half = max(2.0, np.percentile(D[wg], 95) / cm if wg.any() else 4.0)
        c2 = gaussian_filter(mag * np.cos(2 * ang), half); s2 = gaussian_filter(mag * np.sin(2 * ang), half)
        tang = 0.5 * np.arctan2(s2, c2) + np.pi / 2                 # along the river
        tx, ty = np.cos(tang), np.sin(tang)
        dn = np.array(B.get("downstream") or [0.0, -1.0], np.float64)
        flip = tx * dn[0] + ty * dn[1] < 0
        tx[flip] *= -1; ty[flip] *= -1
        Dc = max(20.0, 0.6 * (np.percentile(D[wg], 95) if wg.any() else 100.0))
        self.f_spd = gaussian_filter(flow_ms * smooth(0.0, Dc, D), 1.0)
        # River coordinates on the ground grid (2026-12-19 fix: noise in absolute x, y measured against a direction that
        # turns with the bends slid the streaks at random speeds, even upstream): s = metres along the river from its
        # upstream end (shortest path through the water, so it follows the bends), n = metres across it (0 mid-river).
        from scipy.ndimage import label
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import dijkstra
        Hh, Ww = grid.shape
        ii, jj = np.nonzero(wg); idx = -np.ones(grid.shape, np.int64); idx[ii, jj] = np.arange(len(ii))
        r_, c_, w_ = [], [], []
        for di, dj in ((0, 1), (1, 0), (1, 1), (1, -1)):
            i2, j2 = ii + di, jj + dj
            ok = (i2 >= 0) & (i2 < Hh) & (j2 >= 0) & (j2 < Ww)
            ok[ok] = wg[i2[ok], j2[ok]]
            r_.append(idx[ii[ok], jj[ok]]); c_.append(idx[i2[ok], j2[ok]]); w_.append(np.full(int(ok.sum()), np.hypot(di, dj) * cm))
        graph = coo_matrix((np.concatenate(w_), (np.concatenate(r_), np.concatenate(c_))), shape=(len(ii), len(ii))).tocsr()
        lab, nl = label(wg, structure=np.ones((3, 3)))
        sizes = np.bincount(lab.ravel())
        pxm = (self.gx0 + (jj + 0.5) * self.cell) / self.S; pym = (self.gy0 + (ii + 0.5) * self.cell) / self.S
        proj = pxm * dn[0] + pym * dn[1]
        src = []; fl = np.zeros(grid.shape)
        min_cells = max(30, int(0.25e6 / (cm * cm)))                # streams under ~0.25 km2 (ponds, tanks) don't flow
        for L in range(1, nl + 1):
            if sizes[L] < min_cells:
                continue
            sel = np.nonzero(lab[ii, jj] == L)[0]
            src += sel[proj[sel] < proj[sel].min() + 1.5 * cm].tolist()
            fl[ii[sel], jj[sel]] = 1.0
        sg = np.full(grid.shape, np.nan)
        if src:
            sg[ii, jj] = dijkstra(graph, directed=False, indices=src, min_only=True)
        gyD, gxD = np.gradient(gaussian_filter(D, 1.0))
        cr = tx * gyD - ty * gxD                                    # which side of the flow each bank is on
        bank = wg & (D <= 1.5 * cm)
        dA = distance_transform_edt(~(bank & (cr > 0))) * cm; dB = distance_transform_edt(~(bank & (cr <= 0))) * cm
        ng = gaussian_filter(0.5 * (dA - dB), 1.0)
        valid = wg & np.isfinite(sg)
        if valid.any():
            _, (ri, rj) = distance_transform_edt(~valid, return_indices=True)
            sg = np.where(valid, sg, sg[ri, rj]); ng = np.where(valid, ng, ng[ri, rj])
        else:
            sg = np.zeros(grid.shape); ng = np.zeros(grid.shape)
        self.f_s, self.f_n = sg, ng
        self.f_fl = gaussian_filter(fl * valid, 1.0)
        self.river_len = float(np.nanmax(sg)) if valid.any() else 0.0
        self._cache = (None, None)

    def _pass(self, f, shape):
        if self._cache[0] == (f, shape):
            return self._cache[1]
        p = os.path.join(self.wdir, "w_%04d.png" % f)
        w = cv2.imread(p, cv2.IMREAD_UNCHANGED)
        if w is None:
            self._cache = ((f, shape), None); return None
        w = cv2.resize(w.astype(np.float32) / 65535.0, (shape[1], shape[0]), interpolation=cv2.INTER_LINEAR)
        W = w[..., 2]; B = self.B
        X = B["x0"] + w[..., 1].astype(np.float64) * (B["x1"] - B["x0"])
        Y = B["y0"] + w[..., 0].astype(np.float64) * (B["y1"] - B["y0"])
        mpp = np.hypot(cv2.Sobel(X, cv2.CV_64F, 1, 0, ksize=3) / 8, cv2.Sobel(Y, cv2.CV_64F, 1, 0, ksize=3) / 8) / self.S
        mpp = cv2.GaussianBlur(mpp, (0, 0), 3)
        bank = cv2.distanceTransform((W > 0.5).astype(np.uint8), cv2.DIST_L2, 5) * mpp     # metres to the shore, as seen
        calm = (smooth(6.0, 40.0, bank) * np.clip(W, 0, 1)).astype(np.float32)
        idx = np.nonzero(calm > 0.002)
        r = dict(idx=idx, calm=calm[idx], X=X[idx], Y=Y[idx])
        self._cache = ((f, shape), r)
        return r

    def field(self, X, Y):
        """river coordinates at ground points: metres along (s) and across (n), current speed (m/s), flowing (0-1)"""
        ci = (Y - self.gy0) / self.cell - 0.5; cj = (X - self.gx0) / self.cell - 0.5
        g = lambda a: map_coordinates(a, [ci, cj], order=1, mode="nearest")
        return g(self.f_s), g(self.f_n), g(self.f_spd), np.clip(g(self.f_fl), 0, 1)

    def pattern(self, X, Y, t):
        """-1..1 on the ground: current streaks + wind gusts + ripples"""
        xm = (X - self.cx) / self.S; ym = (Y - self.cy) / self.S
        u, v, spd, flw = self.field(X, Y)
        T = self.cycle; ph = t / T; sd = self.seed; La, Lc = self.streak
        A = 0.0; wsum = 0.0
        for off in (0.0, 0.5):                                      # flow map: two half-cycles, each carried downstream
            q = ph + off; k = int(np.floor(q)); fr = q - k
            n = fbm((u - spd * T * fr) / La, v / Lc, sd + 2 * k + (1 if off else 0))
            w = 1 - abs(2 * fr - 1); A = A + n * w; wsum += w * w
        A = flw * A / np.sqrt(max(wsum, 1e-6))
        gx, gy = xm - self.wind[0] * t, ym - self.wind[1] * t
        G = evolving(lambda s_: fbm(gx / self.gust_m, gy / self.gust_m, s_), t, 6.0, sd + 1000)
        R = evolving(lambda s_: fbm(gx / 14.0, gy / 14.0, s_, octaves=1), t, 1.0, sd + 2000)
        gust = np.clip(0.5 + 0.6 * G, 0, 1)
        ma, mg, mr = self.mix
        return np.clip(ma * A + mg * G + mr * R * gust, -1.6, 1.6)

    def apply(self, a, f, t=None):
        """a: H x W x 3 float, 0-1, display encoded; f: the frame whose water pass to use; t: seconds (default from f)"""
        r = self._pass(f, a.shape[:2])
        if r is None or not len(r["calm"]):
            return a
        t = (f - 1) / self.fps if t is None else t
        p = self.pattern(r["X"], r["Y"], t)
        out = a.copy(); px = a[r["idx"]].astype(np.float64)
        lin = _lin(px)
        d = (self.amp * p * r["calm"])[:, None] * self.sky[None, :]
        lin = np.maximum(lin + d, lin * 0.6)
        out[r["idx"]] = _srgb(lin).astype(a.dtype)
        return out


_W = {}


def _winit(src, water, kind, strength, grade, hold, grain=True):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import acv_grade as G
    cv2.setNumThreads(1)
    _W.update(G=G, src=src, grade=grade, grain=grain, Wt=Water(water, kind=kind, strength=strength))
    _W["base"] = G._load(os.path.join(src, "f_%04d.png" % hold)) if hold else None


def _wlook(x, i):
    G = _W["G"]
    if _W["grade"] != "none":
        x = getattr(G, _W["grade"])(x)
    if _W.get("grain", True):
        x = G.grain(np.clip(x, 0, 1).astype(np.float32), 1.0, np.random.default_rng(1000 + i))
    return (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)


def _wframe(job):
    i, f, t, raw = job
    b = _W["base"] if _W["base"] is not None else _W["G"]._load(os.path.join(_W["src"], "f_%04d.png" % f))
    a = _W["Wt"].apply(b, f, t)
    return (f, _wlook(a, i) if not raw else a, _wlook(b, i) if raw == "compare" else None)


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import acv_grade as G
    from PIL import Image
    from multiprocessing import Pool
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("water"); ap.add_argument("out")
    ap.add_argument("--kind", default="day", choices=list(SKY)); ap.add_argument("--strength", type=float, default=1.0)
    ap.add_argument("--hold", type=int, default=0); ap.add_argument("--seconds", type=float, default=6.0)
    ap.add_argument("--frames", default=""); ap.add_argument("--first", type=int, default=1); ap.add_argument("--last", type=int, default=0)
    ap.add_argument("--grade", default="day_glow", help="acv_grade look for review renders, or 'none'")
    ap.add_argument("--compare", default="", help="also write a before/after PNG of the first frame here")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--deliver", action="store_true", help="the plate for the edit: no grain (it goes on in the overlay comp), x264 crf 12 like acv_grade.encode")
    A = ap.parse_args()
    init = (A.src, A.water, A.kind, A.strength, A.grade, A.hold, not A.deliver)
    if A.hold:
        n = int(round(A.seconds * 24)); jobs = [(k, A.hold, (A.hold - 1) / 24.0 + k / 24.0, False) for k in range(n)]
    else:
        last = A.last or len([x for x in os.listdir(A.water) if x.startswith("w_")])
        fl = [int(x) for x in A.frames.split(",")] if A.frames else list(range(A.first, last + 1))
        jobs = [(k, f, None, False) for k, f in enumerate(fl)]
    if A.compare:
        _winit(*init); _, after, before = _wframe((0, jobs[0][1], jobs[0][2], "compare"))
        Image.fromarray(np.concatenate([before, _wlook(after, 0)], 1)).save(A.compare); print("wrote", A.compare)
    with Pool(max(1, A.workers), initializer=_winit, initargs=init) as pool:
        it = pool.imap(_wframe, jobs, chunksize=2)
        if A.out.lower().endswith(".mp4"):
            import subprocess
            first = next(it); H, W = first[1].shape[:2]
            enc = G._enc_cmd(A.out, 24, 12, W, H) if A.deliver else [
                   G._ffmpeg(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                   "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "h264_nvenc", "-preset", "p5",
                   "-cq", "17", "-b:v", "0", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", A.out]
            pr = subprocess.Popen(enc, stdin=subprocess.PIPE)
            pr.stdin.write(first[1].tobytes())
            for f, img, _ in it:
                pr.stdin.write(img.tobytes())
            pr.stdin.close(); pr.wait(); print("wrote", A.out, len(jobs), "frames")
        else:
            os.makedirs(A.out, exist_ok=True)
            for f, img, _ in it:
                Image.fromarray(img).save(os.path.join(A.out, "a_%04d.png" % f))
            print("wrote", len(jobs), "PNG to", A.out)
