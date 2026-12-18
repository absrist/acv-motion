"""Veerappan CH10 (kidnap route): the camera plates on the regional clay stage, in one place.

Used by build_plate.py (Blender: builds one .blend per plate), render_plate.py (render lanes and tracks) and
plain Python (checks). No bpy here: numpy and the stage's grid only.

A plate = a camera move (keys of look point, distance, view direction, tilt, lens), a light and a length.
Angles: az = the direction the camera looks, degrees from north, clockwise; tilt = degrees below the horizon.
Distances are model units: 1 unit = 5 km (scale 1:5000, as CH01). The home view is S10's (look north-east, 55 deg).

  python -I plates.py            prints each plate's frame edges (must stay on the model) and draws plates_check.jpg
"""
import json, math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
S = 1 / 5000.0
ZE = 1.6
_vec = json.load(open(os.path.join(HERE, "data", "region_vectors.json")))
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
    # TEST (2026-12-19, user: "Can you generate one frame from blender to get that night look as shown in the image"):
    # ChatGPT's night frame: a closer, lower view, the village near the bottom, the walk heading away into the forest
    "KT_gpt_night": dict(light="night", frames=1, fstop=0.6, keys=[
        (1, (11.7315, 76.9996), 2.1, 130.0, 40.0, 30)]),
}

# sun (azimuth from north, elevation) per light; night = a dim cool sky from the south-west (no moon that night)
SUNS = {"golden": (264.0, 17.5), "day": (298.0, 34.0), "overcast": (150.0, 60.0), "night": (210.0, 50.0)}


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


def camera(name, f, height_at):
    """camera position, look point (3D) and lens at frame f; height_at(x, y) gives the terrain height."""
    lx, ly, dist, az, tilt, lens = cam_params(name, f)
    look = np.array([lx, ly, float(height_at(lx, ly))])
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
    d = np.load(os.path.join(HERE, "data", "region_grid.npz")); H0 = d["height"]; HMIN = float(H0.min())
    ny, nx = H0.shape

    def height_at(x, y):
        gx = int(np.clip((x / S + G["w"] / 2) / G["step"], 0, nx - 1)); gy = int(np.clip((y / S + G["h"] / 2) / G["step"], 0, ny - 1))
        return (H0[gy, gx] - HMIN) * ZE * S

    im = Image.open(os.path.join(HERE, "data", "preview_region_sat.jpg")).convert("RGB")
    IW, IH = im.size; dr = ImageDraw.Draw(im)
    to_px = lambda x, y: ((x + HALF_W) / (2 * HALF_W) * IW, (HALF_H - y) / (2 * HALF_H) * IH)
    cols = {"K01": (255, 80, 60), "K02": (60, 200, 255), "K03": (255, 220, 40), "K04": (255, 255, 255), "K05": (200, 120, 255)}
    for name, p in PLATES.items():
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
    im.save(os.path.join(HERE, "renders", "plates_check.jpg"), quality=88)
    print("drawn renders/plates_check.jpg", im.size)
