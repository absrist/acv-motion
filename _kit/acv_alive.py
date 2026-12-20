"""Make a wide shot built from ONE still feel alive (Veerappan CH10, 2026-12-19).

User: "For wider shots like showing the ariel view, you can use the picture and show motion graphics on it (But first
check if it looks good)". ChatGPT's layer plan the same day: thin clouds that drift, town lights that breathe 5-15 %,
"Don't animate every layer simultaneously. The camera should be almost imperceptible."

  python -I acv_alive.py <frames_dir> <cams.json> <out.mp4|out_dir> <night|day|golden> [--frames 1,420,840]
         [--first 1] [--last N] [--clouds 12] [--seed 3] [--wind 10 (m/s)] [--workers 4] [--png <dir>]
         [--water <water_dir> [--water-strength 0.9]]   (moving river, acv_water.py, from kidnap/water_pass.py)

Bottom to top: the frames (kidnap/proj_still.py shot, or any plate with a cams.json from its `cams` mode) -> grade
with glow (acv_grade night_glow / day_glow / golden) -> thin clouds pinned to the land: each a flat quad 0.6-1.6 km
above the highest hills, warped with every frame's real camera (cams.json), so it keeps true parallax and drifts
with the wind (Resource Boy cloud PNGs in E:/Overlays: the user's licence covers films, never the files) -> by day
their soft shadows on the ground, cast away from the plate's own sun (cams.json "sun") -> at night town lights that
breathe +-6 %, out of step across the map -> light grain -> H.264 (NVENC) for review, or PNG stills with --frames.
Labels, routes and cards go on top in HyperFrames, pinned with the same cams.json.
"""
import os, sys, json, argparse, glob, subprocess
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acv_grade as G
from scipy.ndimage import gaussian_filter

PACK = os.environ.get("ACV_OVERLAYS") or (r"E:/Overlays" if os.name == "nt" else os.path.expanduser("~/Documents/ACV-CLAUDE-Tools/overlays"))
CLOUDS = os.path.join(PACK, "Resource Boy - Cloud Textures")
S = 1 / 5000.0                                       # model units per metre (plates.py: 1 unit = 5 km)
# the pack's clouds are side views shot from the ground; flat-based cumulus look like cut-outs from above, so only the
# broken, wispy ones are used (picked from the contact sheet 2026-12-19)
PICK = [1, 2, 5, 9, 10, 13, 17, 18, 33, 35, 36, 37, 39, 41, 45, 46, 49, 51, 52, 53, 54, 61, 62, 64, 65, 66, 67, 69, 70, 71,
        72, 74, 81, 82, 85, 86, 87, 92, 93, 96, 97, 98, 99, 100]
LW = np.array([0.2126, 0.7152, 0.0722], np.float32)
# body: fills the cloud (alpha -> 1-(1-alpha)^body), shade: thin parts this bright, thick parts white (the pack's clouds are
# pure white, all their shape is in the alpha). Day/golden made denser 2026-12-19 20:25 (user: "add more density to the
# cloud, so that the cloud looks clear with its subtle shadow. Do not overdo it. Some clouds, dont overcrowd the visuals"):
# was op 0.30-0.60 / 0.25-0.50, no body, no shade, shadow blur 9. Night unchanged.
LOOK = {"night": dict(tint=(0.30, 0.35, 0.42), op=(0.10, 0.26), size=(0.05, 0.11), shadow=0.0),
        "day": dict(tint=(0.90, 0.91, 0.93), op=(0.50, 0.78), size=(0.05, 0.12), shadow=0.22, sblur=7, body=2.0, shade=0.84),
        "golden": dict(tint=(0.95, 0.86, 0.72), op=(0.42, 0.68), size=(0.05, 0.11), shadow=0.25, sblur=7, body=2.0, shade=0.84)}


def grade(kind, a, breath):
    if kind == "night":
        return G.night_glow(a, breath=breath)
    if kind == "golden":
        return G.day_glow(a, base=G.rich_golden)
    return G.day_glow(a)


def project(cam, sensor, W, H, P):
    Minv = np.linalg.inv(np.array(cam["m"], np.float64))
    Q = np.c_[P, np.ones(len(P))] @ Minv.T
    z = -Q[:, 2]; k = cam["lens"] / sensor
    u = (Q[:, 0] / z * k + 0.5 - cam["sx"]) * W
    v = (Q[:, 1] / z * k * W / H + 0.5 - cam["sy"] * W / H) * H
    return np.c_[u, H - v], z


