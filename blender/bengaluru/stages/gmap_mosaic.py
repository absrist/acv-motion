"""Bengaluru Blender stages: stitch Google satellite captures into one texture on the stage's own grid.

  python -I gmap_mosaic.py <stage> <capture name prefix> [metres per pixel]

The captures come from scripts/gmap_capture.mjs (sat layer, labels off), each with its .json (centre, zoom, dsf). Web
Mercator puts every capture pixel at an exact lat / lon (checked 2026-12-19: the OSM rivers and pipeline land on the
satellite valleys), so each output pixel (stage grid: lon linear in x, lat linear in y, row 0 = north, like
land_col.jpg) is sampled from every capture that covers it, feathered at the edges. Writes inputs/land_sat.jpg.
Google's imagery: credit Google (Maps / its data providers) in the YouTube description.
"""
import glob, json, math, os, sys
import numpy as np
os.environ["OPENCV_IO_MAX_IMAGE_PIXELS"] = str(2 ** 31)
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
STAGE = sys.argv[1]; PREFIX = sys.argv[2]; MPP = float(sys.argv[3]) if len(sys.argv) > 3 else 15.0
GM = os.path.join(HERE, "..", "..", "..", "acv-remotion", "public", "gmap")
IN = os.path.join(HERE, STAGE, "inputs")
g = json.loads(str(np.load(os.path.join(IN, "height.npz"))["grid"]))
tw, th = int(round(g["w"] / MPP)), int(round(g["h"] / MPP))
lon = np.linspace(g["lon0"], g["lon1"], tw, dtype=np.float64)
lat = np.linspace(g["lat1"], g["lat0"], th, dtype=np.float64)          # row 0 = north
mxv = (lon + 180) / 360
myv = (1 - np.log(np.tan(np.radians(lat)) + 1 / np.cos(np.radians(lat))) / math.pi) / 2
acc = np.zeros((th, tw, 3), np.float32); wsum = np.zeros((th, tw), np.float32)
for js in sorted(j for pre in PREFIX.split(",") for j in glob.glob(os.path.join(GM, pre + "*.json"))):
    m = json.load(open(js)); im = cv2.imread(js[:-5] + ".png").astype(np.float32)
    H, W = im.shape[:2]; s = 256 * 2 ** m["zoom"] * m["dsf"]
    cx = (m["lon"] + 180) / 360
    cy = (1 - math.log(math.tan(math.radians(m["lat"])) + 1 / math.cos(math.radians(m["lat"]))) / math.pi) / 2
    px = (W / 2 + (mxv - cx) * s).astype(np.float32); py = (H / 2 + (myv - cy) * s).astype(np.float32)
    PX, PY = np.meshgrid(px, py)
    smp = cv2.remap(im, PX, PY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    # feather: weight grows from 0 at the capture's edge to 1 over 300 px
    w = np.clip(np.minimum.reduce([PX, W - 1 - PX, PY, H - 1 - PY]) / 300.0, 0, 1)
    w = w * 16.0 ** (m["zoom"] - 10)          # sharper (higher zoom) captures win where they overlap
    acc += smp * w[..., None]; wsum += w
    print("capture", os.path.basename(js), "covers", round(float((w > 0).mean()) * 100), "%")
out = acc / np.maximum(wsum, 1e-6)[..., None]
print("uncovered", round(float((wsum <= 0).mean()) * 100, 2), "%")
cv2.imwrite(os.path.join(IN, "land_sat.jpg"), np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
print("land_sat.jpg", tw, "x", th)
