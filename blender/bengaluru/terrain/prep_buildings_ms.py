"""Microsoft Global ML Building Footprints (ODbL) -> data/blr_buildings.npz for the Bengaluru master terrain.
Keeps buildings inside the terrain grid, in metres east/north of the grid centre.
Out: ring_xy (float32, all ring points, closing point dropped), ring_start (int64 offsets, n+1), height (MS estimate
or -1), area (m2), cx, cy (centroids).  Credit "Microsoft Building Footprints (ODbL)" in the YouTube description.
Usage: python -I prep_buildings_ms.py
"""
import glob, gzip, json, os, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(HERE, "data", "blr_vectors.json")))["grid"]
t0 = time.time()
xs, starts, hts, areas, cxs, cys = [], [0], [], [], [], []
n_all = 0
for fn in sorted(glob.glob(os.path.join(HERE, "data", "buildings_ms", "*.csv.gz"))):
    with gzip.open(fn, "rt", encoding="utf-8") as f:
        for line in f:
            n_all += 1
            i = line.find('"coordinates"')
            # quick bbox test on the first point before full JSON parse
            j = line.find("[[[", i)
            k = line.find("]", j)
            lon, lat = map(float, line[j + 3:k].split(","))
            if not (G["lat0"] < lat < G["lat1"] and G["lon0"] < lon < G["lon1"]):
                continue
            d = json.loads(line)
            ring = np.array(d["geometry"]["coordinates"][0], np.float64)[:-1]
            if len(ring) < 3:
                continue
            x = (ring[:, 0] - G["clon"]) * G["mx"]; y = (ring[:, 1] - G["clat"]) * G["my"]
            a = 0.5 * (np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))
            if a < 0:                      # make every ring counter-clockwise (seen from above)
                x, y, a = x[::-1], y[::-1], -a
            if a < 12.0:
                continue
            xs.append(np.stack([x, y], 1).astype(np.float32))
            starts.append(starts[-1] + len(x))
            hts.append(float(d["properties"].get("height", -1)))
            areas.append(a); cxs.append(float(x.mean())); cys.append(float(y.mean()))
    print(os.path.basename(fn), len(hts), f"{time.time() - t0:.0f} s", flush=True)
np.savez_compressed(os.path.join(HERE, "data", "blr_buildings.npz"), ring_xy=np.concatenate(xs),
                    ring_start=np.array(starts, np.int64), height=np.array(hts, np.float32),
                    area=np.array(areas, np.float32), cx=np.array(cxs, np.float32), cy=np.array(cys, np.float32))
h = np.array(hts)
print("read", n_all, "kept", len(hts), "with height", int((h > 0).sum()), "median h", float(np.median(h[h > 0])) if (h > 0).any() else None,
      "pts", starts[-1], f"{time.time() - t0:.0f} s")
