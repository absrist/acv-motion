"""Bengaluru master terrain -> Unreal: Nanite mesh tiles (glTF binary) + per-tile colour and mask textures.

Heights are REAL (metres) around the plateau level: z = height - 800 m, so the relief can be exaggerated
in Unreal with the actor's Z scale (1.8x for wide Kaveri shots, 3x over the city) without re-exporting.

Inputs: data/blr_grid.npz (prep_blr_terrain.py), data/landcover/blr_wc2021_class.npy (ESA WorldCover 2021 10 m,
CC BY 4.0: credit in the YouTube description).
Outputs: ue_export/T_<ix>_<iy>.glb, ue_export/T_<ix>_<iy>_col.png (Monsoon Concrete drape), _mask.png
(R water, G built-up, B trees, A fields), ue_export/tiles.json (extents, origin, base level).

Axes in the .glb: x = east, y = up, z = south (glTF is right-handed, Y up), metres.
Run with the ComfyUI venv python:  python -I export_ue_tiles.py
"""
import json, math, os, struct, sys
import numpy as np
import cv2

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
OUT = os.path.join(HERE, "ue_export"); os.makedirs(OUT, exist_ok=True)
BASE = 800.0
STEP = 40.0              # mesh spacing (m)
TX, TY = 4, 5            # tiles east x north
TEX = 2048               # texture size per tile (~10 m a pixel, the land-cover resolution)

g = np.load(os.path.join(DATA, "blr_grid.npz"))
vec = json.load(open(os.path.join(DATA, "blr_vectors.json")))
G = vec["grid"]; W, H, S0 = G["w"], G["h"], G["step"]
height = g["height"]
lc = np.load(os.path.join(DATA, "landcover", "blr_wc2021_class.npy"))   # rows from lat 13.20 down, cols from lon 77.10, 1/12000 deg
LC_LAT0, LC_LON0, LC_RES = 13.20, 77.10, 1 / 12000

