"""Bengaluru Blender stages, step 1b (PC): the stage's buildings, from the master Microsoft footprints.

  python -I prep_stage_buildings.py kaveri

Run after prep_stage.py (reads the stage grid from inputs/height.npz). Writes inputs/buildings.npz (under 50 MB, so it
syncs to the Mac): per building its centre in stage metres, its ring as int16 decimetre offsets from the centre, an
estimated height (Microsoft has none for India) and wall / roof colours. Heights and colours follow the master city
rules (terrain/build_city_meshes.py v2, checked against real aerials 2026-12-19): a sea of G+1..G+3 houses, some
5-8 storey blocks, rare towers; white and cream painted concrete walls, grey concrete roofs, some terracotta.
Source: Microsoft Global ML Building Footprints (ODbL).
"""
import json, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TER = os.path.join(HERE, "..", "terrain", "data")
STAGE = sys.argv[1] if len(sys.argv) > 1 else "kaveri"
IN = os.path.join(HERE, STAGE, "inputs")
FLOOR = 3.2
t0 = time.time()

gs = json.loads(str(np.load(os.path.join(IN, "height.npz"))["grid"]))
G = json.load(open(os.path.join(TER, "blr_vectors.json")))["grid"]
B = np.load(os.path.join(TER, "blr_buildings.npz"))
rxy, rs, area, cx, cy = B["ring_xy"], B["ring_start"], B["area"], B["cx"], B["cy"]
n = len(area)


def to_stage(x, y):
    lon = x / G["mx"] + G["clon"]; lat = y / G["my"] + G["clat"]
    return (lon - gs["clon"]) * gs["mx"], (lat - gs["clat"]) * gs["my"]


# same seeded rules as the master city, so a building gets the same height and colour everywhere
rng = np.random.default_rng(7)
fl = np.where(area < 60, 1 + rng.integers(0, 2, n),
     np.where(area < 200, 2 + rng.integers(0, 3, n),
     np.where(area < 800, 3 + rng.integers(0, 3, n), 3 + rng.integers(0, 4, n))))
mid = (area > 300) & (rng.random(n) < 0.10)
fl = np.where(mid, fl + rng.integers(2, 5, n), fl)
tall = (area > 1500) & (rng.random(n) < 0.06)
fl = np.where(tall, 8 + rng.integers(0, 13, n), fl)
bh = fl * FLOOR + rng.uniform(-0.5, 0.7, n)


def hexc(s): return np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


wpal = np.array([hexc(h) for h in ("#E8E4DA", "#DDD7C9", "#EFECE4", "#D2CEC4", "#D9CBB4", "#C4CACA", "#DCC2AE", "#BFC0B8")])
wcol = wpal[rng.choice(len(wpal), n, p=[0.26, 0.20, 0.16, 0.14, 0.08, 0.06, 0.05, 0.05])] * rng.uniform(0.9, 1.04, (n, 1))
rpal = np.array([hexc(h) for h in ("#A6A6A0", "#B5B3AB", "#94968F", "#CBC8BF", "#987C69", "#6E7272")])
rcol = rpal[rng.choice(len(rpal), n, p=[0.34, 0.22, 0.16, 0.12, 0.08, 0.08])] * rng.uniform(0.9, 1.06, (n, 1))

sx, sy = to_stage(cx.astype(np.float64), cy.astype(np.float64))
keep = (np.abs(sx) < gs["w"] / 2 - 50) & (np.abs(sy) < gs["h"] / 2 - 50)
cnt = (rs[1:] - rs[:-1]).astype(np.int64)
keep &= (cnt >= 3) & (cnt <= 64)
ki = np.flatnonzero(keep)
kc = cnt[ki]
src = np.concatenate([np.arange(rs[i], rs[i + 1]) for i in ki]) if len(ki) < 2000 else None
if src is None:      # vectorised gather of every kept ring's points
    own = np.repeat(np.arange(len(ki)), kc)
    starts = np.concatenate([[0], np.cumsum(kc)[:-1]])
    src = rs[ki][own] + (np.arange(int(kc.sum())) - starts[own])
px, py = to_stage(rxy[src, 0].astype(np.float64), rxy[src, 1].astype(np.float64))
own = np.repeat(np.arange(len(ki)), kc)
off = np.stack([(px - sx[ki][own]) * 10, (py - sy[ki][own]) * 10], 1)
ok = np.abs(off).max(1) < 32000
bad = np.unique(own[~ok])
print("buildings kept", len(ki), "of", n, "rings too big", len(bad))
np.savez_compressed(os.path.join(IN, "buildings.npz"),
                    cx=sx[ki].astype(np.float32), cy=sy[ki].astype(np.float32),
                    off=np.clip(off, -32000, 32000).astype(np.int16),
                    ring_start=np.concatenate([[0], np.cumsum(kc)]).astype(np.int32),
                    h=bh[ki].astype(np.float16), area=area[ki].astype(np.float32),
                    wall=np.clip(wcol[ki], 0, 255).astype(np.uint8), roof=np.clip(rcol[ki], 0, 255).astype(np.uint8))
print("wrote", os.path.getsize(os.path.join(IN, "buildings.npz")) // 1e6, "MB in", round(time.time() - t0), "s")
