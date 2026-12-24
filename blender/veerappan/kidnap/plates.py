"""Veerappan CH10 (kidnap route): the camera plates on the regional clay stage, in one place.

Used by build_plate.py (Blender: builds one .blend per plate), render_plate.py (render lanes and tracks) and
plain Python (checks). No bpy here: numpy and the stage's grid only.

A plate = a camera move (keys of look point, distance, view direction, tilt, lens), a light and a length.
Angles: az = the direction the camera looks, degrees from north, clockwise; tilt = degrees below the horizon.
Distances are model units: 1 unit = 5 km (scale 1:5000, as CH01). The home view is S10's (look north-east, 55 deg).

  python -I plates.py            prints each plate's frame edges (must stay on the model) and draws plates_check.jpg
"""
import json, math, os, re, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
S = 1 / 5000.0
ZE = 1.6
# 2026-12-19: a second stage, EAST (lon 77.00-77.86, lat 11.28-11.82: the zone's south edge to Erode, Anthiyur and the
# Kaveri up to Mettur) for S11, S13, S14; data in data_east/ (prep_east_data.py). Its plates are K06-K09. Any script that
# names one of them (plate name, .blend path) or sets VEER_STAGE=east, or `python plates.py east`, loads that stage.
EAST_PLATE = re.compile(r"K0[6-9]b?_")
STAGE = os.environ.get("VEER_STAGE") or ("east" if (EAST_PLATE.search(" ".join(sys.argv)) or "east" in sys.argv[1:]) else "west")
DATA_DIR = os.path.join(HERE, "data_east" if STAGE == "east" else "data")
_vec = json.load(open(os.path.join(DATA_DIR, "region_vectors.json")))
G = _vec["grid"]
HALF_W, HALF_H = G["w"] / 2 * S, G["h"] / 2 * S          # the model runs from -HALF to +HALF in x and y


def model_xy(lat, lon):
    return (lon - G["clon"]) * G["mx"] * S, (lat - G["clat"]) * G["my"] * S


def ll_of(x, y):
    return G["clat"] + y / S / G["my"], G["clon"] + x / S / G["mx"]


# ---------------- places and lines the overlays use (screen positions are exported per frame) ----------------
PINS = {
    "farm": (11.7650, 76.9984), "Gajanur": (11.7650, 76.9984), "Talavadi": (11.7771, 77.0053),
    "Bannari": (11.5528, 77.1389), "Hasanur": (11.6469, 77.1271), "Dimbam": (11.6233, 77.1290),
    "Thalamalai": (11.668, 77.037), "zone_label": (11.640, 77.020), "Sathyamangalam_dir": (11.505, 77.225),
    "Chamarajanagar": (11.926, 76.940), "KARNATAKA": (11.900, 77.030), "TAMIL NADU": (11.560, 77.290),
    "walk_end": (11.680, 77.010), "erode_dir": (11.520, 77.330),
    # east stage (S11, S13, S14). Checked: Boothapadi, Singampettai (Google, 18 Dec); the rest OSM town nodes.
    # Sathyamangalam: OSM's town node; the research table's 11.5524, 77.2654 is ~6 km off the town.
    "Sathyamangalam": (11.5011, 77.2451), "Gobichettipalayam": (11.4552, 77.4351), "Anthiyur": (11.5753, 77.5886),
    "Erode": (11.3306, 77.7277), "Bhavani": (11.4406, 77.6824), "Boothapadi": (11.6102, 77.7080),
    "Singampettai": (11.5922, 77.7286), "Ammapettai": (11.6198, 77.7426), "Nerunjipettai": (11.6543, 77.7585),
    "Mettur": (11.7902, 77.7981), "Muzhiyanur_zone": (11.6745, 77.7650),   # wrong place (about 10 km off), kept for the old K07/K08 tracks
    # Google Maps, 24 Dec 2026: "Mulianur / Muliyanur", 1.9 km west of Boothapadi; the school is the helicopter's ground (Frontline)
    "Muzhiyanur": (11.6147, 77.6915), "Singampettai_school": (11.5927, 77.7274), "Coimbatore_dir": (11.185, 77.345),
    "Bhavanisagar": (11.470, 77.110),
}
START = (11.655, 77.060)   # S10: the camp is not known, so both lines fade in from inside the forests
ROUTES = {
    # S10, Nagappa (28 Sep): A = his account, B = as the DGP reported it
    "A": [START, (11.690, 77.046), (11.728, 77.026), (11.7771, 77.0053), (11.7650, 76.9984)],
    "B": [START, (11.625, 77.090), (11.590, 77.118), (11.5528, 77.1389)],
    # S03, the first night (30 Jul): south from the farm, about 10 km, direction only; it fades into the forest
    "walk": [(11.7650, 76.9984), (11.748, 76.999), (11.725, 77.004), (11.702, 77.006), (11.680, 77.010)],
    # S07, mission 1 (2 Aug): Gopal walks in from Talavadi; it fades into the forests (the camp was never shown)
    "gopal": [(11.7771, 77.0053), (11.757, 77.018), (11.733, 77.031), (11.706, 77.043), (11.684, 77.052)],
}


