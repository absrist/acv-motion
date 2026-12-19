"""Veerappan cold open: a moving shot from ONE big still of the farm (2026-12-20).

A slow push on a 4K render (parallax of a few-percent push is under a pixel), the TV's light flickering in the old
house (TV-on minus TV-off render), and rain + mist from motion/_kit/acv_twotone.py drawn fresh every frame, so the
picture lives like footage while Blender renders only two stills.

  python -I farm_motion.py <tvon.png> <tvoff.png> <mist.png> <out.mp4> --sec 40 --zoom 1.0 1.08 --focus 0.5 0.5
        [--rain 1.0] [--fps 24] [--workers 6] [--tv 1.0]

--focus: the point the push moves toward (0-1 of the frame), e.g. the lit window. Frames go to <out>_frames/.
"""
import argparse, glob, math, os, subprocess, sys
from multiprocessing import Pool
import cv2, numpy as np

sys.path.insert(0, r"C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/_kit")
import acv_twotone as TT

FF = r"C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"
G = {}


def _init(on, off, mist, a):
    G["on"] = TT.load(on); G["off"] = TT.load(off)
    m = TT.load(mist); G["mist"] = m[..., 0] if m.ndim == 3 else m
    G["a"] = a


def ease(t):
    return t * t * (3 - 2 * t)


def tv_level(f, fps):
    """a TV's light: small fast flutter plus a jump every few seconds (a cut on screen)"""
    t = f / fps
    cut = math.floor(t / 2.7 + 0.37 * math.sin(t * 0.41))
    rng = np.random.default_rng(1000 + cut); base = rng.uniform(0.65, 1.15)
    return base * (1 + 0.06 * math.sin(t * 13.1) + 0.04 * math.sin(t * 29.7 + 1.3))


def crop(im, z, cx, cy, W=1920, H=1080):
    h, w = im.shape[:2]; cw, ch = w / z, h / z
    x0 = min(max(cx * w - cw / 2, 0), w - cw); y0 = min(max(cy * h - ch / 2, 0), h - ch)
    M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if z < 1.9 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def _job(f):
    a = G["a"]; n = a.n
    t = ease(f / max(n - 1, 1)); z = a.zoom[0] + (a.zoom[1] - a.zoom[0]) * t
    cx = 0.5 + (a.focus[0] - 0.5) * t; cy = 0.5 + (a.focus[1] - 0.5) * t
    on, off = crop(G["on"], z, cx, cy), crop(G["off"], z, cx, cy)
    mist = crop(G["mist"], z, cx, cy)
    img = off + (on - off) * (tv_level(f, a.fps) * a.tv)
    out = TT.grade(np.clip(img, 0, 1), mist, a.rain, a.seed + f)
    TT.save(os.path.join(a.frames, "f_%04d.png" % (f + 1)), out)
    return f


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("on"); ap.add_argument("off"); ap.add_argument("mist"); ap.add_argument("out")
    ap.add_argument("--sec", type=float, default=20); ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--zoom", type=float, nargs=2, default=(1.0, 1.06)); ap.add_argument("--focus", type=float, nargs=2, default=(0.5, 0.5))
    ap.add_argument("--rain", type=float, default=1.0); ap.add_argument("--tv", type=float, default=1.0)
    ap.add_argument("--seed", type=int, default=0); ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args(); a.n = int(round(a.sec * a.fps))
    a.frames = os.path.splitext(a.out)[0] + "_frames"; os.makedirs(a.frames, exist_ok=True)
    todo = [f for f in range(a.n) if not os.path.exists(os.path.join(a.frames, "f_%04d.png" % (f + 1)))]
    with Pool(a.workers, _init, (a.on, a.off, a.mist, a)) as P:
        for k, _ in enumerate(P.imap_unordered(_job, todo, chunksize=4)):
            if k % 48 == 0: print("frames", k, "/", len(todo), flush=True)
    subprocess.run([FF, "-y", "-loglevel", "error", "-framerate", str(a.fps), "-i", os.path.join(a.frames, "f_%04d.png"),
                    "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "14",
                    "-tune", "grain", "-preset", "slow", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    a.out], check=True)
    print("WROTE", a.out, a.n, "frames", flush=True)
