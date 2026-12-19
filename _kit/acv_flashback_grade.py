"""motion/_kit/acv_flashback_grade.py - the Veerappan FLASHBACK look ("archive", warm), applied after the render.

Look: ChatGPT's "archive" palette (2026-12-20, GPT References/09 Flashback palette), made a little warmer
(user, 2026-12-20: "A little more warmer and we use it"). Same family as the two-tone present: every colour
comes from one aged-ivory ramp, lifted blacks, ONE muted amber for every lamp / window / dusk light,
teal almost gone, soft bloom on lights, vignette, grain ~10%. Moving shots also get a slight gate weave
and an uneven ~1% exposure flicker.

  still:   python -I acv_flashback_grade.py still <in.png> <out.png> [--lo 0.02 --hi 0.82] [--auto] [--lamps 1|0.15]
           --lamps: night shots 1.0 (lamps and windows go amber); day shots 0.15
  frames:  python -I acv_flashback_grade.py seq <frames_dir> <out.mp4> [--fps 24] [--lo --hi] [--workers 6]
           (levels are measured once per shot from 8 sampled frames, so nothing pumps between frames)

--lo/--hi: the input brightness that becomes black / white before the ramp. Clay renders: 0.02/0.82;
the CH01 'rich' renders sit at about 0.18-0.55, so `seq` measures them (1st and 99.5th percentile).
"""
import os, sys, subprocess, argparse
import numpy as np
from PIL import Image, ImageFilter

LUMA = np.array([0.299, 0.587, 0.114], np.float32)
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255.0
# warm archive ramp (v2). v1 (ChatGPT's board, cooler): #13120F #34322E #6B675E #9C978E #CFC8BD #ECE7DE
STOPS = [(0.00, "#17130E"), (0.18, "#3B342B"), (0.38, "#756A5A"), (0.58, "#A89C88"), (0.78, "#D8CCB5"), (1.00, "#F1E6D0")]
AMBER = "#D9A05C"            # the one light colour (v1 #C99962)
XS = np.array([s for s, _ in STOPS], np.float32); CS = np.stack([hx(c) for _, c in STOPS])
FFMPEG = r"C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"


def load(p):
    im = Image.open(p); a = np.asarray(im)
    mx = 65535.0 if a.dtype == np.uint16 or a.max() > 255 else 255.0
    if a.ndim == 2: a = np.stack([a] * 3, -1)
    return a[..., :3].astype(np.float32) / mx


def grade(im, lo=0.02, hi=0.82, seed=7, shift=(0.0, 0.0), flick=1.0, lamps=1.0):
    H, W, _ = im.shape
    lum = im @ LUMA
    l2 = np.clip((lum * flick - lo) / (hi - lo), 0, 1) ** 0.95
    base = np.stack([np.interp(l2, XS, CS[:, k]) for k in range(3)], -1)
    chroma = im - lum[..., None]; mag = np.linalg.norm(chroma, axis=-1) / max(hi - lo, 0.2) * 0.8
    warm = np.clip((im[..., 0] - im[..., 2]) / max(hi - lo, 0.2) * 3.2, 0, 1)      # lamps, windows, dusk
    warm *= np.clip((l2 - 0.35) / 0.40, 0, 1) * lamps     # bright warm light only; day shots: --lamps 0.15 (sunlit trees are not lamps)
    am = hx(AMBER); am_c = am - am @ LUMA
    out = base + warm[..., None] * np.clip(mag * 2.2, 0, 1)[..., None] * am_c * 1.7 + (1 - warm[..., None]) * chroma * 0.08
    hi_ = Image.fromarray((np.clip((out - 0.62) / 0.38, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(12))
    out = out + np.asarray(hi_).astype(np.float32) / 255.0 * 0.18 * np.array([1.0, 0.84, 0.60], np.float32)
    yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    out *= (1 - 0.20 * np.clip(r - 0.45, 0, 1) ** 1.5)[..., None]
    out = np.clip(out, 0.07, 0.94)                     # lifted black, aged white
    if shift != (0.0, 0.0):                            # gate weave: sub-pixel move, 0.6% overscan hides the edge
        s = 1.006; img = Image.fromarray((out * 255 + 0.5).astype(np.uint8))
        cx, cy = W / 2, H / 2
        img = img.transform((W, H), Image.AFFINE, (1 / s, 0, cx - cx / s - shift[0], 0, 1 / s, cy - cy / s - shift[1]), Image.BILINEAR)
        out = np.asarray(img).astype(np.float32) / 255.0
    rng = np.random.default_rng(seed); g = rng.normal(0, 1, (H, W)).astype(np.float32)
    g = np.asarray(Image.fromarray(((g * 0.25 + 0.5).clip(0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32) / 255 - 0.5
    out = np.clip(out + g[..., None] * 0.10, 0, 1)
    return (out * 255 + 0.5).astype(np.uint8)


def measure(paths):
    ls = []
    for p in paths:
        l = load(p) @ LUMA; ls.append(np.percentile(l[::4, ::4], [1, 99.5]))
    a = np.array(ls); return float(a[:, 0].min()) * 0.9, float(a[:, 1].max()) * 1.02


def _job(args):
    i, p, lo, hi, n, lamps = args
    t = i / 24.0
    rng = np.random.default_rng(1000 + i)
    dx = 1.1 * np.sin(2 * np.pi * 0.31 * t) + 0.35 * rng.normal(); dy = 0.7 * np.sin(2 * np.pi * 0.23 * t + 1.3) + 0.25 * rng.normal()
    fl = 1.0 + 0.006 * np.sin(2 * np.pi * 1.7 * t) + 0.005 * rng.normal()
    return grade(load(p), lo, hi, seed=i + 11, shift=(dx, dy), flick=fl, lamps=lamps).tobytes()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("mode"); ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--lo", type=float); ap.add_argument("--hi", type=float); ap.add_argument("--auto", action="store_true"); ap.add_argument("--lamps", type=float, default=1.0)
    ap.add_argument("--fps", type=int, default=24); ap.add_argument("--workers", type=int, default=6); ap.add_argument("--crf", type=int, default=16)
    a = ap.parse_args()
    if a.mode == "still":
        lo, hi = (measure([a.src]) if a.auto else (a.lo if a.lo is not None else 0.02, a.hi if a.hi is not None else 0.82))
        Image.fromarray(grade(load(a.src), lo, hi, lamps=a.lamps)).save(a.out); print("still", a.out, "lo %.3f hi %.3f" % (lo, hi)); return
    fr = sorted(os.path.join(a.src, f) for f in os.listdir(a.src) if f.lower().endswith(".png"))
    lo, hi = (a.lo, a.hi) if a.lo is not None else measure(fr[:: max(1, len(fr) // 8)])
    W, H = Image.open(fr[0]).size
    ff = subprocess.Popen([FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(a.fps), "-i", "-",
                           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", str(a.crf),
                           "-tune", "grain", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", a.out], stdin=subprocess.PIPE)
    from multiprocessing import Pool
    with Pool(a.workers) as pool:
        for b in pool.imap(_job, [(i, p, lo, hi, len(fr), a.lamps) for i, p in enumerate(fr)], chunksize=2): ff.stdin.write(b)
    ff.stdin.close(); ff.wait(); print("seq", a.out, len(fr), "frames, lo %.3f hi %.3f" % (lo, hi))


if __name__ == "__main__":
    main()