# ---- EAST stage routes (2026-12-19 overnight): real roads from fetch_east_routes.py (OSRM / OpenStreetMap), towns and
# roads checked on Google Maps' default, traffic and terrain views and its directions. Only the east stage loads them.
# Where a start or end is not on record the overlay fades it (troute fade / fade_end), never a solid claim.
_RJ = os.path.join(HERE, "data_east", "routes_osrm.json")
EAST_FADE = {}            # route: share of its length that fades in at the start (the direction is unknown there)
if STAGE == "east" and os.path.exists(_RJ):
    _r = json.load(open(_RJ)); _ll = lambda k: [tuple(q) for q in _r[k]["ll"]]
    _gh = _ll("ghat"); _rh, _bi = _r["_roadhead_i"], _r["_bannari_i"]
    ROUTES = {
        # S11, 16 Oct: Govindaraj out of the forest's southern edge at 5 pm (where exactly is not known: it fades in),
        # onto NH 948, through Sathyamangalam and Gobichettipalayam (SH 15) to Erode by 7.30 pm
        "gov": [(11.600, 77.168), (11.582, 77.172), (11.563, 77.178)] + _ll("gov_road"),
        # S13, version A: out to Anthiyur by 9 pm (from where in the hills is not known: it fades in from the north-west)
        "relA": [(11.660, 77.530), (11.640, 77.545), (11.620, 77.560), (11.598, 77.575), (11.5753, 77.5886)],
        # S13, version B: about 5 km on foot to a road-head on the Dhimbam ghat (7.5 km of road above Bannari), then by
        # vehicle down the ghat, past Bannari by midnight; after that the line fades (where they went next: S14)
        "relB": [(11.628, 77.155), (11.616, 77.146), (11.605, 77.136)] + [tuple(q) for q in _gh[_rh:_bi + 60]],
        # S13, version C (grey: no eyewitness report backs it): the Dimbam guesthouse, Erode, a Coimbatore hospital
        "relC": _ll("c_erode") + [q for q in _ll("c_coimbatore") if q[0] > 11.17],
        # S14: the Erode-Mettur road (NH 544H) along the Kaveri, drawn as a quiet road highlight, not a journey
        "kaveri": _ll("kaveri_road"),
        # S14, 16 Nov: from the Muzhiyanur zone (by Nerunjipettai) down the road to the Singampettai school ground
        "muzh": _ll("muzh_singam"),
    }
    if "muzh_school_v2" in _r:   # S14 v2 (2026-12-24): 16 Nov, Muzhiyanur, Boothapadi, Ammapettai, then south to Singampettai:
        ROUTES["muzh_v2"] = _ll("muzh_school_v2")[:121] + [(11.59308, 77.72862), (11.59322, 77.72724)]   # ends at the school ground; 10.9 km (Google: 11.0 to 11.2 km, "best route")
    EAST_FADE = {"gov": 0.09, "relA": 1.0, "relB": 0.0}
    # the Muzhiyanur zone (our reading: a hamlet on no map, on the Erode-Mettur road about 10 km of road north of
    # Singampettai) as a closed ring, for the overlays' dashed outline only (no plate draws ROUTES): an ellipse
    # 4.4 x 2.4 km along the road, which runs 18.6 degrees east of north there (OSRM road, 2026-12-19)
    _zc = PINS["Muzhiyanur_zone"]; _bb = math.radians(18.6)
    _ring = []
    for _i in range(49):
        _t = 2 * math.pi * _i / 48; _al, _ac = 2.2 * math.cos(_t), 1.2 * math.sin(_t)
        _de = _al * math.sin(_bb) + _ac * math.cos(_bb); _dn = _al * math.cos(_bb) - _ac * math.sin(_bb)
        _ring.append((_zc[0] + _dn / 110.6, _zc[1] + _de / (111.32 * math.cos(math.radians(_zc[0])))))
    ROUTES["muzh_zone"] = _ring


