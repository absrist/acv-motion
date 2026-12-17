"""Glow + tone + light grain for the 3D light intro frames (linear .hdr from light_intro_3d.py).
usage: python post_3d.py <in_dir> <out_dir> [--exposure 1.0] [--jpg]   (PNG 16-bit out; --jpg also writes previews)"""
import os, sys, glob, argparse
os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
import numpy as np, cv2
ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--exposure", type=float, default=1.0); ap.add_argument("--bloom", type=float, default=1.0)
ap.add_argument("--jpg", action="store_true"); ap.add_argument("--grain", type=float, default=0.012)
a = ap.parse_args(); os.makedirs(a.dst, exist_ok=True)
def blur(im, s):
    if s < 10: return cv2.GaussianBlur(im, (0, 0), s)
    f = int(s // 4); h, w = im.shape[:2]
    sm = cv2.GaussianBlur(cv2.resize(im, (w // f, h // f), interpolation=cv2.INTER_AREA), (0, 0), s / f)
    return cv2.resize(sm, (w, h), interpolation=cv2.INTER_CUBIC)
for p in sorted(glob.glob(os.path.join(a.src, "*.hdr"))):
    im = cv2.imread(p, cv2.IMREAD_ANYDEPTH | cv2.IMREAD_COLOR)[..., :3][..., ::-1].astype(np.float32) * a.exposure
    R = im.shape[1] / 1920.0
    hi = np.maximum(im - 0.8, 0)                        # only bright light blooms
    glow = sum(blur(hi, s * R) * g for s, g in ((2.5, 0.35), (9, 0.28), (28, 0.18), (80, 0.09), (200, 0.035)))
    x = im + glow * a.bloom
    W2 = 64.0
    y = x * (1 + x / W2) / (1 + x)                       # soft highlight roll-off: hot cores go white, colour stays in the glow
    y = np.clip(y, 0, 1)
    y = np.where(y <= 0.0031308, 12.92 * y, 1.055 * np.power(y, 1 / 2.4) - 0.055)
    rng = np.random.default_rng(abs(hash(os.path.basename(p))) % 2**32)
    n = cv2.GaussianBlur(rng.standard_normal(y.shape[:2]).astype(np.float32), (0, 0), 0.7 * R)
    y = np.clip(y + n[..., None] * a.grain * (0.3 + 0.7 * np.sqrt(y.mean(-1, keepdims=True))), 0, 1)
    base = os.path.splitext(os.path.basename(p))[0]
    cv2.imwrite(os.path.join(a.dst, base + ".png"), (y[..., ::-1] * 65535 + 0.5).astype(np.uint16), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    if a.jpg: cv2.imwrite(os.path.join(a.dst, base + ".jpg"), (y[..., ::-1] * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(base, flush=True)
