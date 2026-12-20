"""Chapter I, I-08 (3:00-3:20, 2026-12-20, PC): Talavadi police station and the farm, the day after the raid.
The CH10 DAY still of the Talavadi plateau (K04, the approved CH10 look, day_glow: the morning after; the night still
was too dark for it) with an eased 1.9x push whose centre drifts from the frame centre to Talavadi, so the police
station and the farm come from the top-left to the middle of the frame; light grain.
22 s = 20 s + 1 s handles. Overlay: hf-veerappan/build_ch01_i08_v1.py.

  python -I i08_plate.py [out.mp4]
"""
import os, sys
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, r"C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/_kit")
import acv_grade as G, acv_push as AP

STILL = r"S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/CH10 kidnap plates/S10 S12 stills v2 (4K)/CH10_S12_K04_day_4k_v2.png"
OUT = r"S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/CH01_I08_talavadi_v1/CH01_I08_talavadi_plate_v1.mp4"
TARGET, ZOOM, SEC, FPS = (0.263, 0.34), 1.9, 22, 24       # the crop centre at the end (clamped inside the still)
N = SEC * FPS
_S = {}


def _init():
    _S["src"] = AP.load(STILL)


def ease(t):
    return t * t * (3 - 2 * t)


def view(i):
    """zoom and crop centre (fractions of the still) at frame i: eased exponential zoom, the centre eased toward TARGET"""
    e = ease(i / (N - 1)); z = ZOOM ** e
    cx = 0.5 + (TARGET[0] - 0.5) * e; cy = 0.5 + (TARGET[1] - 0.5) * e
    m = 0.5 / z
    return z, min(max(cx, m), 1 - m), min(max(cy, m), 1 - m)


def crop(src, z, cx, cy, size=(1920, 1080), ss=2):
    import cv2
    H, W = src.shape[:2]; ow, oh = size[0] * ss, size[1] * ss
    k = ow / (W / z)
    M = np.float32([[k, 0, ow / 2 - k * cx * W], [0, k, oh / 2 - k * cy * H]])
    big = cv2.warpAffine(src, M, (ow, oh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return cv2.resize(big, size, interpolation=cv2.INTER_AREA)


def one(i):
    f = G.day_glow(np.clip(crop(_S["src"], *view(i)), 0, 1))
    f = G.grain(np.clip(f, 0, 1), 1.0, np.random.default_rng(800000 + i))
    return (np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes()


if __name__ == "__main__":
    import subprocess
    out = sys.argv[1] if len(sys.argv) > 1 else OUT
    os.makedirs(os.path.dirname(out), exist_ok=True)
    p = subprocess.Popen(G._enc_cmd(out, FPS, 12), stdin=subprocess.PIPE)
    with Pool(6, initializer=_init) as pool:
        for b in pool.imap(one, range(N), chunksize=4):
            p.stdin.write(b)
    p.stdin.close(); p.wait(); print("wrote", out, N, "frames")