# ---------------- plates ----------------
# keys: (frame, (lat, lon) looked at, distance, az, tilt, lens). Each step between two keys is eased in and out,
# so the camera starts and stops softly; a key repeated with the same values makes a hold.
PLATES = {
    # S01 (20 s): 30 Jul 2000, night. From the home view (the whole forest) down to the Talavadi plateau, where it happens.
    "K01_descent_night": dict(light="night", frames=480, fstop=0.5, keys=[
        (1, (11.6656, 77.0727), 7.5, 35.0, 55.0, 32),
        (480, (11.752, 77.006), 3.3, 30.0, 52.0, 35)]),
    # S03 (20 s) + S04 (15 s): the walk south from the farm into the forest, a breath, then a slow pan south-east
    # and a pull back until Dimbam (where both STF chiefs were that night) is in the frame with the end of the walk.
    "K02_walk_night": dict(light="night", frames=840, fstop=0.55, keys=[
        (1, (11.752, 77.006), 3.3, 30.0, 52.0, 35),
        (456, (11.690, 77.012), 3.5, 31.0, 52.0, 35),
        (504, (11.690, 77.012), 3.5, 31.0, 52.0, 35),
        (840, (11.655, 77.062), 5.3, 34.0, 55.0, 33)]),
    # S06 (20 s) + S07 (15 s): an overcast monsoon day, a slow drift along the forests (the camps moved 50 to 80
    # times), carrying on to Talavadi, where Gopal walked in on 2 Aug. One move, no stop at the cut.
    "K03_drift_day": dict(light="overcast", frames=840, fstop=0.5, keys=[
        (1, (11.598, 77.098), 5.4, 37.0, 55.0, 33),
        (840, (11.738, 77.020), 4.4, 31.0, 53.0, 34)]),
    # S12 (still): the home view (S10's camera) in day light: the three clues mark one by one on it
    "K04_home_day": dict(light="day", frames=1, fstop=0.4, keys=[
        (1, (11.6656, 77.0727), 7.5, 35.0, 55.0, 32)]),
    # S10 (still): the same view at night, for the dissolve from the night Nagappa walked out to the 5 pm fact
    "K05_home_night": dict(light="night", frames=1, fstop=0.4, keys=[
        (1, (11.6656, 77.0727), 7.5, 35.0, 55.0, 32)]),
    # S08 (4K still, Mac 2026-12-20, the PC's ask): "forest survey" background, straight down (84 deg), north up,
    # about 11 km across: the NH 948 forest road north of Hasanur near the left edge, Hasanur just below the frame,
    # Gedesal just above it; dense forest elsewhere. Overcast, no clouds.
    "K09_s08_topdown": dict(light="overcast", frames=1, fstop=0.4, keys=[
        (1, (11.685, 77.160), 2.05, 0.0, 84.0, 33)]),
    # ---- EAST stage (2026-12-19 overnight) ----
    # S11 (20 s): 16 Oct, Govindaraj walks out at 5 pm and is in Erode by 7.30 pm. Golden light; the camera travels
    # east-south-east with the line, from the forest's southern edge past Sathyamangalam and Gobichettipalayam to Erode.
    # S11 (2 x 10 s, 2026-12-19 v2): one 60 km move had to fly so high that the forest and the towns were specks (user:
    # "the cities aren't seen clearly... no dense forest, no thickness"). Now two closer shots and a dissolve, the way the
    # plan's "golden, then dusk, then city lights" reads: (a) 5 pm at the forest's edge above Bannari, looking south over
    # Bannari, the Bhavanisagar dam and the Bhavani valley to Sathyamangalam, the sun from the right (side light), the
    # camera drifting east, the way he went; (b) 7.30 pm, Erode from the west (the way he came in), no moon yet.
    "K06_forest_edge_golden": dict(light="golden", frames=240, fstop=2.5, focus_ll=(11.512, 77.245), keys=[
        # v2p (2026-12-19): from the plains 6 km south of Sathyamangalam, 2 km up, looking due north: the town fills the
        # middle (about 700 px wide, 5.4-6.1 km away), the Bhavani through it, and the dense forest rises behind it in
        # the top third; the 5 pm sun (az 257.5) comes from the left and a little behind. Slow push, under 1 px a frame.
        # Earlier: from above the Dimbam ghat looking south-east (v2i: the town a salmon smear on the top edge, 16-18 km)
        # and from above the forest north of the town looking south (v2o: a big near hill with thin crowns, a black
        # shadow, the town still a pink patch at 12-13 km). Focus on the far side of the town.
        # tilt 16 (not 15-15.5): the top edge showed a strip of sky over the far hills at the start (v2p f 1)
        (1, (11.517, 77.245), 1.55, 0.0, 16.0, 40),
        (240, (11.519, 77.245), 1.46, 0.0, 16.0, 40)]),
    "K06_erode_night": dict(light="night", frames=240, fstop=1.0, keys=[
        (1, (11.3306, 77.7277), 1.50, 75.0, 40.0, 32),
        (240, (11.3350, 77.7220), 1.30, 80.0, 41.0, 32)]),
    # S13 (30 s): 14 Nov, the release night, three versions. A wide hold from Dimbam and Bannari in the west to Anthiyur
    # and the Kaveri side in the east (where the release ended up), a very slow push.
    "K07_release_night": dict(lamp_gain=3.0, light="night", frames=720, fstop=0.5, keys=[
        (1, (11.490, 77.440), 14.2, -1.0, 72.0, 32),
        (720, (11.494, 77.440), 14.0, -1.0, 72.0, 32)]),
    # S14 (20 s): 15-16 Nov, the Kaveri side: a morning push north along the Erode-Mettur road, from Bhavani past
    # Singampettai and Boothapadi into the Muzhiyanur zone (the hamlet is on no map).
    "K08_kaveri_side": dict(light="day", frames=480, fstop=0.5, keys=[
        # 2026-12-19: 21 km -> about 6.5 km, from Singampettai and Boothapadi up the road to the Muzhiyanur zone by
        # Nerunjipettai, the Kaveri on the right; at this distance palms, plots and roofs are 3-15 px (GPT_06's density)
        (1, (11.598, 77.733), 1.30, 10.0, 54.0, 35),
        (480, (11.652, 77.752), 1.15, 14.0, 56.0, 35)]),
    # S14 v2 (20 s, 2026-12-24): Muzhiyanur is on Google Maps, beside Boothapadi, so the camera begins over those two villages
    # and glides east-south-east with the road until Singampettai, the Ammapettai junction and the Kaveri are in the frame.
    "K08b_muzhiyanur": dict(light="day", frames=480, fstop=0.5, keys=[
        (1, (11.6115, 77.7000), 1.12, 8.0, 54.0, 35),
        (480, (11.6040, 77.7310), 1.34, 12.0, 56.0, 35)]),
    # TEST (2026-12-19, user: "Can you generate one frame from blender to get that night look as shown in the image"):
    # ChatGPT's night frame: a closer, lower view, the village near the bottom, the walk heading away into the forest
    "KT_gpt_night": dict(light="night", frames=1, fstop=0.6, keys=[
        (1, (11.7315, 76.9996), 2.1, 130.0, 40.0, 30)]),
}