def ground_hit(cam, sensor, W, H, px, py, zg):
    M = np.array(cam["m"], np.float64); k = cam["lens"] / sensor
    tx = (px / W - 0.5 + cam["sx"]) / k
    ty = ((H - py) / H - 0.5 + cam["sy"] * W / H) / (k * W / H)
    d = M[:3, :3] @ np.array([tx, ty, -1.0]); o = M[:3, 3]
    return o + (zg - o[2]) / d[2] * d


_TEX = {}


def tex(no, maxw=900, pad=False):
    key = (no, pad)
    if key not in _TEX:
        im = Image.open(os.path.join(CLOUDS, f"{no:02d}.png")).convert("RGBA")
        im = im.crop(im.getchannel("A").getbbox())
        if im.width > maxw:
            im = im.resize((maxw, max(2, int(im.height * maxw / im.width))), Image.LANCZOS)
        if pad:                                            # a transparent border (PADF of the size each side) for the haze
            pw, ph = int(im.width * PADF), int(im.height * PADF)
            big = Image.new("RGBA", (im.width + 2 * pw, im.height + 2 * ph), (0, 0, 0, 0)); big.paste(im, (pw, ph)); im = big
        _TEX[key] = np.asarray(im).astype(np.float32) / 255.0
    return _TEX[key]


PADF = 0.22