nx = int(W // STEP) + 1; ny = int(H // STEP) + 1
xs = -W / 2 + np.arange(nx) * STEP; ys = -H / 2 + np.arange(ny) * STEP
mx_, my_ = np.meshgrid((xs + W / 2) / S0, (ys + H / 2) / S0)
hz = cv2.remap(height, mx_.astype(np.float32), my_.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - BASE   # rows south -> north

hexc = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
# drape colours: real land cover in a muted Monsoon Concrete grade (teal stays for water)
LC_COL = {10: hexc("#1E2B24"), 20: hexc("#38422F"), 30: hexc("#47503B"), 40: hexc("#4F5440"),
          50: hexc("#7D8483"), 60: hexc("#7A7468"), 80: hexc("#245E5D"), 90: hexc("#2F5A52"), 0: hexc("#47503B")}
# v2 (2026-12-19): monsoon greens (wet season) and lighter concrete so the city reads; v1 was dry ochre


def lc_sample(x, y):
    lat = G["clat"] + y / G["my"]; lon = G["clon"] + x / G["mx"]
    r = (LC_LAT0 - lat) / LC_RES; c = (lon - LC_LON0) / LC_RES
    return cv2.remap(lc, c.astype(np.float32), r.astype(np.float32), cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)


def value_noise(shape, scale, seed):
    rng = np.random.default_rng(seed)
    small = rng.random((max(2, shape[0] // scale + 2), max(2, shape[1] // scale + 2))).astype(np.float32)
    return cv2.resize(small, (shape[1], shape[0]), interpolation=cv2.INTER_CUBIC)


def write_glb(path, pos, uv, nrm, idx):
    bufs = [pos.astype(np.float32).tobytes(), nrm.astype(np.float32).tobytes(), uv.astype(np.float32).tobytes(), idx.astype(np.uint32).tobytes()]
    offs = np.cumsum([0] + [len(b) for b in bufs[:-1]]).tolist()
    blob = b"".join(bufs)
    n = len(pos)
    gltf = {
        "asset": {"version": "2.0", "generator": "ACVIO export_ue_tiles.py"},
        "scene": 0, "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": os.path.basename(path)[:-4]}],
        "meshes": [{"name": os.path.basename(path)[:-4], "primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2}, "indices": 3, "material": 0}]}],
        "materials": [{"name": "M_" + os.path.basename(path)[:-4], "pbrMetallicRoughness": {"metallicFactor": 0.0, "roughnessFactor": 0.9}}],
        "buffers": [{"byteLength": len(blob)}],
        "bufferViews": [{"buffer": 0, "byteOffset": offs[i], "byteLength": len(bufs[i]), **({"target": 34962} if i < 3 else {"target": 34963})} for i in range(4)],
        "accessors": [
            {"bufferView": 0, "componentType": 5126, "count": n, "type": "VEC3", "min": pos.min(0).tolist(), "max": pos.max(0).tolist()},
            {"bufferView": 1, "componentType": 5126, "count": n, "type": "VEC3"},
            {"bufferView": 2, "componentType": 5126, "count": n, "type": "VEC2"},
            {"bufferView": 3, "componentType": 5125, "count": int(idx.size), "type": "SCALAR"},
        ],
    }
    js = json.dumps(gltf, separators=(",", ":")).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    blob += b"\0" * ((4 - len(blob) % 4) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob)))
        f.write(struct.pack("<II", len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack("<II", len(blob), 0x004E4942)); f.write(blob)


# normals from the real-height field (Unreal recomputes them under the Z scale only if asked; we keep these
# and let the material add detail; exaggeration via scale skews normals correctly on the GPU)
gy, gx = np.gradient(hz, STEP)
N = np.dstack([-gx, np.ones_like(gx), gy])            # glTF axes: x east, y up, z south (d/dnorth = -d/dz)
N /= np.linalg.norm(N, axis=2, keepdims=True)

cx = np.linspace(0, nx - 1, TX + 1).round().astype(int)
cy = np.linspace(0, ny - 1, TY + 1).round().astype(int)
meta = {"base_m": BASE, "step_m": STEP, "tiles": [], "origin": {"lat": G["clat"], "lon": G["clon"]},
        "axes": "glb x=east y=up z=south, metres", "mx": G["mx"], "my": G["my"], "w": W, "h": H}
for iy in range(TY):
    for ix in range(TX):
        j0, j1 = cx[ix], cx[ix + 1]; i0, i1 = cy[iy], cy[iy + 1]
        sub = hz[i0:i1 + 1, j0:j1 + 1]; h_, w_ = sub.shape
        X, Y = np.meshgrid(xs[j0:j1 + 1], ys[i0:i1 + 1])
        pos = np.stack([X.ravel(), sub.ravel(), -Y.ravel()], 1)
        u = (X - xs[j0]) / (xs[j1] - xs[j0]); v = 1 - (Y - ys[i0]) / (ys[i1] - ys[i0])     # v = 0 at the north edge
        uv = np.stack([u.ravel(), v.ravel()], 1)
        nrm = N[i0:i1 + 1, j0:j1 + 1].reshape(-1, 3)
        a = (np.arange(h_ - 1)[:, None] * w_ + np.arange(w_ - 1)[None, :]).ravel()
        # winding: counter-clockwise seen from +y (up)
        idx = np.stack([a, a + 1, a + w_, a + 1, a + w_ + 1, a + w_], 1).ravel()
        name = f"T_{ix}_{iy}"
        if "--tex-only" not in sys.argv:
            write_glb(os.path.join(OUT, name + ".glb"), pos, uv, nrm, idx)
        # textures: north at the top row
        tx_ = np.linspace(xs[j0], xs[j1], TEX); ty_ = np.linspace(ys[i1], ys[i0], TEX)
        TXm, TYm = np.meshgrid(tx_, ty_)
        cls = lc_sample(TXm, TYm)
        col = np.zeros((TEX, TEX, 3), np.float32)
        for k, c in LC_COL.items():
            col[cls == k] = c
        # variety: field patchwork, tree clumps, concrete blocks (seeded by tile so edges stay consistent enough)
        n1 = value_noise((TEX, TEX), 6, 100 + iy * TX + ix); n2 = value_noise((TEX, TEX), 40, 200 + iy * TX + ix)
        var = 0.86 + 0.22 * n1[..., None] + 0.10 * (n2[..., None] - 0.5)
        field = cls == 40
        col[field] = col[field] * np.array([1.0, 0.97, 0.9]) * (0.85 + 0.35 * n1[field][..., None])
        col = col * np.where(cls[..., None] == 80, 1.0, var)
        col = np.clip(col, 0, 1)
        mask = np.dstack([(cls == 80) | (cls == 90), cls == 50, cls == 10, field]).astype(np.uint8) * 255
        mask[..., 0] = np.maximum(mask[..., 0], 0)
        # Unreal wants sRGB colour and linear masks; PNG BGR(A) order for OpenCV
        cv2.imwrite(os.path.join(OUT, name + "_col.png"), (col[..., ::-1] * 255).astype(np.uint8))
        cv2.imwrite(os.path.join(OUT, name + "_mask.png"), mask[..., [2, 1, 0, 3]])
        meta["tiles"].append({"name": name, "ix": ix, "iy": iy, "x0": float(xs[j0]), "x1": float(xs[j1]),
                              "y0": float(ys[i0]), "y1": float(ys[i1]), "verts": int(h_ * w_), "tris": int(len(idx) // 3)})
        print(name, h_, w_, len(idx) // 3, "tris", round(float(sub.min()), 1), round(float(sub.max()), 1))
json.dump(meta, open(os.path.join(OUT, "tiles.json"), "w"), indent=1)
print("total tris", sum(t["tris"] for t in meta["tiles"]))
