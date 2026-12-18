"""Minimal glTF-binary (.glb) writer for big meshes: positions, normals, optional UVs and vertex colours, uint32 indices.
Axes as in the terrain tiles: x = east, y = up, z = south, metres (Unreal imports it as X east, Y -north, cm)."""
import json, os, struct
import numpy as np


def write_glb(path, pos, idx, nrm=None, uv=None, col=None, material="M"):
    attrs, bufs = {}, []
    acc = []

    def add(arr, comp, typ, target, minmax=False, normalized=False):
        b = arr.tobytes()
        a = {"bufferView": len(bufs), "componentType": comp, "count": int(arr.shape[0]), "type": typ}
        if minmax:
            a["min"] = arr.min(0).tolist(); a["max"] = arr.max(0).tolist()
        if normalized:
            a["normalized"] = True
        bufs.append((b, target)); acc.append(a)
        return len(acc) - 1

    attrs["POSITION"] = add(pos.astype(np.float32), 5126, "VEC3", 34962, True)
    if nrm is not None:
        attrs["NORMAL"] = add(nrm.astype(np.float32), 5126, "VEC3", 34962)
    if uv is not None:
        attrs["TEXCOORD_0"] = add(uv.astype(np.float32), 5126, "VEC2", 34962)
    if col is not None:   # RGBA uint8, linear in glTF; we store the values we want the material to read
        attrs["COLOR_0"] = add(col.astype(np.uint8), 5121, "VEC4", 34962, normalized=True)
    ind = add(idx.astype(np.uint32).ravel(), 5125, "SCALAR", 34963)
    views, off, blob = [], 0, b""
    parts = []
    for b, target in bufs:
        pad = (4 - len(b) % 4) % 4
        views.append({"buffer": 0, "byteOffset": off, "byteLength": len(b), "target": target})
        parts.append(b + b"\0" * pad); off += len(b) + pad
    blob = b"".join(parts)
    name = os.path.basename(path)[:-4]
    gltf = {"asset": {"version": "2.0", "generator": "ACVIO glb_writer.py"}, "scene": 0, "scenes": [{"nodes": [0]}],
            "nodes": [{"mesh": 0, "name": name}],
            "meshes": [{"name": name, "primitives": [{"attributes": attrs, "indices": ind, "material": 0}]}],
            "materials": [{"name": material, "pbrMetallicRoughness": {"metallicFactor": 0.0, "roughnessFactor": 0.9}}],
            "buffers": [{"byteLength": len(blob)}], "bufferViews": views, "accessors": acc}
    js = json.dumps(gltf, separators=(",", ":")).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob)))
        f.write(struct.pack("<II", len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack("<II", len(blob), 0x004E4942)); f.write(blob)