# sun (azimuth from north, elevation) per light; night = a dim cool sky from the south-west (no moon that night)
SUNS = {"golden": (264.0, 17.5), "day": (298.0, 34.0), "overcast": (150.0, 60.0), "night": (210.0, 50.0)}

# ---- land v2 (2026-12-19, CH10 redo brief v2): the look of each plate and its real sun or moon ----
# (azimuth from north, elevation) computed for the date and hour (sun: NOAA; moon: Meeus, topocentric):
#   16 Oct 2000 5 pm IST: sun az 257.5, el 13.9 (sets ~6 pm); moon rises ~8.45 pm, so none in S11
#   14 Nov 2000: moon (90 % lit, 3 days after full) rises ~8.30 pm at az 68; 10 pm az 70.8 el 20.9; midnight el 48
#   15 Nov 2000 8 am IST: sun az 116, el 23
#   30 Jul and 27-28 Sep 2000: the moon is below the horizon all night (new moon): moonless, no moon shadows;
#   the "fill" there is a broad soft sky light, not a moon
# moonless (no moon those nights): a soft cool 'starlight' key, not a moon; broken = a monsoon day with sun between
# drifting clouds (cloud shadows on the land), so the hills read like CH01's day (user on v1: 'proper light')
LOOKS_V2 = {
    "K01_descent_night": ("moonless", (225.0, 38.0)),
    "K02_walk_night": ("moonless", (225.0, 38.0)),
    "K03_drift_day": ("broken", (300.0, 40.0)),
    "K04_home_day": ("day", (298.0, 34.0)),
    "K05_home_night": ("moonless", (225.0, 38.0)),
    "K06_forest_edge_golden": ("golden", (257.5, 13.9)),   # 16 Oct 2000, 5 pm
    "K06_erode_night": ("moonless", (225.0, 38.0)),        # 16 Oct, 7.30 pm: moonrise ~8.45 pm
    "K07_release_night": ("moonlit", (70.8, 20.9)),
    "K08_kaveri_side": ("morning", (116.0, 23.0)),
    "K08b_muzhiyanur": ("morning", (116.0, 23.0)),
    "KT_gpt_night": ("moonless", (225.0, 38.0)),
    "K09_s08_topdown": ("overcast", (300.0, 40.0)),
}


