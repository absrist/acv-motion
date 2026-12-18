"""Quick look at the Bengaluru master terrain from the air, in Monsoon Concrete, on the CPU.

A height-field ray marcher (one ray per screen column, front to back with a y-buffer): no GPU, no Blender,
a 1920x1080 still in a few seconds. It is a look check of the data and the palette, not the final render
(that is the Blender / Unreal master scene).

  python -I preview_oblique.py <view> [out.jpg]       views: kaveri, ridge, top
"""
import json, math, os, sys
import numpy as np
import cv2

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
OUT = os.path.join(HERE, "previews"); os.makedirs(OUT, exist_ok=True)

g = np.load(os.path.join(DATA, "blr_grid.npz"))
vec = json.load(open(os.path.join(DATA, "blr_vectors.json")))
G = vec["grid"]; STEP = G["step"]; W, H = G["w"], G["h"]
height = g["height"]; NY, NX = height.shape

hexc = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
BASE = 800.0   # metres: the plateau level the relief is exaggerated around
SLATE, BASALT, AMBER, TEAL, RED, LIME = map(hexc, ["#202D30", "#0B1215", "#D9944A", "#3C9C9A", "#C65343", "#E7E0D2"])

VIEWS = {
    # cam x, y (m, east/north of the grid centre), cam height above sea (m), yaw (deg from north), pitch down (deg), fov, exaggeration
    "kaveri": dict(cam=(-40000, -50000), alt=5200, yaw=33, pitch=13, fov=50, ex=1.8, sun=(235, 26)),
    "ridge": dict(cam=(1000, 12000), alt=3300, yaw=27, pitch=13, fov=50, ex=3.0, sun=(250, 22)),
    "top": None,
}


def to_xy(lat, lon):
    return (lon - G["clon"]) * G["mx"], (lat - G["clat"]) * G["my"]


def grid_px(x, y):
    return (np.asarray(x) + W / 2) / STEP, (np.asarray(y) + H / 2) / STEP


def shade_map(ex, sun_az, sun_alt):
    gy, gx = np.gradient((height - BASE) * ex, STEP)
    nrm = np.dstack([-gx, -gy, np.ones_like(gx)]); nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    a, e = math.radians(sun_az), math.radians(sun_alt)
    L = np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)])
    lam = np.clip(nrm @ L, 0, 1)
    sky = 0.5 + 0.5 * nrm[..., 2]
    # cavity: low spots against their surroundings (valleys read darker, ridges catch light)
    blur = cv2.GaussianBlur(height, (0, 0), 6)
    cav = np.clip((height - blur) / 25.0, -1, 1)
    return lam, sky, cav


def colour_map(ex, sun):
    lam, sky, cav = shade_map(ex, *sun)
    hn = np.clip((height - 600) / 500.0, 0, 1)[..., None]
    base = SLATE * (1.0 + 0.55 * hn) + np.array([0.02, 0.025, 0.02])          # higher ground a little lighter
    col = base * (0.35 + 1.25 * lam[..., None] + 0.35 * sky[..., None]) * (1 + 0.25 * cav[..., None])
    lakes, streams, kav, city = g["lakes"] > 0, g["streams"] > 0, g["kaveri"] > 0, g["city"] > 0
    col[city] = col[city] * 1.08 + 0.015                                       # a slight concrete lift inside the city
    wcol = TEAL * (0.75 + 0.35 * sky[..., None])
    col[streams] = col[streams] * 0.45 + wcol[streams] * 0.55
    col[lakes | kav] = wcol[lakes | kav]
    img = (np.clip(col, 0, 1) * 255).astype(np.uint8)
    # lines: city outline + ORR in amber, stations as amber dots
    def poly(pts, colr, th):
        p = np.stack(grid_px(*np.array(pts, np.float32).T), 1)
        cv2.polylines(img, [np.round(p * 4).astype(np.int32)], False, tuple(int(v * 255) for v in colr), th, cv2.LINE_AA, shift=2)
    poly(vec["outline"] + vec["outline"][:1], AMBER, 2)
    for s in vec["orr"]:
        poly(s, AMBER * 0.8, 1)
    for s in vec["stations"]:
        gx_, gy_ = grid_px(s["x"], s["y"])
        cv2.circle(img, (int(gx_), int(gy_)), 7, tuple(int(v * 255) for v in AMBER), -1, cv2.LINE_AA)
    return img.astype(np.float32) / 255


