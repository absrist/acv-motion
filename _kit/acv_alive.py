"""Make a wide shot built from ONE still feel alive (Veerappan CH10, 2026-12-19).

User: "For wider shots like showing the ariel view, you can use the picture and show motion graphics on it (But first
check if it looks good)". ChatGPT's layer plan the same day: thin clouds that drift, town lights that breathe 5-15 %,
"Don't animate every layer simultaneously. The camera should be almost imperceptible."

  python -I acv_alive.py <frames_dir> <cams.json> <out.mp4> <night|day|golden> [--first 1] [--last N]
         [--clouds 12] [--seed 3] [--wind 1800] [--workers 6] [--png <dir>]

Bottom to top: the projected frames (kidnap/proj_still.py shot) -> grade with glow (acv_grade night_glow / day_glow)
-> thin clouds pinned to the land: each a flat quad 0.6-1.6 km above the highest hills, warped with every frame's real
camera (cams.json), so it keeps true parallax and drifts with the wind (Resource Boy cloud PNGs, E:/Overlays; the
user's licence: films only, never the files) -> day: their soft shadows on the ground, offset away from the sun ->
night: town lights that breathe +-6 %, out of step across the map -> light grain -> H.264 (NVENC) for review.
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
LOOK = {"night": dict(grade=lambda a, b: G.night_glow(a, breath=b), tint=(0.30, 0.35, 0.42), op=(0.10, 0.26), size=(0.05, 0.11), shadow=0.0),
        "day": dict(grade=lambda a, b: G.day_glow(a), tint=(0.86, 0.88, 0.90), op=(0.30, 0.60), size=(0.05, 0.12), shadow=0.22),
        "golden": dict(grade=lambda a, b: G.day_glow(a, base=G.rich_golden), tint=(0.95, 0.86, 0.72), op=(0.25, 0.50), size=(0.05, 0.11), shadow=0.25)}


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


def load_cloud(no, maxw=900):
    im = Image.open(os.path.join(CLOUDS, f"{no:02d}.png")).convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    if im.width > maxw:
        im = im.resize((maxw, max(2, int(im.height * maxw / im.width))), Image.LANCZOS)
    return np.asarray(im).astype(np.float32) / 255.0


def plan(C, kind, n, seed, wind_m, sun):
    """cloud quads over the land the shot sees (first, middle and last frame), thinner over the middle of the frame"""
    rng = np.random.default_rng(seed)
    W, H = C["res"]; sn = C["sensor"]; fr = C["frames"]
    zlo, zhi = C["terrain_min"][2], C["terrain_max"][2]; zg = zlo + 0.35 * (zhi - zlo)
    pts = np.array([ground_hit(c, sn, W, H, px, py, zg) for c in (fr[0], fr[len(fr) // 2], fr[-1])
                    for px, py in ((0, 0), (W, 0), (0, H), (W, H), (W / 2, H / 2))])
    x0, y0 = pts[:, :2].min(0); x1, y1 = pts[:, :2].max(0); span = max(x1 - x0, y1 - y0)
    L = LOOK[kind]; files = sorted(int(os.path.basename(f)[:-4]) for f in glob.glob(os.path.join(CLOUDS, "*.png")) if os.path.basename(f)[:-4].isdigit())
    mid = fr[len(fr) // 2]; out = []
    while len(out) < n:
        x, y = rng.uniform(x0 - 0.1 * span, x1 + 0.1 * span), rng.uniform(y0 - 0.1 * span, y1 + 0.1 * span)
        z = zhi + rng.uniform(600, 1600) * S
        (u, v), d = project(mid, sn, W, H, np.array([[x, y, z]]))[0][0], 0
        r = np.hypot((u - W / 2) / (W / 2), (v - H / 2) / (H / 2))
        if r < 0.25 and rng.random() < 0.7:            # keep the middle of the frame (the story) mostly clear
            continue
        w = span * rng.uniform(*L["size"])
        tex = load_cloud(int(rng.choice(files)))
        out.append(dict(x=x, y=y, z=z, w=w, h=w * tex.shape[0] / tex.shape[1], rot=rng.uniform(0, np.pi), tex=tex,
                        op=rng.uniform(*L["op"]) * (0.45 + 0.55 * G.smooth(0.2, 0.6, r))))
    ang = np.radians(rng.uniform(60, 75) if kind != "night" else rng.uniform(220, 240))      # monsoon to ENE; Nov wind to SW
    wind = np.array([np.sin(ang), np.cos(ang)]) * wind_m * S / max(1, len(fr) - 1)
    saz, sel = np.radians(sun[0]), np.radians(sun[1])
    return out, wind, zg, np.array([np.sin(saz), np.cos(saz)]) / np.tan(sel)


def quad(c, dx, dy, zz=None):
    cs, sn_ = np.cos(c["rot"]), np.sin(c["rot"]); hw, hh = c["w"] / 2, c["h"] / 2
    loc = np.array([[-hw, -hh], [hw, -hh], [hw, hh], [-hw, hh]]) @ np.array([[cs, sn_], [-sn_, cs]])
    return np.c_[loc[:, 0] + c["x"] + dx, loc[:, 1] + c["y"] + dy, np.full(4, c["z"] if zz is None else zz)]


def warp(tex, uv, W, H):
    x0 = max(0, int(np.floor(uv[:, 0].min()))); y0 = max(0, int(np.floor(uv[:, 1].min())))
    x1 = min(W, int(np.ceil(uv[:, 0].max()))); y1 = min(H, int(np.ceil(uv[:, 1].max())))
    if x1 - x0 < 2 or y1 - y0 < 2:
        return None
    th, tw = tex.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [tw, 0], [tw, th], [0, th]]), np.float32(uv - [x0, y0]))
    return x0, y0, cv2.warpPerspective(tex, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))


JOB = {}


def _init(job):
    JOB.update(job)


def frame(i):
    J = JOB; C = J["C"]; cam = C["frames"][i - 1]; W, H = C["res"]; sn = C["sensor"]; L = LOOK[J["kind"]]
    a = G._load(os.path.join(J["src"], "f_%04d.png" % i))
    t = (i - 1) / 24.0
    breath = None
    if J["kind"] == "night":
        breath = 1 + 0.06 * np.sin(2 * np.pi * t / 6.0 + J["phase"])
    out = np.clip(L["grade"](a, breath), 0, 1).astype(np.float32)
    if breath is not None:                               # the lights themselves breathe too, not only their glow
        lum = out @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        lm = G.smooth(0.25, 0.6, lum) * G.smooth(0.03, 0.15, out[..., 0] - out[..., 2])
        out = np.clip(out * (1 + (breath - 1) * lm)[..., None], 0, 1)
    dx, dy = J["wind"] * (i - 1)
    if L["shadow"] > 0:                                   # cloud shadows on the ground, away from the sun
        sh = np.zeros((H, W), np.float32)
        for c in J["clouds"]:
            off = -J["sunv"] * (c["z"] - J["zg"])
            uv, z = project(cam, sn, W, H, quad(c, dx + off[0], dy + off[1], J["zg"]))
            if (z <= 0).any():
                continue
            r = warp(c["tex"][..., 3], uv, W, H)
            if r:
                x0, y0, m = r; sh[y0:y0 + m.shape[0], x0:x0 + m.shape[1]] = np.maximum(sh[y0:y0 + m.shape[0], x0:x0 + m.shape[1]], m * c["op"])
        out *= (1 - L["shadow"] * gaussian_filter(sh, 9))[..., None]
    drawn = []
    for c in J["clouds"]:
        uv, z = project(cam, sn, W, H, quad(c, dx, dy))
        if (z > 0).all():
            drawn.append((z.mean(), c, uv))
    zs = [d[0] for d in drawn] or [1]
    for zm, c, uv in sorted(drawn, key=lambda d: -d[0]):     # far first
        r = warp(c["tex"], uv, W, H)
        if not r:
            continue
        x0, y0, m = r
        far = (zm - min(zs)) / max(1e-6, max(zs) - min(zs))
        al = cv2.GaussianBlur(m[..., 3], (0, 0), 1.6)[..., None] * c["op"] * (1 - 0.35 * far)
        sub = out[y0:y0 + m.shape[0], x0:x0 + m.shape[1]]
        out[y0:y0 + m.shape[0], x0:x0 + m.shape[1]] = sub * (1 - al) + m[..., :3] * np.array(L["tint"], np.float32) * al
    out = G.grain(out, 1.0, np.random.default_rng(1000 + i))
    b = (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)
    if J.get("png"):
        Image.fromarray(b).save(os.path.join(J["png"], "a_%04d.png" % i))
    return b.tobytes()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("cams"); ap.add_argument("out"); ap.add_argument("kind", choices=list(LOOK))
    ap.add_argument("--first", type=int, default=1); ap.add_argument("--last", type=int, default=0)
    ap.add_argument("--clouds", type=int, default=12); ap.add_argument("--seed", type=int, default=3)
    ap.add_argument("--wind", type=float, default=1800.0); ap.add_argument("--sun", default="300,40")
    ap.add_argument("--workers", type=int, default=6); ap.add_argument("--png", default="")
    A = ap.parse_args()
    C = json.load(open(A.cams))
    last = A.last or len(C["frames"])
    clouds, wind, zg, sunv = plan(C, A.kind, A.clouds, A.seed, A.wind, [float(v) for v in A.sun.split(",")])
    W, H = C["res"]
    rng = np.random.default_rng(A.seed)
    phase = gaussian_filter(rng.normal(0, 1, (H // 8, W // 8)), 6)
    phase = cv2.resize((phase - phase.min()) / (np.ptp(phase) + 1e-6) * 2 * np.pi, (W, H)).astype(np.float32)
    if A.png:
        os.makedirs(A.png, exist_ok=True)
    job = dict(C=C, kind=A.kind, src=A.src, clouds=clouds, wind=wind, zg=zg, sunv=sunv, phase=phase, png=A.png)
    ff = G._ffmpeg()
    enc = [ff, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "h264_nvenc", "-preset", "p5", "-cq", "17",
           "-b:v", "0", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", A.out]
    p = subprocess.Popen(enc, stdin=subprocess.PIPE)
    import multiprocessing as mp
    with mp.Pool(A.workers, initializer=_init, initargs=(job,)) as pool:
        for b in pool.imap(frame, range(A.first, last + 1), chunksize=2):
            p.stdin.write(b)
    p.stdin.close(); p.wait()
    print("wrote", A.out, last - A.first + 1, "frames,", len(clouds), "clouds")