def _ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * t * (t * (t * 6 - 15) + 10)            # smootherstep: soft start and stop


def cam_params(name, f):
    """look (x, y), distance, az, tilt, lens of plate `name` at frame f (eased between its keys)."""
    ks = PLATES[name]["keys"]
    if f <= ks[0][0] or len(ks) == 1:
        k = ks[0]; lx, ly = model_xy(*k[1]); return lx, ly, k[2], k[3], k[4], k[5]
    for k0, k1 in zip(ks[:-1], ks[1:]):
        if k0[0] <= f <= k1[0]:
            u = _ease((f - k0[0]) / max(1, k1[0] - k0[0]))
            x0, y0 = model_xy(*k0[1]); x1, y1 = model_xy(*k1[1])
            mix = lambda a, b: a + (b - a) * u
            return mix(x0, x1), mix(y0, y1), mix(k0[2], k1[2]), mix(k0[3], k1[3]), mix(k0[4], k1[4]), mix(k0[5], k1[5])
    k = ks[-1]; lx, ly = model_xy(*k[1]); return lx, ly, k[2], k[3], k[4], k[5]


def view_dir(az, tilt):
    a, t = math.radians(az), math.radians(tilt)
    return np.array([math.sin(a) * math.cos(t), math.cos(a) * math.cos(t), -math.sin(t)])


# camera v2 (2026-12-19): the look point's height no longer follows the ground under it frame by frame (every hill
# under the aim made the camera bob: K03 jerk up to 23 m a frame). It is the average ground height in a 2.5 km
# disc round each key's look point, eased between keys like everything else, so the move is smooth.
# VEER_CAM=1 gives the old camera (only to re-track the v1 frames).
CAM_V = int(os.environ.get("VEER_CAM", "2"))
_LOOK_H = {}


def _disc_h(lat_lon, height_at, r_m=2500.0):
    x0, y0 = model_xy(*lat_lon)
    rs = np.array([0.0] + [r_m * 0.5] * 6 + [r_m] * 12) * S
    th = np.array([0.0] + list(np.linspace(0, 2 * np.pi, 6, endpoint=False)) + list(np.linspace(0, 2 * np.pi, 12, endpoint=False)))
    return float(np.mean([float(height_at(x0 + r * math.cos(t), y0 + r * math.sin(t))) for r, t in zip(rs, th)]))