def plan(C, kind, n, seed, wind_ms, sun_fallback):
    """cloud quads over the land the shot sees (first, middle and last frame), fewer over the middle of the frame"""
    rng = np.random.default_rng(seed)
    W, H = C["res"]; sn = C["sensor"]; fr = C["frames"]
    zlo, zhi = C["terrain_min"][2], C["terrain_max"][2]; zg = zlo + 0.35 * (zhi - zlo)
    pts = np.array([ground_hit(c, sn, W, H, px, py, zg) for c in (fr[0], fr[len(fr) // 2], fr[-1])
                    for px, py in ((0, 0), (W, 0), (0, H), (W, H), (W / 2, H / 2))])
    x0, y0 = pts[:, :2].min(0); x1, y1 = pts[:, :2].max(0); span = max(x1 - x0, y1 - y0)
    L = LOOK[kind]
    have = {int(os.path.basename(f)[:-4]) for f in glob.glob(os.path.join(CLOUDS, "*.png")) if os.path.basename(f)[:-4].isdigit()}
    files = [n for n in PICK if n in have] or sorted(have)
    mid = fr[len(fr) // 2]; out = []; tries = 0
    while len(out) < n and tries < 5000:
        tries += 1
        x, y = rng.uniform(x0 - 0.1 * span, x1 + 0.1 * span), rng.uniform(y0 - 0.1 * span, y1 + 0.1 * span)
        z = zhi + rng.uniform(600, 1600) * S
        uv, zc = project(mid, sn, W, H, np.array([[x, y, z]]))
        if zc[0] <= 0:
            continue
        u, v = uv[0]
        r = np.hypot((u - W / 2) / (W / 2), (v - H / 2) / (H / 2))
        if r > 1.6 or (r < 0.25 and rng.random() < 0.7):     # off screen all shot / keep the story's centre mostly clear
            continue
        no = int(rng.choice(files)); t = tex(no); w = span * rng.uniform(*L["size"])
        out.append(dict(no=no, x=x, y=y, z=z, w=w, h=w * t.shape[0] / t.shape[1], rot=rng.uniform(0, np.pi),
                        op=rng.uniform(*L["op"]) * (0.45 + 0.55 * G.smooth(0.2, 0.6, r))))
    if HILL.get("n"):
        out += hill_clouds(C, kind, HILL["n"], rng, files, (x0, y0, x1, y1), span, mid)
    ang = np.radians(rng.uniform(60, 75) if kind != "night" else rng.uniform(220, 240))      # monsoon to ENE; Nov wind to SW
    wind = np.array([np.sin(ang), np.cos(ang)]) * wind_ms / 24.0 * S          # real speed: metres a second -> per frame
    if C.get("sun") and C["sun"][2] > 0.05:
        sx, sy, sz = C["sun"]; sunv = np.array([sx, sy]) / sz          # horizontal offset per unit of height, towards the sun
    else:
        saz, sel = np.radians(sun_fallback[0]), np.radians(sun_fallback[1])
        sunv = np.array([np.sin(saz), np.cos(saz)]) / np.tan(sel)
    return out, wind, zg, sunv

# ---------------- hill clouds (user, 2026-12-20 15:30: "Add some thicker clouds as well. Make them look more realistic
# and more clouds near the hills or mountains. so it looks real") ----------------
# Monsoon cloud sits on the ridges of the Ghats: each hill cloud is a small cluster of 3 thick puffs, 150-450 m above the
# real ground (the plate's own height grid, same 1.6x relief), placed on the higher ground the shot sees. It casts its
# shadow on the slope right under it, and each puff is lit on its sun side and greyer on the other, so it reads as a
# body of cloud, not a flat cut-out. --land <kidnap/data or data_east> turns them on.
HILL = {}
BANK = np.radians(68.0)                                  # monsoon wind to the ENE (as the drift)
HLOOK = {"night": dict(op=(0.20, 0.38), size=(0.035, 0.07), tint=(0.36, 0.41, 0.48)),
         "day": dict(op=(0.78, 0.95), size=(0.045, 0.090), tint=(0.95, 0.955, 0.965)),
         "golden": dict(op=(0.74, 0.92), size=(0.040, 0.080), tint=(1.0, 0.90, 0.76))}


def load_land(data_dir, ze=1.6):
    d = np.load(os.path.join(data_dir, "region_grid.npz")); H0 = d["height"].astype(np.float32); HMIN = float(H0.min())
    g = json.load(open(os.path.join(data_dir, "region_vectors.json"), encoding="utf-8"))["grid"]
    ny, nx = H0.shape

    def height_at(x, y):
        gx = np.clip((np.asarray(x) / S + g["w"] / 2) / g["step"], 0, nx - 1.001)
        gy = np.clip((np.asarray(y) / S + g["h"] / 2) / g["step"], 0, ny - 1.001)
        x0 = np.floor(gx).astype(int); y0 = np.floor(gy).astype(int); fx = gx - x0; fy = gy - y0
        h = (H0[y0, x0] * (1 - fx) * (1 - fy) + H0[y0, x0 + 1] * fx * (1 - fy) + H0[y0 + 1, x0] * (1 - fx) * fy
             + H0[y0 + 1, x0 + 1] * fx * fy)
        return (h - HMIN) * ze * S
    return height_at


def hill_clouds(C, kind, n, rng, files, box, span, mid):
    W, H = C["res"]; sn = C["sensor"]; hat = HILL["height_at"]; ze = HILL.get("ze", 1.6); L = HLOOK[kind]
    x0, y0, x1, y1 = box
    cx = rng.uniform(x0 - 0.05 * span, x1 + 0.05 * span, 6000); cy = rng.uniform(y0 - 0.05 * span, y1 + 0.05 * span, 6000)
    hz = hat(cx, cy)
    uv, zc = project(mid, sn, W, H, np.c_[cx, cy, hz])
    on = (zc > 0) & (uv[:, 0] > -0.15 * W) & (uv[:, 0] < 1.15 * W) & (uv[:, 1] > -0.1 * H) & (uv[:, 1] < 1.1 * H)
    if on.sum() < 20:
        return []
    cx, cy, hz, uv = cx[on], cy[on], hz[on], uv[on]
    cut = np.quantile(hz, 0.62)                           # the higher ground in view: ridges, hill tops, the Ghat wall
    hi = np.where(hz >= cut)[0]
    w8 = (hz[hi] - cut) + 1e-4; w8 = w8 / w8.sum()
    out = []; tries = 0
    while len(out) < 5 * n and tries < 600:
        tries += 1
        k = hi[rng.choice(len(hi), p=w8)]
        u, v = uv[k]
        r = np.hypot((u - W / 2) / (W / 2), (v - H / 2) / (H / 2))
        if r < 0.26 and rng.random() < 0.75:               # keep the story's centre mostly clear (zones, routes, pins)
            continue
        if any(np.hypot(c["x"] - cx[k], c["y"] - cy[k]) < 0.05 * span for c in out):
            continue                                       # spread the clusters out along the ridges
        base = rng.uniform(150, 450) * ze * S
        w = span * rng.uniform(*L["size"]); op = rng.uniform(*L["op"])
        bank = BANK + rng.normal(0, 0.35)                  # a bank of cloud lies along the wind (cloud streets)
        ax, ay = np.sin(bank), np.cos(bank)
        npf = int(rng.integers(4, 7))
        for j in range(npf):                               # one bank: a main puff and smaller ones strung along it
            no = int(rng.choice(files)); t = tex(no, pad=True)
            f = 1.0 if j == 0 else rng.uniform(0.45, 0.85)
            step = (j - (npf - 1) / 2) * 0.36 * w
            x = cx[k] + ax * step + rng.normal(0, 0.10 * w); y = cy[k] + ay * step + rng.normal(0, 0.10 * w)
            ground = float(hat(x, y))
            ww = w * f * (1 + 2 * PADF)
            out.append(dict(no=no, x=x, y=y, z=max(ground, hz[k]) + base * (1.0 if j == 0 else rng.uniform(0.8, 1.0)),
                            w=ww, h=ww * t.shape[0] / t.shape[1], rot=bank + np.pi / 2 + rng.normal(0, 0.3),
                            op=op * (1.0 if j == 0 else rng.uniform(0.8, 0.95)), hill=True, zg=ground))
    return out


def quad(c, dx, dy, zz=None):
    cs, sn_ = np.cos(c["rot"]), np.sin(c["rot"]); hw, hh = c["w"] / 2, c["h"] / 2
    loc = np.array([[-hw, -hh], [hw, -hh], [hw, hh], [-hw, hh]]) @ np.array([[cs, sn_], [-sn_, cs]])
    return np.c_[loc[:, 0] + c["x"] + dx, loc[:, 1] + c["y"] + dy, np.full(4, c["z"] if zz is None else zz)]


def warp(t, uv, W, H):
    x0 = max(0, int(np.floor(uv[:, 0].min()))); y0 = max(0, int(np.floor(uv[:, 1].min())))
    x1 = min(W, int(np.ceil(uv[:, 0].max()))); y1 = min(H, int(np.ceil(uv[:, 1].max())))
    if x1 - x0 < 2 or y1 - y0 < 2:
        return None
    th, tw = t.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [tw, 0], [tw, th], [0, th]]), np.float32(uv - [x0, y0]))
    return x0, y0, cv2.warpPerspective(t, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)


