"""Moving water on a still (Veerappan Flashback 1, 2026-12-20; user: "Add the moving water" on the 4K stills that get
slow pushes, acv_push.py). Needs the scene's water passes (flashback/fb1_water_pass.py): per class a 16-bit PNG where
water pixels hold (coverage, axis a, axis b) in world units, so everything drawn here sits on the real surface.

Two recipes:
  "waterhole" (FB1-S06a): a near-mirror pond seen from 1.8 m. Moving water there = the reflection bending. Ripples are
      analytic surfaces (a few travelling wind waves under drifting gusts, plus rings spreading from where the
      elephants drink), so their slopes are exact and band-limited (no aliasing shimmer at the grazing angle). A tilt
      of the surface turns the reflected ray by twice the tilt, so each pixel samples the still from
      2 x slope x focal length (in pixels) away: vertically for the slope toward/away from the camera, sideways less.
  "dam" (FB1-S01): from 140 m. Lake = the same bending with broader waves, plus slow gust sheens drifting; sluice jets =
      streaks falling at the speed of a body dropped from the sluice mouth (phase = time of fall - t); foam at the dam
      foot churning and drifting downstream; the river below = faint streaks carried by the current.
Use: W = StillWater(pass_dir, "waterhole", still_4k, focal_mm=50); acv_push.push(..., fx=W.frame)
"""
import os, sys, json
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from acv_water import fbm


def _load_pass(path):
    a = cv2.imread(path, cv2.IMREAD_UNCHANGED)[..., ::-1].astype(np.float32) / 65535.0
    R = a[..., 0]; inv = np.where(R > 0.02, 1.0 / np.maximum(R, 1e-4), 0.0)
    return np.clip(R, 0, 1), np.clip(a[..., 1] * inv, 0, 1), np.clip(a[..., 2] * inv, 0, 1)


def _smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)