def look_h(name, f, height_at):
    ks = PLATES[name]["keys"]
    if name not in _LOOK_H:
        _LOOK_H[name] = [_disc_h(k[1], height_at) for k in ks]
    hs = _LOOK_H[name]
    if f <= ks[0][0] or len(ks) == 1:
        return hs[0]
    for i in range(len(ks) - 1):
        if ks[i][0] <= f <= ks[i + 1][0]:
            u = _ease((f - ks[i][0]) / max(1, ks[i + 1][0] - ks[i][0]))
            return hs[i] + (hs[i + 1] - hs[i]) * u
    return hs[-1]


def camera(name, f, height_at):
    """camera position, look point (3D) and lens at frame f; height_at(x, y) gives the terrain height."""
    lx, ly, dist, az, tilt, lens = cam_params(name, f)
    lz = look_h(name, f, height_at) if CAM_V >= 2 else float(height_at(lx, ly))
    look = np.array([lx, ly, lz])
    return look - view_dir(az, tilt) * dist, look, lens, az, tilt


def footprint(name, f, height_at, grow=1.0, z=None):
    """where the frame's four corners meet the ground plane at the look point's height (model x, y)."""
    pos, look, lens, az, tilt = camera(name, f, height_at)
    fwd = view_dir(az, tilt); right = np.cross(fwd, [0, 0, 1]); right /= np.linalg.norm(right); up = np.cross(right, fwd)
    zg = look[2] if z is None else z
    out = []
    for u, v in ((-grow, -grow), (grow, -grow), (grow, grow), (-grow, grow)):
        ray = fwd + right * (u * 18 / lens) + up * (v * 10.125 / lens)
        s = (zg - pos[2]) / ray[2] if ray[2] < 0 else 60.0
        p = pos + ray * min(s, 60.0); out.append((p[0], p[1]))
    return np.array(out)


if __name__ == "__main__":
    from PIL import Image, ImageDraw
    d = np.load(os.path.join(DATA_DIR, "region_grid.npz")); H0 = d["height"]; HMIN = float(H0.min())
    ny, nx = H0.shape

    def height_at(x, y):
        gx = int(np.clip((x / S + G["w"] / 2) / G["step"], 0, nx - 1)); gy = int(np.clip((y / S + G["h"] / 2) / G["step"], 0, ny - 1))
        return (H0[gy, gx] - HMIN) * ZE * S

    im = Image.open(os.path.join(DATA_DIR, "preview_region_sat.jpg")).convert("RGB")
    IW, IH = im.size; dr = ImageDraw.Draw(im)
    to_px = lambda x, y: ((x + HALF_W) / (2 * HALF_W) * IW, (HALF_H - y) / (2 * HALF_H) * IH)
    cols = {"K01": (255, 80, 60), "K02": (60, 200, 255), "K03": (255, 220, 40), "K04": (255, 255, 255), "K05": (200, 120, 255),
            "K06": (255, 80, 60), "K07": (60, 200, 255), "K08": (255, 220, 40), "KT_": (120, 255, 120)}
    for name, p in PLATES.items():
        if bool(EAST_PLATE.match(name)) != (STAGE == "east"):
            continue
        worst = 9.0
        for f in sorted(set([1, p["frames"]] + list(range(1, p["frames"] + 1, 24)))):
            fp = footprint(name, f, height_at, z=0.0)          # the lowest ground: the widest the frame gets
            m = min(HALF_W - np.abs(fp[:, 0]).max(), HALF_H - np.abs(fp[:, 1]).max())
            worst = min(worst, m)
            if f in (1, p["frames"]) or f % 240 == 1:
                dr.polygon([to_px(*q) for q in fp], outline=cols[name[:3]])
        print(f"{name}: {p['frames']} frames, {p['light']}, nearest frame edge to the model edge {worst * 5:.1f} km",
              "OK" if worst > 0.15 else "<-- the table shows")
    for k, (la, lo) in PINS.items():
        x, y = model_xy(la, lo); px, py = to_px(x, y); dr.ellipse((px - 4, py - 4, px + 4, py + 4), fill=(255, 255, 255)); dr.text((px + 6, py - 6), k, fill=(255, 255, 255))
    for k, path in ROUTES.items():
        dr.line([to_px(*model_xy(la, lo)) for la, lo in path], fill=(255, 140, 40), width=3)
    chk = "plates_check_east.jpg" if STAGE == "east" else "plates_check.jpg"
    im.save(os.path.join(HERE, "renders", chk), quality=88)
    print("drawn renders/" + chk, im.size)
