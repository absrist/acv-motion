"""Slow push on a still (Veerappan Flashback 1, 2026-12-20; user: "Pushes on the stills" instead of 3D camera moves).

  python -I acv_push.py <still.png> <out.mp4> --to 0.52,0.55 --zoom 1.08 --seconds 16 [--fps 24] [--grain 1.0]

A zoom toward a fixed point P of the frame (u, v from the top left, 0..1): P stays where it is on screen while
everything around it grows, so the crop never leaves the picture. The zoom is exponential (z = zoom ** t), so the
push looks like one steady speed. Each frame is warped from the 4K still with sub-pixel accuracy (no 1-pixel steps,
the jitter ffmpeg's zoompan gives), then scaled down to 1920x1080 by area averaging, light grain added (acv_grade.grain,
the same as the CH10 plates), H.264 crf 12 (acv_grade's encoder). Make the still at 4K: the push needs the spare pixels.
"""
import os, sys, argparse, subprocess
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acv_grade as G


def load(path):
    a = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    a = a[..., :3][..., ::-1].astype(np.float32) / (65535.0 if a.dtype == np.uint16 else 255.0)
    return np.ascontiguousarray(a)


def frame(src, P, z, size=(1920, 1080), ss=2):
    """the frame at zoom z: a crop of 1/z around c = P + (0.5 - P) / z, warped at ss x the output size, then averaged down"""
    H, W = src.shape[:2]
    cx = (P[0] + (0.5 - P[0]) / z) * W; cy = (P[1] + (0.5 - P[1]) / z) * H
    ow, oh = size[0] * ss, size[1] * ss
    k = ow / (W / z)                                          # output pixels per source pixel
    M = np.float32([[k, 0, ow / 2 - k * cx], [0, k, oh / 2 - k * cy]])
    big = cv2.warpAffine(src, M, (ow, oh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return cv2.resize(big, size, interpolation=cv2.INTER_AREA)


def push(still, out_mp4, to=(0.5, 0.5), zoom=1.08, seconds=16, fps=24, grain=1.0, crf=12, seed=0, fx=None):
    """fx(i, t) -> the 4K picture at time t (e.g. acv_stillwater.StillWater(...).frame for moving water); default the still"""
    src = load(still) if isinstance(still, str) else still; n = int(round(seconds * fps))
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    p = subprocess.Popen(G._enc_cmd(out_mp4, fps, crf), stdin=subprocess.PIPE)
    for i in range(n):
        z = zoom ** (i / max(1, n - 1))
        f = np.clip(frame(fx(i, i / fps) if fx else src, to, z), 0, 1)
        if grain:
            f = G.grain(f, grain, np.random.default_rng(seed * 100000 + i))
        p.stdin.write((f * 255 + 0.5).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    return out_mp4, n


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("still"); ap.add_argument("out")
    ap.add_argument("--to", default="0.5,0.5"); ap.add_argument("--zoom", type=float, default=1.08)
    ap.add_argument("--seconds", type=float, default=16); ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--grain", type=float, default=1.0); ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    print(push(a.still, a.out, tuple(float(x) for x in a.to.split(",")), a.zoom, a.seconds, a.fps, a.grain, seed=a.seed))