def _coarse(A, B, sx, sy, ox, oy, seed, f=8):
    """fbm of the world coords on a 1/f grid, upsampled: slow broad fields (gusts)"""
    h, w = A.shape
    a = cv2.resize(A, (w // f, h // f), interpolation=cv2.INTER_NEAREST).astype(np.float64)
    b = cv2.resize(B, (w // f, h // f), interpolation=cv2.INTER_NEAREST).astype(np.float64)
    n = fbm((a + ox) * sx, (b + oy) * sy, seed, 2).astype(np.float32)
    return cv2.resize(n, (w, h), interpolation=cv2.INTER_LINEAR)


class StillWater:
    def __init__(self, pass_dir, recipe, still, focal_mm, sensor_mm=36.0, strength=1.0, seed=5):
        self.info = json.load(open(os.path.join(pass_dir, "passes.json")))
        self.recipe, self.k, self.seed, self.src = recipe, strength, seed, still
        H, W = still.shape[:2]
        self.fpx = focal_mm / sensor_mm * W
        self.gx, self.gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
        self.P = {}
        for name, p in self.info["passes"].items():
            m, a, b = _load_pass(os.path.join(pass_dir, name + ".png"))
            lo0, hi0, lo1, hi1 = p["bounds"]
            self.P[name] = (m, (lo0 + a * (hi0 - lo0)).astype(np.float32), (lo1 + b * (hi1 - lo1)).astype(np.float32))
        rng = np.random.default_rng(seed)
        wl = (0.9, 1.3, 1.7, 2.3, 3.0, 3.8) if recipe == "waterhole" else (4.0, 5.5, 7.0, 9.0, 12.0, 15.0)
        self.waves = []                                     # (kx, ky, omega, phase, amp): spread round the wind
        for L in wl:
            ang = np.deg2rad(25.0) + rng.uniform(-0.7, 0.7); k = 2 * np.pi / L
            self.waves.append((k * np.cos(ang), k * np.sin(ang), np.sqrt(9.81 * k) * 0.35, rng.uniform(0, 2 * np.pi), (L / wl[-1]) ** 0.5))
        self.nk = np.sqrt(sum((w[0] ** 2 + w[1] ** 2) * w[4] ** 2 for w in self.waves) / 2)
        m, X, Y = self.P["water"]
        if recipe == "waterhole":
            self.wi = np.nonzero(m > 0.003); self.rings = self._rings(rng, m, X, Y)
        else:
            lake = m * _smooth(-10, 20, Y); river = m * _smooth(-40, -60, Y)
            self.lake, self.river = lake, river
            self.wi = np.nonzero(lake > 0.003); self.ri = np.nonzero(river > 0.003)
            mj, Xj, Zj = self.P["jets"]; self.ji = np.nonzero(mj > 0.01)
            sl = np.array(self.info["sluice_x"], np.float32); xj = Xj[self.ji]
            self.j_acr = (xj - sl[np.argmin(np.abs(xj[:, None] - sl[None]), axis=1)]).astype(np.float64)
            self.j_tf = np.sqrt(np.clip(2 * (float(self.info["sluice_z"]) - Zj[self.ji]) / 9.81, 0, None)).astype(np.float64)
            mf, Xf, Yf = self.P["foam"]; self.fi = np.nonzero(mf > 0.01)
            self.f_a = Xf[self.fi].astype(np.float64); self.f_b = Yf[self.fi].astype(np.float64)
            self.f_w = (_smooth(-125, -50, Yf) * mf)[self.fi]

    # ---------------------------------------------------------------- surface slopes
    def _rings(self, rng, m, X, Y):
        ok = m > 0.9; Xs, Ys = X[ok][::7], Y[ok][::7]; cx, cy = float(Xs.mean()), float(Ys.mean())
        out = []
        for tp in self.info.get("trunk_tips", []):
            tx, ty = tp["tip"][:2]; j = np.argmin((Xs - tx) ** 2 + (Ys - ty) ** 2)
            sx, sy = float(Xs[j]), float(Ys[j]); d = np.hypot(cx - sx, cy - sy) + 1e-6
            sx += (cx - sx) / d * 0.4; sy += (cy - sy) / d * 0.4        # the nearest water to the trunk, 0.4 m in
            big = "bull" in tp["name"]
            out.append((sx, sy, 2.9 if big else float(rng.uniform(3.6, 5.0)), float(rng.uniform(0, 3)), 1.0 if big else 0.55))
        return out

    def _slopes(self, X, Y, t, amp_w, env, rings):
        sX = np.zeros_like(X); sY = np.zeros_like(Y)
        for kx, ky, om, ph, a in self.waves:
            c = np.cos(kx * X + ky * Y - om * t + ph) * a
            sX += c * kx; sY += c * ky
        sX *= env * amp_w / self.nk; sY *= env * amp_w / self.nk
        if rings:
            lam, c, sig, life = 0.65, 0.42, 0.45, 7.0
            for sx, sy, per, ph, a in self.rings:
                dx = X - sx; dy = Y - sy; d = np.sqrt(dx * dx + dy * dy) + 1e-4
                for k in range(int(np.floor((t - ph - life) / per)), int(np.floor((t - ph) / per)) + 1):
                    age = t - (k * per + ph)
                    if age < 0 or age > life:
                        continue
                    u = d - c * age; p = 2 * np.pi * u / lam
                    g = np.exp(-(u / sig) ** 2) * np.exp(-age / 2.6) / np.sqrt(1 + d / 0.6) * min(1.0, age / 0.4)
                    dh = (a * 0.0016 * self.k) * g * (np.cos(p) - lam * u / (np.pi * sig ** 2) * np.sin(p))  # slope of A g(u) sin(p)
                    sX += dh * dx / d; sY += dh * dy / d
        return sX, sY

    def _sheen(self, img, m, idx, env, sY, amp, k, col):
        """cat's paws: where the gusts roughen the water its facets catch the sky - faint brighter patches drifting,
        with a fine shimmer of the ripples tilted toward the light"""
        s = np.zeros(m.shape, np.float32)
        fine = 0.55 + 0.45 * np.clip(-sY / (2 * amp), -1, 1)
        s[idx] = (k * self.k) * _smooth(0.45, 0.95, env[idx]) * fine
        return img + (s * m)[..., None] * np.array(col, np.float32)

    def _bend(self, img, m, idx, sX, sY):
        """sample the still where the tilted surface reflects from"""
        mx = self.gx.copy(); my = self.gy.copy()
        mx[idx] += np.clip(2.0 * sX * self.fpx * 0.55, -40, 40); my[idx] += np.clip(2.0 * sY * self.fpx, -40, 40)
        r = cv2.remap(img, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        return img + (r - img) * m[..., None]

    # ---------------------------------------------------------------- recipes
    def _waterhole(self, t):
        m, X, Y = self.P["water"]
        env = 0.30 + 0.70 * _smooth(-0.25, 0.55, _coarse(X, Y, 1 / 5.0, 1 / 5.0, -0.35 * t, -0.12 * t, self.seed + 11))
        sX, sY = self._slopes(X[self.wi], Y[self.wi], t, 0.0009 * self.k, env[self.wi], True)
        out = self._bend(self.src, m, self.wi, sX, sY)
        return np.clip(self._sheen(out, m, self.wi, env, sY, 0.0009, 0.045, (0.55, 0.62, 0.60)), 0, 1)

    def _dam(self, t):
        m, X, Y = self.P["water"]
        env = 0.25 + 0.75 * _smooth(-0.3, 0.6, _coarse(X, Y, 1 / 90.0, 1 / 90.0, -1.2 * t, -0.5 * t, self.seed + 21))
        sX, sY = self._slopes(X[self.wi], Y[self.wi], t, 0.0007 * self.k, env[self.wi], False)
        out = self._bend(self.src, self.lake, self.wi, sX, sY)
        out = self._sheen(out, self.lake, self.wi, env, sY, 0.0007, 0.055, (0.55, 0.62, 0.60))  # gust sheens drifting
        gain = np.ones(m.shape, np.float32)
        fl = fbm(X[self.ri].astype(np.float64) / 6.0, (Y[self.ri].astype(np.float64) + 1.6 * t) / 22.0, self.seed + 22, 2)
        gain[self.ri] += (0.05 * self.k) * fl.astype(np.float32) * self.river[self.ri]         # river streaks downstream
        mj = self.P["jets"][0]
        nj = (0.6 * fbm(self.j_acr * 3.2, (self.j_tf - t) * 0.9, self.seed + 31, 2)          # long streaks along the fall
              + 0.4 * fbm(self.j_acr * 1.2, (self.j_tf - t) * 6.0, self.seed + 32, 2)).astype(np.float32)   # lumps falling at g
        gain[self.ji] += (0.16 * self.k) * nj * mj[self.ji]
        nf = 0.6 * fbm(self.f_a / 3.0, (self.f_b + 1.8 * t) / 3.0, self.seed + 41, 2) + 0.4 * fbm(self.f_a / 1.2 + 0.3 * t, (self.f_b + 2.6 * t) / 1.2, self.seed + 42, 2)
        gain[self.fi] += (0.20 * self.k) * nf.astype(np.float32) * self.f_w                     # foam churning downstream
        return np.clip(out * gain[..., None], 0, 1)

    def frame(self, i, t):
        return self._waterhole(t) if self.recipe == "waterhole" else self._dam(t)
