"""Veerappan CH10 S14, new camera (K08b, 2026-12-24, Mac): the villages the open map data does not have.

OSM has no village node for Muzhiyanur, Boothapadi or Singampettai, so the stage left them as bare fields. Their lanes are
read off Google Maps' satellite view (24 Dec 2026, 1.98 m a pixel), houses go along the lanes: fewer than today, as in 2000.
Villages, never one house: nothing here marks a building.  Run with any Python that has numpy:
    python prep_k08b_villages.py      -> data_east/k08b_villages.npz + k08b_lines.json (build_plate_v2.py reads them for K08b)
"""
import json, math, os, sys
import numpy as np
os.environ["VEER_STAGE"] = "east"
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import plates as PL
rng = np.random.default_rng(1114)
MPP = 1795 / 908.0                                  # metres a pixel in the 1795 m satellite views (1211 x 908)
to_m = lambda la, lo: tuple(v / PL.S for v in PL.model_xy(la, lo))


def view(lat, lon, lines):
    cx, cy = to_m(lat, lon)
    return [np.array([(cx + (px - 605.5) * MPP, cy - (py - 454) * MPP) for px, py in ln]) for ln in lines]


# (lanes with houses, lanes without, [(centre px, radius m, houses)]) per satellite view
V = {
    "Muzhiyanur": (11.6143, 77.6920, [
        [(583, 237), (537, 310), (545, 370), (553, 458), (540, 520), (522, 568)],
        [(430, 408), (470, 428), (520, 443), (606, 440), (628, 440), (747, 447)],
        [(415, 400), (440, 382), (540, 392)], [(548, 410), (590, 411)], [(606, 405), (628, 415), (626, 450)]],
        [[(86, 248), (188, 252), (300, 273), (390, 271), (490, 298), (537, 305)], [(583, 237), (640, 295), (720, 318), (800, 350), (880, 352)],
         [(747, 447), (795, 348)], [(303, 275), (280, 405)]],
        [((525, 418), 175, 118)]),
    "Boothapadi": (11.6102, 77.7080, [
        [(347, 400), (345, 525)], [(372, 395), (372, 522)], [(395, 420), (392, 520)], [(325, 425), (440, 420)], [(345, 480), (400, 478)],
        [(1095, 300), (1070, 360), (1060, 480), (1045, 560), (1030, 690)], [(1060, 375), (1110, 385)], [(1055, 412), (1115, 415)],
        [(1060, 450), (1110, 450)], [(1110, 385), (1108, 455)], [(205, 565), (235, 630), (190, 680), (150, 760)],
        [(86, 835), (290, 840)], [(170, 800), (170, 880)], [(230, 810), (230, 870)]],
        [[(490, 240), (440, 275), (410, 355), (335, 360), (345, 395)], [(235, 630), (305, 665), (380, 668), (480, 698), (570, 672), (730, 660)],
         [(650, 495), (555, 335), (465, 265)]],
        [((372, 465), 150, 75), ((1080, 430), 190, 95), ((205, 625), 120, 32), ((190, 838), 130, 48)]),
    "Singampettai": (11.5922, 77.7286, [
        [(510, 395), (605, 405), (605, 447)], [(400, 447), (505, 445), (605, 450)], [(530, 480), (590, 497)], [(700, 330), (735, 355), (735, 335)],
        [(690, 310), (780, 325), (945, 330)], [(885, 270), (885, 335)], [(905, 285), (940, 285)], [(905, 310), (945, 310)], [(925, 270), (935, 332)],
        [(735, 145), (775, 165)], [(670, 75), (780, 110)], [(520, 15), (690, 20), (755, 12), (800, 40)], [(290, 470), (370, 478), (400, 447)]],
        [[(86, 463), (290, 470)], [(605, 405), (510, 390), (515, 270), (400, 188), (275, 175)], [(945, 330), (980, 420), (1060, 640)]],
        [((585, 445), 170, 62), ((915, 302), 90, 46), ((745, 70), 170, 48), ((325, 480), 90, 20)]),
}
# places Google names on the wide view, not in the open data: a small cross of lanes and a cluster of houses each
SMALL = [("Umareddiyur", 11.6330, 77.7345, 70), ("Kannapalli", 11.6342, 77.6983, 55), ("Padavalkalvai", 11.6068, 77.7328, 34),
         ("Kurichi", 11.5809, 77.7261, 60), ("Attavanaipudur", 11.6072, 77.6790, 40), ("Poonachi", 11.5915, 77.6790, 70),
         ("Podittpatti", 11.6100, 77.7205, 26), ("Koochi Kallur", 11.5880, 77.6925, 34)]
def view36(lat, lon, ln):                            # the 3590 m satellite views
    cx, cy = to_m(lat, lon); k = 3590 / 908.0
    return [(cx + (px - 605.5) * k, cy - (py - 454) * k) for px, py in ln]


def smooth(p, n=3):                                  # Chaikin: round bends, ends kept
    p = np.array(p, float)
    for _ in range(n):
        q = np.empty((2 * len(p), 2)); q[0] = p[0]; q[-1] = p[-1]
        q[1:-1:2] = p[:-1] * .75 + p[1:] * .25; q[2::2] = p[:-1] * .25 + p[1:] * .75; p = q
    return p