JOB = {}


def _init(job):
    JOB.update(job)
    if job.get("water"):                                  # moving river on top of the grade (acv_water.py, 2026-12-19)
        import acv_water
        JOB["W"] = acv_water.Water(job["water"], kind=job["kind"] if job["kind"] in acv_water.SKY else "day",
                                   strength=job.get("water_strength", 0.9))
    if job.get("phase_small") is not None:
        W, H = job["C"]["res"]
        JOB["phase"] = cv2.resize(job["phase_small"], (W, H)).astype(np.float32)


def frame(i):
    J = JOB; C = J["C"]; cam = C["frames"][i - 1]; W, H = C["res"]; sn = C["sensor"]; kind = J["kind"]; L = LOOK[kind]
    a = G._load(os.path.join(J["src"], "f_%04d.png" % i))
    breath = 1 + 0.06 * np.sin(2 * np.pi * ((i - 1) / 24.0) / 6.0 + J["phase"]) if kind == "night" else None
    out = np.clip(grade(kind, a, breath), 0, 1).astype(np.float32)
    if breath is not None:                               # the lights themselves breathe too, not only their glow
        lum = out @ LW
        lm = G.smooth(0.25, 0.6, lum) * G.smooth(0.03, 0.15, out[..., 0] - out[..., 2])
        out = np.clip(out * (1 + (breath - 1) * lm)[..., None], 0, 1)
    if J.get("W") is not None:
        out = J["W"].apply(out, i)
    dx, dy = J["wind"] * (i - 1)
    J["sun2d"] = None
    if any(c.get("hill") for c in J["clouds"]) and C.get("sun"):
        p0 = ground_hit(cam, sn, W, H, W / 2, H / 2, J["zg"]); sv = np.array(C["sun"], np.float64)
        uvs, zz = project(cam, sn, W, H, np.array([p0, p0 + sv * 0.05]))
        dv = uvs[1] - uvs[0]; nd = np.hypot(*dv)
        if (zz > 0).all() and nd > 1e-6:
            J["sun2d"] = (dv / nd).astype(np.float64)
    if L["shadow"] > 0:                                   # cloud shadows on the ground, cast away from the sun
        sh = np.zeros((H, W), np.float32)
        for c in J["clouds"]:
            zg_c = c.get("zg", J["zg"])                      # hill clouds: the ground right under them
            off = -J["sunv"] * (c["z"] - zg_c)
            uv, z = project(cam, sn, W, H, quad(c, dx + off[0], dy + off[1], zg_c))
            if (z <= 0).any():
                continue
            r = warp(tex(c["no"], pad=c.get("hill", False))[..., 3], uv, W, H)
            if r:
                x0, y0, m = r; reg = sh[y0:y0 + m.shape[0], x0:x0 + m.shape[1]]
                m = 1 - (1 - m) ** L.get("body", 1.0)          # the shadow has the same filled shape as its cloud
                np.maximum(reg, m * c["op"] * (1.25 if c.get("hill") else 1.0), out=reg)
        out *= (1 - L["shadow"] * gaussian_filter(sh, L.get("sblur", 9)))[..., None]
    drawn = []
    for c in J["clouds"]:
        uv, z = project(cam, sn, W, H, quad(c, dx, dy))
        if (z > 0).all():
            drawn.append((z.mean(), c, uv))
    zs = [d[0] for d in drawn] or [1.0]
    for zm, c, uv in sorted(drawn, key=lambda d: -d[0]):     # far first
        r = warp(tex(c["no"], pad=c.get("hill", False)), uv, W, H)
        if not r:
            continue
        x0, y0, m = r
        far = (zm - min(zs)) / max(1e-6, max(zs) - min(zs))
        a0 = m[..., 3]
        hillc = c.get("hill", False)
        body = 1 - (1 - a0) ** (2.6 if hillc else L.get("body", 1.0))   # denser body, edges stay soft (hill clouds thicker)
        al = cv2.GaussianBlur(body, (0, 0), 2.6 if hillc else 1.6)[..., None] * c["op"] * (1 - 0.35 * far)
        if hillc:                                              # moist haze round the cloud: it sits in the air, not on top of the picture
            hz_ = cv2.GaussianBlur(body, (0, 0), max(4.0, 0.07 * m.shape[1]))[..., None] * 0.30 * c["op"]
            sub = out[y0:y0 + m.shape[0], x0:x0 + m.shape[1]]
            hcol = np.array(HLOOK[kind]["tint"], np.float32) * 0.92
            out[y0:y0 + m.shape[0], x0:x0 + m.shape[1]] = sub * (1 - hz_) + hcol * hz_
        if hillc:                                              # hill clouds: an even white body (no dark texture fringe), lit below
            col = np.ones_like(m[..., :3]) * np.array(HLOOK[kind]["tint"], np.float32)
        else:
            col = m[..., :3] * np.array(L["tint"], np.float32)
        if hillc and J.get("sun2d") is not None:               # lit on the sun side, greyer away from it: volume
            ab = cv2.GaussianBlur(body, (0, 0), 2.5)
            k_ = float(np.clip(0.05 * m.shape[1], 3, 16)); sx_, sy_ = J["sun2d"]
            a_s = cv2.warpAffine(ab, np.float32([[1, 0, -sx_ * k_], [0, 1, -sy_ * k_]]), (ab.shape[1], ab.shape[0]),
                                 borderMode=cv2.BORDER_CONSTANT, borderValue=0)
            sh_ = np.clip(1.0 + 0.7 * (ab - a_s), 0.80, 1.06)
            core = G.smooth(0.4, 0.95, ab)                     # the thick middle a touch greyer underneath
            sh_ = sh_ * (1 - 0.06 * core)
            yy = np.linspace(0, 1, m.shape[0], dtype=np.float32)[:, None]   # the lower part a soft grey: its shaded underside
            sh_ = sh_ * (1 - 0.14 * G.smooth(0.45, 1.0, yy) * G.smooth(0.2, 0.7, ab))
            col = np.clip(col * sh_[..., None] * np.array([1.0, 1.0, 1.035], np.float32), 0, 1)
        if L.get("shade", 1.0) < 1.0:                          # thick parts white, thin wisps a little grey: reads as a cloud, not a smear
            th = G.smooth(0.15, 0.85, cv2.GaussianBlur(a0, (0, 0), 3.0))
            col = col * (L["shade"] + (1 - L["shade"]) * th)[..., None]
        sub = out[y0:y0 + m.shape[0], x0:x0 + m.shape[1]]
        out[y0:y0 + m.shape[0], x0:x0 + m.shape[1]] = sub * (1 - al) + col * al
    out = G.grain(out, 1.0, np.random.default_rng(1000 + i))
    b = (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)
    if J.get("png"):
        Image.fromarray(b).save(os.path.join(J["png"], "a_%04d.png" % i))
    return b.tobytes()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("cams"); ap.add_argument("out"); ap.add_argument("kind", choices=list(LOOK))
    ap.add_argument("--frames", default=""); ap.add_argument("--first", type=int, default=1); ap.add_argument("--last", type=int, default=0)
    ap.add_argument("--clouds", type=int, default=None, help="default: 10 by day/golden (denser clouds, not crowded), 12 at night")
    ap.add_argument("--seed", type=int, default=3)
    ap.add_argument("--wind", type=float, default=10.0); ap.add_argument("--sun", default="300,40")
    ap.add_argument("--workers", type=int, default=4); ap.add_argument("--png", default="")
    ap.add_argument("--water", default=""); ap.add_argument("--water-strength", type=float, default=0.9)
    ap.add_argument("--land", default="", help="kidnap/data or data_east: turns on hill clouds on the ridges")
    ap.add_argument("--hill", type=int, default=None, help="hill cloud clusters (3 puffs each); default 12 by day, 10 golden, 8 at night")
    ap.add_argument("--ze", type=float, default=1.6)
    A = ap.parse_args()
    if A.land:
        HILL.update(height_at=load_land(A.land, A.ze), ze=A.ze,
                    n=A.hill if A.hill is not None else {"day": 16, "golden": 13, "night": 10}[A.kind])
    if A.clouds is None:
        A.clouds = 12 if A.kind == "night" else 10
    C = json.load(open(A.cams))
    clouds, wind, zg, sunv = plan(C, A.kind, A.clouds, A.seed, A.wind, [float(v) for v in A.sun.split(",")])
    W, H = C["res"]
    rng = np.random.default_rng(A.seed)
    ps = gaussian_filter(rng.normal(0, 1, (H // 8, W // 8)), 6)
    ps = ((ps - ps.min()) / (np.ptp(ps) + 1e-6) * 2 * np.pi).astype(np.float32)
    job = dict(C=C, kind=A.kind, src=A.src, clouds=clouds, wind=wind, zg=zg, sunv=sunv, phase_small=ps, png=A.png,
               water=A.water, water_strength=A.water_strength)
    print("clouds", len(clouds), "wind/frame %.2f m" % (np.hypot(*wind) / S), "sun offset/height", np.round(sunv, 2))
    if A.frames:                                          # stills to check: PNG only
        os.makedirs(A.out, exist_ok=True); job["png"] = A.out; _init(job)
        for f in [int(x) for x in A.frames.split(",")]:
            frame(f)
        print("wrote", A.frames, "to", A.out); sys.exit(0)
    last = A.last or len(C["frames"])
    if A.png:
        os.makedirs(A.png, exist_ok=True)
    ff = G._ffmpeg()
    enc = [ff, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "h264_nvenc", "-preset", "p5", "-cq", os.environ.get("ACV_ALIVE_CQ", "17"),
           "-b:v", "0", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", A.out]
    p = subprocess.Popen(enc, stdin=subprocess.PIPE)
    import multiprocessing as mp
    with mp.Pool(A.workers, initializer=_init, initargs=(job,)) as pool:
        for b in pool.imap(frame, range(A.first, last + 1), chunksize=2):
            p.stdin.write(b)
    p.stdin.close(); p.wait()
    print("wrote", A.out, last - A.first + 1, "frames,", len(clouds), "clouds")