def render(view, wpx=1920, hpx=1080, ss=2):
    v = VIEWS[view]
    cmap = colour_map(v["ex"], v["sun"])
    hx = BASE + (height - BASE) * v["ex"]          # exaggerate relief around the plateau level, not sea level
    Wp, Hp = wpx * ss, hpx * ss
    f = (Wp / 2) / math.tan(math.radians(v["fov"] / 2))
    cx, cy = v["cam"]; ch = v["alt"]
    yaw = math.radians(v["yaw"])
    horizon = Hp / 2 - f * math.tan(math.radians(v["pitch"]))
    cols = np.arange(Wp) - Wp / 2 + 0.5
    off = np.arctan(cols / f)
    ang = yaw + off
    d = np.geomspace(150, 160000, 3200)
    D, A = np.meshgrid(d, ang, indexing="ij")
    X = cx + D * np.sin(A); Y = cy + D * np.cos(A)
    gxp, gyp = grid_px(X, Y)
    gxp = gxp.astype(np.float32); gyp = gyp.astype(np.float32)
    hz = cv2.remap(hx.astype(np.float32), gxp, gyp, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=float(hx.min()))
    rgb = np.dstack([cv2.remap(cmap[..., k], gxp, gyp, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for k in range(3)])
    z = D * np.cos(off)[None, :]
    sy = horizon - (hz - ch) * f / z
    # haze with distance (humid monsoon air), a little warmer towards the sun side
    haze = np.array([0.50, 0.55, 0.55]) * 0.9
    k = 1 - np.exp(-D / 26000.0)
    rgb = rgb * (1 - k[..., None]) + haze * k[..., None]
    rows = np.arange(Hp)
    sky_top, sky_low = SLATE * 1.25, np.array([0.62, 0.66, 0.65])
    t = np.clip((rows - 0) / max(horizon + Hp * 0.05, 1), 0, 1)[:, None]
    img = np.empty((Hp, Wp, 3), np.float32)
    img[:] = (sky_top * (1 - t) + sky_low * t)[:, None, :]
    for c in range(Wp):
        rm = np.minimum.accumulate(sy[:, c])
        i = np.searchsorted(-rm, -rows, side="left")
        hit = i < len(d)
        img[hit, c] = rgb[i[hit], c]
    img = cv2.resize(img, (wpx, hpx), interpolation=cv2.INTER_AREA)
    # gentle grade: lift blacks a touch, light grain (well under 15 %)
    img = np.clip(img * 0.97 + 0.02, 0, 1)
    rng = np.random.default_rng(7)
    img = np.clip(img + rng.normal(0, 0.012, img.shape[:2])[..., None], 0, 1)
    return (img[..., ::-1] * 255).astype(np.uint8)


def render_top(wpx=1600):
    cmap = colour_map(3.0, (315, 40))
    img = np.flipud(cmap)
    hpx = int(wpx * NY / NX)
    img = cv2.resize(img, (wpx, hpx), interpolation=cv2.INTER_AREA)
    return (img[..., ::-1] * 255).astype(np.uint8)


if __name__ == "__main__":
    view = sys.argv[1] if len(sys.argv) > 1 else "kaveri"
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(OUT, f"blr_terrain_{view}_v1.jpg")
    im = render_top() if view == "top" else render(view)
    cv2.imwrite(out, im, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(out, im.shape)
