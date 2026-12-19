"""motion/_kit/acv_flashback_grade.py <in.png> <out.png>  (Veerappan flashbacks, test v1, waiting for the user's pick).
Flashback grade test (ChatGPT's 'archive' palette, 2026-12-20): luminance onto an aged ivory ramp, lifted blacks,
warm lights pulled to one muted amber, teal nearly grey, soft bloom, vignette, grain ~10%."""
import sys, numpy as np
from PIL import Image, ImageFilter
src, out = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(src).convert("RGB")).astype(np.float32) / 255.0
H, W, _ = im.shape
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255.0
stops = [(0.00, "#13120F"), (0.18, "#34322E"), (0.38, "#6B675E"), (0.58, "#9C978E"), (0.78, "#CFC8BD"), (1.00, "#ECE7DE")]
lum = im @ np.array([0.299, 0.587, 0.114], np.float32)
l2 = np.clip((lum - 0.02) / 0.80, 0, 1) ** 0.95          # gentle contrast, highlights reach the ivory
xs = np.array([s for s, _ in stops]); cs = np.stack([hx(c) for _, c in stops])
base = np.stack([np.interp(l2, xs, cs[:, k]) for k in range(3)], -1)
chroma = im - lum[..., None]; mag = np.linalg.norm(chroma, axis=-1)
warm = np.clip((im[..., 0] - im[..., 2]) * 4.0, 0, 1)    # orange lamps / windows
amber = hx("#C99962"); amber_c = amber - amber @ np.array([0.299, 0.587, 0.114], np.float32)
out_ = base + warm[..., None] * np.clip(mag * 2.2, 0, 1)[..., None] * amber_c * 1.6 + (1 - warm[..., None]) * chroma * 0.12
hi = Image.fromarray((np.clip((out_ - 0.62) / 0.38, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(12))
out_ = out_ + np.asarray(hi).astype(np.float32) / 255.0 * 0.18 * np.array([1.0, 0.86, 0.66], np.float32)
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
out_ *= (1 - 0.20 * np.clip(r - 0.45, 0, 1) ** 1.5)[..., None]
out_ = np.clip(out_, 0.07, 0.94)                           # lifted black, aged white
rng = np.random.default_rng(7); g = rng.normal(0, 1, (H, W)).astype(np.float32)
g = np.asarray(Image.fromarray(((g * 0.25 + 0.5).clip(0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32) / 255 - 0.5
out_ = np.clip(out_ + g[..., None] * 0.10, 0, 1)
Image.fromarray((out_ * 255 + 0.5).astype(np.uint8)).save(out)
print("saved", out, "mean %.3f" % out_.mean())
