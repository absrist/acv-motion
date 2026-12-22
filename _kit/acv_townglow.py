"""Town glow on a finished night map plate (2026-12-22, user: "Add glow to the cities on all maps please (night shots)").

The towns in the CH10 night plates are small dull dots. This lifts the lamps themselves and puts a warm light round them,
like the Gopinatham night shot. It works on the graded plate video, so no Blender frames are needed: only warm, lit pixels
are picked up (the land, the water and the forest are blue-green and stay as they are, so the blacks do not lift).

  python -I acv_townglow.py in.mp4 out.mp4 [--gain 1.0] [--until 10.0 --fade 1.5] [--threads 4] [--crf 10]
  python -I acv_townglow.py in.mp4 outdir --stills 72,360          (before | after pictures)
--until / --fade: the glow fades out from that second (S10: the night dissolves to a golden afternoon).
"""
import argparse, os, subprocess, sys
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import acv_grade as G  # noqa: E402


def sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def lamps(W, H, towns, seed=11):
    """a light map with a small cluster of lamps on each town: towns = [(x, y, radius px, how many)] in this frame's pixels.
    Same seed = the same lamps every frame, so the cluster sits on the ground while the camera moves. For towns so far away
    that the render's own lamps are under a pixel. Take x, y from the shot's track file, never by eye."""
    m = np.zeros((H, W), np.float32)
    for k, (x, y, rad, n) in enumerate(towns):
        rng = np.random.default_rng(seed + k * 97)
        d = np.abs(rng.normal(0, .5, n)) * rad; a = rng.uniform(0, 2 * np.pi, n); p = rng.uniform(.45, 1.0, n)
        for px, py, w in zip(x + d * np.cos(a) * 1.25, y + d * np.sin(a) * .7, p):
            ix, iy = int(np.floor(px)), int(np.floor(py))
            if 0 <= ix < W - 1 and 0 <= iy < H - 1:
                u, v = px - ix, py - iy
                m[iy, ix] += w * (1 - u) * (1 - v); m[iy, ix + 1] += w * u * (1 - v); m[iy + 1, ix] += w * (1 - u) * v; m[iy + 1, ix + 1] += w * u * v
    return cv2.GaussianBlur(m, (0, 0), .9 * W / 1920) * 4.0


def glow(f, gain=1.0, extra=None):
    """f = float32 RGB 0..1. Lamps: red well over blue and green, AND lit. Three halos, each soft-capped, laid on with a screen mix."""
    f = f.astype(np.float32); r, b = f[..., 0], f[..., 2]
    warm = sm(0.05, 0.17, r - b) * sm(0.02, 0.09, r - f[..., 1]) * sm(0.12, 0.36, r)      # fields are never redder than green
    h = (r * warm).astype(np.float32)
    if extra is not None: h = h + extra
    H, W = h.shape; s = W / 1920.0
    B = lambda x, k: cv2.GaussianBlur(x, (0, 0), k * s)
    small = cv2.resize(h, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    up = lambda x: cv2.resize(x, (W, H), interpolation=cv2.INTER_LINEAR)
    tight, mid, wide = B(h, 2.2), up(cv2.GaussianBlur(small, (0, 0), 11 * s / 4)), up(cv2.GaussianBlur(small, (0, 0), 38 * s / 4))
    cap = lambda x, k, m: m * (1 - np.exp(-x * k / m))
    out = f
    for lay, col in ((cap(tight, 2.2, .55), (1.0, .74, .42)), (cap(mid, 3.2, .34), (1.0, .55, .17)), (cap(wide, 3.4, .16), (1.0, .46, .10))):
        out = 1 - (1 - out) * (1 - np.clip(lay * gain, 0, 1)[..., None] * np.array(col, np.float32))
    return np.clip(out, 0, 1)


def run(src, out, gain=1.0, until=None, fade=1.5, towns=None, stills=None, threads=4, crf="10"):
    """towns = function(frame index from 0) -> the list lamps() takes, or None."""
    cv2.setNumThreads(threads)
    c = cv2.VideoCapture(src); fps = c.get(5); W, H = int(c.get(3)), int(c.get(4)); n = int(c.get(7)); c.release()
    ff = G._ffmpeg()

    def one(f, i):
        g = gain if until is None else gain * (1 - float(sm(until, until + fade, i / fps)))
        if g <= 0: return f
        return (glow(f / 255.0, g, lamps(W, H, towns(i)) if towns else None) * 255 + .5).astype(np.uint8)

    def read(start=0, count=None):
        cmd = [ff, "-v", "error", "-threads", str(threads)] + (["-ss", f"{start / fps:.4f}"] if start else []) + ["-i", src]
        cmd += (["-frames:v", str(count)] if count else []) + ["-vf", "scale=in_color_matrix=bt709:out_range=full", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
        while True:
            buf = p.stdout.read(W * H * 3)
            if len(buf) < W * H * 3: break
            yield np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        p.wait()

    if stills:
        os.makedirs(out, exist_ok=True); base = os.path.splitext(os.path.basename(src))[0]
        for i in stills:
            f = next(read(i, 1)); g = one(f, i)
            print(base, i, "darkest 5%% %.1f -> %.1f, mean %.1f -> %.1f" % (np.percentile(f, 5), np.percentile(g, 5), f.mean(), g.mean()))
            cv2.imwrite(os.path.join(out, f"{base}_{i:04d}.png"), np.hstack([f, g])[..., ::-1])
        return
    assert not os.path.exists(out), "never overwrite: give a new version name"
    enc = subprocess.Popen([ff, "-v", "error", "-n", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", f"{fps:g}", "-i", "-",
                            "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", crf, "-preset", "medium", "-pix_fmt", "yuv420p",
                            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", out], stdin=subprocess.PIPE)
    k = 0
    for i, f in enumerate(read()):
        enc.stdin.write(one(f, i).tobytes()); k += 1
    enc.stdin.close(); enc.wait(); print(os.path.basename(out), k, "frames of", n, "exit", enc.returncode)
    assert k == n and enc.returncode == 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--gain", type=float, default=1.0); ap.add_argument("--until", type=float); ap.add_argument("--fade", type=float, default=1.5)
    ap.add_argument("--threads", type=int, default=4); ap.add_argument("--crf", default="10"); ap.add_argument("--stills")
    a = ap.parse_args()
    run(a.src, a.out, a.gain, a.until, a.fade, None, [int(v) for v in a.stills.split(",")] if a.stills else None, a.threads, a.crf)
