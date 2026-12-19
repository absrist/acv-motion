"""Ridge & Flow look (Bengaluru, 2026-12-19): grade a satellite plate and draw the glowing water lines + labels.

  python -I ridge_flow_still.py <plate.png> <plate_overlay.json> <out.png> [--no-labels]

Look from ChatGPT's "Ridge & Flow" direction (GPT References/Ridge and Flow), refined by its own notes:
  satellite darkened and a little desaturated; the Kaveri = bright blue glow (#39BDF2); the pipeline = thinner pale
  cyan, dimmer than the river (water moved by people); stations = small amber marks (#FFC857); main roads = thin grey;
  few labels, Poppins. Plate + overlay JSON come from build_stage.py (BLR_TEX=sat BLR_PLATE=1), points in 1920x1080.
The line layers are also saved as separate RGBA PNGs (<out>_lines.png, <out>_labels.png) so the same frame can be
animated (draw-on, pulses) in HyperFrames over the graded plate (<out>_plate.png).
"""
import json, os, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

PLATE, OVJ, OUT = sys.argv[1:4]; LABELS = "--no-labels" not in sys.argv
FONT_B = r"S:/ACViO/Assets/_Channel Assets/Fonts/Poppins/Poppins-SemiBold.ttf"
im = cv2.imread(PLATE, cv2.IMREAD_UNCHANGED)
if im.dtype == np.uint16: im = (im / 257.0)
im = im[:, :, :3].astype(np.float32) / 255.0
H, W = im.shape[:2]; k = W / 1920.0
ov = json.load(open(OVJ))

# ---- grade: darker, a little desaturated, cool shadows, warm-neutral highlights, soft vignette ----
lum = im @ np.array([0.114, 0.587, 0.299], np.float32)
im = lum[..., None] + (im - lum[..., None]) * 0.72                  # -28% saturation
im = np.clip(im, 0, 1) ** 1.10 * 0.97                                # darker mids
sh = np.clip(1 - lum * 2.2, 0, 1)[..., None]
im = im * (1 - 0.10 * sh) + np.array([0.11, 0.07, 0.04], np.float32) * 0.10 * sh   # BGR: cool shadows
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H * 0.52) / (H / 2)) ** 2)
im *= (1 - 0.42 * np.clip((r - 0.55) / 0.85, 0, 1) ** 1.6)[..., None]
im = np.clip(im, 0, 1)
blur = cv2.GaussianBlur(im, (0, 0), 18 * k)
im = np.clip(im + (im - blur) * 0.35, 0, 1)                         # a little clarity: hills and fields read
plate = im
cv2.imwrite(os.path.splitext(OUT)[0] + "_plate.png", (plate * 255).astype(np.uint8))


def pts(p):
    return np.array([[a * k, b * k] for a, b, v in p], np.float32)


def draw(layer, lines, col, width, alpha=1.0):
    for p in lines:
        if len(p) < 2: continue
        cv2.polylines(layer, [np.round(pts(p) * 4).astype(np.int32)], False, (*col, alpha), int(round(width * k)),
                      cv2.LINE_AA, shift=2)


def hexbgr(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255.0 for i in (4, 2, 0))


BLUE, CYAN, AMBER, GREY = hexbgr("#39BDF2"), hexbgr("#7FDCEE"), hexbgr("#FFC857"), hexbgr("#C9CCC6")
glow = np.zeros((H, W, 4), np.float32); core = np.zeros((H, W, 4), np.float32)
# roads: thin, quiet
draw(core, [r_["pts"] for r_ in ov.get("roads", []) if r_["kind"] != "outline"], GREY, 0.9, 0.28)
draw(core, [r_["pts"] for r_ in ov.get("roads", []) if r_["kind"] == "outline"], GREY, 0.9, 0.18)
# other rivers (Shimsha, Arkavati, Kanva): faint blue
side = [r_["pts"] for r_ in ov["rivers"] if r_["name"] not in ("Kaveri", "Kabini")]
draw(core, side, BLUE, 1.0, 0.35); draw(glow, side, BLUE, 2.5, 0.12)
kav = [r_["pts"] for r_ in ov["rivers"] if r_["name"] == "Kaveri"]
draw(glow, kav, BLUE, 7.0, 0.9); draw(core, kav, BLUE, 2.2, 1.0)
draw(core, kav, hexbgr("#D8F4FF"), 0.9, 0.9)                           # hot centre
draw(glow, ov["route"], CYAN, 4.5, 0.45); draw(core, ov["route"], CYAN, 1.6, 0.9)

