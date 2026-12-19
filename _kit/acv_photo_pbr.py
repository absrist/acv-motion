"""acv_photo_pbr.py - turn one seamless photo texture (e.g. a ChatGPT-generated one) into a PBR set for Blender.

    python -I acv_photo_pbr.py <photo.png> <out_dir> <NAME> [--depth 1.0] [--rough 0.35,0.80] [--invert-rough]
                               [--wet-mask puddle.png] [--size 2048]

Writes <NAME>_BaseColor.png (sRGB), <NAME>_Height.png (16-bit), <NAME>_Normal.png (OpenGL, green up),
<NAME>_Roughness.png and a small preview sheet <NAME>_preview.jpg. Every filter wraps around the edges,
so a tileable input stays tileable.

How the maps are made (photos lit evenly from above: dark = deep, bright = high):
  height    = luminance with the large-scale shading removed (difference of blurs) plus a little of the
              broad form, normalised to 0..1
  normal    = Sobel slopes of the height (wrap-around), strength from --depth
  roughness = darker/smoother = wetter = glossier; mapped into --rough (min,max); --invert-rough flips it
Used for the Veerappan village set (2026-12-20). Kit README: Library README "Code kit".
"""
import argparse, os
import numpy as np
from PIL import Image


def _blur(a, sigma):
    """Gaussian blur with wrap-around edges (separable, FFT-free, numpy only)."""
    if sigma <= 0:
        return a
    r = int(3 * sigma + 0.5)
    x = np.arange(-r, r + 1, dtype=np.float32)
    k = np.exp(-x * x / (2 * sigma * sigma)); k /= k.sum()
    out = a
    for axis in (0, 1):
        p = np.concatenate([np.take(out, range(-r, 0), axis=axis), out, np.take(out, range(0, r), axis=axis)], axis=axis)
        acc = np.zeros_like(out)
        for i, w in enumerate(k):
            acc += w * np.take(p, range(i, i + out.shape[axis]), axis=axis)
        out = acc
    return out


def make_set(src, out_dir, name, depth=1.0, rough=(0.35, 0.80), invert_rough=False, size=2048, wet_mask=None):
    os.makedirs(out_dir, exist_ok=True)
    im = Image.open(src).convert("RGB")
    if size and im.size != (size, size) and im.size[0] == im.size[1]:
        im = im.resize((size, size), Image.LANCZOS)
    rgb = np.asarray(im).astype(np.float32) / 255.0
    lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    lum = (0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]) ** (1 / 2.2)
    n = lum.shape[0]
    fine = lum - _blur(lum, n / 64.0)               # crevices and edges
    mid = _blur(lum, n / 512.0) - _blur(lum, n / 16.0)  # tile/clod bodies
    broad = _blur(lum, n / 32.0) - lum.mean()
    h = 0.55 * fine + 0.35 * mid + 0.10 * broad
    lo, hi = np.percentile(h, [0.5, 99.5]); h = np.clip((h - lo) / max(hi - lo, 1e-6), 0, 1)
    # normal (OpenGL: +Y = up the image)
    hs = _blur(h, 0.8) * depth * 6.0
    dx = (np.roll(hs, -1, 1) - np.roll(hs, 1, 1)) * 0.5
    dy = (np.roll(hs, 1, 0) - np.roll(hs, -1, 0)) * 0.5
    nz = np.ones_like(dx); l = np.sqrt(dx * dx + dy * dy + nz * nz)
    nrm = np.stack([-dx / l, -dy / l, nz / l], -1) * 0.5 + 0.5
    # roughness: dark + smooth (low local variance) = wet and glossy
    var = np.sqrt(np.clip(_blur(fine * fine, 2.0), 0, None)); var = var / max(np.percentile(var, 99), 1e-6)
    r = 0.6 * lum + 0.4 * np.clip(var, 0, 1)
    if invert_rough:
        r = 1 - r
    if wet_mask:
        m = np.asarray(Image.open(wet_mask).convert("L").resize((n, n), Image.LANCZOS)).astype(np.float32) / 255
        r = r * (1 - m)
    lo, hi = np.percentile(r, [1, 99]); r = np.clip((r - lo) / max(hi - lo, 1e-6), 0, 1)
    r = rough[0] + (rough[1] - rough[0]) * r
    base = os.path.join(out_dir, name)
    im.save(base + "_BaseColor.png")
    Image.fromarray((h * 65535).astype(np.uint16)).save(base + "_Height.png")
    Image.fromarray((nrm * 255 + 0.5).astype(np.uint8)).save(base + "_Normal.png")
    Image.fromarray((r * 255 + 0.5).astype(np.uint8)).save(base + "_Roughness.png")
    t = 384
    sheet = Image.new("RGB", (t * 4, t))
    for i, a in enumerate([rgb, np.dstack([h] * 3), nrm, np.dstack([r] * 3)]):
        sheet.paste(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((t, t), Image.LANCZOS), (i * t, 0))
    sheet.save(base + "_preview.jpg", quality=88)
    return base


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("photo"); ap.add_argument("out_dir"); ap.add_argument("name")
    ap.add_argument("--depth", type=float, default=1.0)
    ap.add_argument("--rough", default="0.35,0.80")
    ap.add_argument("--invert-rough", action="store_true")
    ap.add_argument("--wet-mask", default=None)
    ap.add_argument("--size", type=int, default=2048)
    a = ap.parse_args()
    lo, hi = (float(v) for v in a.rough.split(","))
    print("wrote", make_set(a.photo, a.out_dir, a.name, a.depth, (lo, hi), a.invert_rough, a.size, a.wet_mask))