CANAL = [smooth(view36(11.622, 77.716, [(1040, -60), (1010, 60), (960, 165), (870, 270), (790, 375), (700, 440), (640, 500), (610, 540), (570, 600), (545, 640), (510, 705), (455, 738), (437, 800)]) +
                view36(11.596, 77.708, [(672, 185), (620, 245), (585, 300), (560, 360), (560, 420), (590, 465), (680, 472), (760, 462), (830, 450), (880, 475), (902, 510),
                                        (890, 560), (860, 605), (800, 650), (750, 690), (740, 740), (700, 800), (640, 840), (560, 850), (500, 880), (460, 915), (400, 980)]))]
_rj = json.load(open(os.path.join(HERE, "data_east", "routes_osrm.json")))["muzh_school_v2"]["ll"]
YARD = [*to_m(11.5929, 77.7263), 68.0, 50.0]         # the open ground beside the school (Google Maps), about 135 x 100 m
ROOFS = [0.34, 0.22, 0.20, 0.12, 0.08, 0.04]        # as prep_land_v2: villages in 2000, more tiled roofs
houses, lanes, vroads, cores = [], [], [], []


def along(lns, cx, cy, R, want):
    """houses on both sides of the lanes, thinning out from the middle; no two on top of each other."""
    P, D = [], []
    for ln in lns:
        seg = np.diff(ln, axis=0); L = np.hypot(seg[:, 0], seg[:, 1]); cum = np.concatenate([[0], np.cumsum(L)])
        s = np.arange(rng.uniform(0, 5), cum[-1], 5.0); i = np.clip(np.searchsorted(cum, s, side="right") - 1, 0, len(L) - 1)
        P.append(ln[i] + seg[i] * ((s - cum[i]) / np.maximum(L[i], 1e-6))[:, None]); D.append(seg[i] / np.maximum(L[i], 1e-6)[:, None])
    P = np.concatenate(P); D = np.concatenate(D); rr = np.hypot(P[:, 0] - cx, P[:, 1] - cy) / R
    out = []
    for _ in range(want * 60):
        if len(out) >= want: break
        j = rng.integers(len(P))
        if rng.random() > np.clip(1.15 - rr[j], 0.0, 1) ** 0.8: continue
        n = np.array([-D[j][1], D[j][0]]) * rng.choice([-1, 1]); w, dp = rng.uniform(6.5, 10), rng.uniform(6, 10)
        q = P[j] + n * (3.2 + dp / 2 + rng.choice([0.6, 12.5], p=[0.68, 0.32]) + rng.uniform(0, 1.5))
        if out and np.min(np.hypot(np.array(out)[:, 0] - q[0], np.array(out)[:, 1] - q[1])) < 10.5: continue
        out.append((q[0], q[1], math.atan2(D[j][1], D[j][0]) + rng.normal(0, .04), w, dp, rng.uniform(3, 4.3), rng.choice(6, p=ROOFS), 2, min(rr[j], 1.0)))
    return out


for nm, (la, lo, hl, pl_, cl) in V.items():
    L = view(la, lo, hl); lanes += L; vroads += view(la, lo, pl_); cx0, cy0 = to_m(la, lo)
    for (px, py), R, n in cl:
        cx, cy = cx0 + (px - 605.5) * MPP, cy0 - (py - 454) * MPP
        near = [l for l in L if np.hypot(l[:, 0] - cx, l[:, 1] - cy).min() < R * 1.2]
        h = along(near, cx, cy, R, n); houses += h; cores.append((nm, cx, cy, R)); print(nm, "houses", len(h), "of", n)
for nm, la, lo, n in SMALL:
    cx, cy = to_m(la, lo); a = rng.uniform(0, math.pi); u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]]); c = np.array([cx, cy]); R = 40 + 13 * math.sqrt(n)
    L = [np.array([c - u * R * 1.1, c + v * 6, c + u * R * 1.1]), np.array([c - v * R * .9 + u * 14, c + u * 4, c + v * R * .9 - u * 10]), np.array([c + v * R * .45 - u * R * .7, c + v * R * .5 + u * R * .6])]
    lanes += L; h = along(L, cx, cy, R, n); houses += h; cores.append((nm, cx, cy, R)); print(nm, "houses", len(h))
vroads.append(np.array(view36(11.596, 77.708, [(914, 566), (890, 565), (800, 590), (665, 610)])))   # Singampettai's west lane, on to the canal's far side
vroads.append(np.array([to_m(a, b) for a, b in _rj[:40]]))      # the village road down to the Anthiyur - Ammapettai road
np.savez_compressed(os.path.join(HERE, "data_east", "k08b_villages.npz"), houses=np.array(houses, np.float32))
json.dump({"lanes": [l.round(1).tolist() for l in lanes], "village_roads": [l.round(1).tolist() for l in vroads], "canal": [l.round(1).tolist() for l in CANAL],
           "yard": [round(float(v), 1) for v in YARD], "cores": [[a, round(b, 1), round(c, 1), round(d, 1)] for a, b, c, d in cores]}, open(os.path.join(HERE, "data_east", "k08b_lines.json"), "w"))
print("houses", len(houses), "lanes", len(lanes))