edge = np.clip((H - 1 - yy) / (0.09 * H), 0, 1)[..., None]   # lines fade into the bottom edge (river data ends below frame)
glow *= edge; core *= edge
g = np.zeros_like(glow)
for s_, w_ in ((1.5, 0.30), (5.0, 0.35), (14.0, 0.30)):
    g += cv2.GaussianBlur(glow, (0, 0), s_ * k) * w_
out = plate.copy()
out = 1 - (1 - out) * (1 - np.clip(g[..., :3] * g[..., 3:4] * 0.85, 0, 1))      # screen the glow
out = out * (1 - core[..., 3:4]) + core[..., :3] * core[..., 3:4]
lines_rgba = np.clip(np.dstack([np.clip(g[..., :3] * g[..., 3:4] * 0.55 + core[..., :3] * core[..., 3:4], 0, 1),
                                np.clip(g[..., 3] * 0.45 + core[..., 3], 0, 1)]), 0, 1)
cv2.imwrite(os.path.splitext(OUT)[0] + "_lines.png", (lines_rgba * 255).astype(np.uint8))

# ---- markers + labels (PIL, drawn on a transparent layer) ----
lab = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lab)
F = lambda s: ImageFont.truetype(FONT_B, int(round(s * k)))
P = ov["pins"]


def mark(name, col=(255, 200, 87), size=5):
    if name not in P: return None
    x, y = P[name][0] * k, P[name][1] * k; s = size * k
    d.rectangle([x - s, y - s, x + s, y + s], outline=col + (255,), width=max(1, int(1.6 * k)))
    d.rectangle([x - s * 0.35, y - s * 0.35, x + s * 0.35, y + s * 0.35], fill=col + (255,))
    return x, y


def label(xy, text, sub=None, dx=14, dy=-34, size=17, spacing=0):
    if xy is None: return
    x, y = xy; tx, ty = x + dx * k, y + dy * k
    d.line([x, y, tx, ty + (size + 4) * k * 0.5], fill=(232, 229, 220, 150), width=max(1, int(1.0 * k)))
    f = F(size); kwargs = {}
    left = dx < 0                       # text sits on the far side of the leader, never under it
    anc = "ra" if left else "la"; tx2 = tx - 6 * k if left else tx + 6 * k
    d.text((tx2, ty), text, font=f, fill=(232, 229, 220, 245), anchor=anc)
    if sub:
        d.text((tx2, ty + (size + 5) * k), sub, font=F(size * 0.66), fill=(232, 229, 220, 175), anchor=anc)


if LABELS:
    st = ["Shiva Anicut", "TK Halli", "Harohalli", "Tataguni"]
    for n in st: mark(n, size=4 if n in ("Harohalli", "Tataguni") else 5)
    label(P.get("Shiva Anicut") and (P["Shiva Anicut"][0] * k, P["Shiva Anicut"][1] * k), "Shiva Anicut", "intake on the Kaveri", dx=-210, dy=10)
    label(P.get("TK Halli") and (P["TK Halli"][0] * k, P["TK Halli"][1] * k), "TK Halli", "treatment + pumping", dx=-190, dy=-46)
    b = P.get("Bengaluru")
    if b:
        x, y = b[0] * k, b[1] * k
        d.ellipse([x - 4 * k, y - 4 * k, x + 4 * k, y + 4 * k], fill=(255, 200, 87, 255))
        f = F(26); t = "B E N G A L U R U"
        d.text((x + 18 * k, y - 44 * k), t, font=f, fill=(232, 229, 220, 250))
    # Kaveri name on the river, where it runs east-west in the lower left
    kp = [pts(p) for p in kav]
    if kp:
        allp = np.concatenate(kp)
        sel = allp[(allp[:, 1] > H * 0.55) & (allp[:, 1] < H * 0.85) & (allp[:, 0] > W * 0.55) & (allp[:, 0] < W * 0.75)]
        if len(sel):
            x, y = sel[np.argmin(sel[:, 1])]
            d.text((x, y - 18 * k), "K A V E R I", font=F(18), fill=(160, 222, 250, 240), anchor="md")
lab.save(os.path.splitext(OUT)[0] + "_labels.png")
lab_np = np.asarray(lab).astype(np.float32) / 255.0
lab_bgr = lab_np[..., [2, 1, 0]]; a = lab_np[..., 3:4]
out = out * (1 - a) + lab_bgr * a
# light grain (about 10%)
rng = np.random.default_rng(1)
n = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 0.6 * k)
out = np.clip(out + n[..., None] * 0.018, 0, 1)
cv2.imwrite(OUT, (out * 255).astype(np.uint8))
print("wrote", OUT, W, H)
