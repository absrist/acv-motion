"""Cut ChatGPT's vehicle sprite sheet (top + left-side views, transparent PNG) into per-vehicle parts for the
Living Terrain 3D traffic (2026-12-19). Writes, next to this script in vehicles/:
  vehicle_atlas.png  the sheet with the soft halo removed (hard alpha), used as one texture by all vehicles
  vehicles.json      per vehicle: real size (m), the side silhouette polygon (metres, x from the front, z up),
                     and the pixel boxes of its top and side views in the atlas
  check_cut.jpg      every cut piece on grey, for a look
Usage: python -I cut_vehicle_sheet.py <sheet.png>
"""
import sys, os, json
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "vehicles")
# order on the sheet: rows top to bottom, each row = (top view, side view) x 2
NAMES = [["scooter", "motorbike"], ["auto", "hatchback"], ["sedan", "suv"], ["bus", "truck"]]
REAL = {"scooter": (1.85, 0.70), "motorbike": (2.05, 0.78), "auto": (2.65, 1.30), "hatchback": (3.80, 1.70),
        "sedan": (4.40, 1.74), "suv": (4.40, 1.82), "bus": (12.0, 2.60), "truck": (5.40, 2.00)}      # length, body width (m)

im = cv2.imread(sys.argv[1], cv2.IMREAD_UNCHANGED); H_, W_ = im.shape[:2]
a = im[:, :, 3]
solid = (a > 170).astype(np.uint8)
solid = cv2.morphologyEx(solid, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
n, lab, st, cen = cv2.connectedComponentsWithStats(solid, 8)
comps = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 1500]
comps.sort(key=lambda i: -st[i, cv2.CC_STAT_AREA]); comps = comps[:16]
# rows by centre y, then columns by centre x
comps.sort(key=lambda i: cen[i][1]); rows = [sorted(comps[r * 4:(r + 1) * 4], key=lambda i: cen[i][0]) for r in range(4)]
atlas = im.copy(); keep = np.zeros_like(solid)
for r in rows:
    for i in r: keep |= (lab == i).astype(np.uint8)
# hard alpha with a 1 px soft edge, colour pulled from inside so the white halo never shows at the edge
k = cv2.erode(keep, np.ones((3, 3), np.uint8))
alpha = cv2.GaussianBlur(k.astype(np.float32), (3, 3), 0.6)
rgb = atlas[:, :, :3].astype(np.float32)
inner = cv2.dilate(rgb * k[..., None], np.ones((5, 5), np.uint8)) / np.maximum(cv2.dilate(k.astype(np.float32), np.ones((5, 5), np.uint8))[..., None], 1e-3)
rgb = np.where(k[..., None] > 0, rgb, inner)
atlas = np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), (alpha * 255).astype(np.uint8)])

meta = {"atlas": "vehicle_atlas.png", "size": [W_, H_], "vehicles": {}}
for r, row in enumerate(rows):
    for c in range(2):
        name = NAMES[r][c]; it, isd = row[2 * c], row[2 * c + 1]
        tb = [int(st[it, 0]), int(st[it, 1]), int(st[it, 2]), int(st[it, 3])]
        sb = [int(st[isd, 0]), int(st[isd, 1]), int(st[isd, 2]), int(st[isd, 3])]
        L, Wr = REAL[name]
        # the side silhouette: outer contour, simplified, in metres (x = 0 at the front, growing to the back; z up)
        m = (lab[sb[1]:sb[1] + sb[3], sb[0]:sb[0] + sb[2]] == isd).astype(np.uint8)
        cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cnt = max(cs, key=cv2.contourArea)
        cnt = cv2.approxPolyDP(cnt, max(1.0, sb[2] / 140.0), True)[:, 0, :].astype(float)
        sc = L / sb[2]; Hm = sb[3] * sc
        poly = [[round(float(px * sc), 4), round(float((sb[3] - py) * sc), 4)] for px, py in cnt]
        # top view: its width on the sheet includes mirrors; keep its drawn ratio but never wider than body + 0.3 m
        Wt = Wr                                            # body width; the drawn top (mirrors included) is fitted onto it
        trunc = tb[3] / tb[2] < 0.5 * (L / Wr)           # the sheet cut it off (the bus): a full-length roof is made below
        if trunc:
            # front of the drawn roof, its middle repeated, its last rows as the rear; pasted into an empty part of the sheet
            crop = atlas[tb[1]:tb[1] + tb[3], tb[0]:tb[0] + tb[2]].copy()
            need = int(round(tb[2] * L / Wr)); f0, m0, m1 = int(tb[3] * 0.35), int(tb[3] * 0.35), int(tb[3] * 0.75)
            mid = crop[m0:m1]; rear = crop[m1:]
            body = [crop[:f0]]; left = need - f0 - len(rear)
            while left > 0: body.append(mid[:left]); left -= len(mid)
            body.append(rear); full = np.concatenate(body)[:need]
            ox, oy = 690, 12
            atlas[oy:oy + need, ox:ox + tb[2]] = full; tb = [ox, oy, tb[2], need]
        meta["vehicles"][name] = {"length": L, "width": round(Wt, 3), "height": round(Hm, 3), "top_px": tb, "side_px": sb,
                                  "top_truncated": bool(trunc), "side_poly": poly}
        print(name, "L %.2f W %.2f H %.2f" % (L, Wt, Hm), "poly", len(poly), "top", tb, "side", sb, "TRUNCATED" if trunc else "")
os.makedirs(OUT, exist_ok=True)
cv2.imwrite(os.path.join(OUT, "vehicle_atlas.png"), atlas)
json.dump(meta, open(os.path.join(OUT, "vehicles.json"), "w"), indent=1)
# check: every piece on grey, with its silhouette outline
chk = np.full((H_, W_, 3), 128, np.uint8); af = atlas[:, :, 3:4] / 255.0
chk = (atlas[:, :, :3] * af + chk * (1 - af)).astype(np.uint8)
for name, v in meta["vehicles"].items():
    sb = v["side_px"]; sc = sb[2] / v["length"]
    pts = np.array([[sb[0] + x * sc, sb[1] + sb[3] - z * sc] for x, z in v["side_poly"]], np.int32)
    cv2.polylines(chk, [pts], True, (40, 40, 230), 1)
cv2.imwrite(os.path.join(OUT, "check_cut.jpg"), chk, [cv2.IMWRITE_JPEG_QUALITY, 90])
