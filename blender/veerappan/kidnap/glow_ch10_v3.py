"""CH10 night plates v3: the v2 plates + town glow (2026-12-22, user: "Add glow to the cities on all maps please(night shots)").
Reads the finished v2 plates, writes v3 next to them. Town positions (the real places) come from data/town_pins_v2.json, cut from renders/tracks_v2.

  python -I glow_ch10_v3.py [S01 S03 S04 S10 S11b S13] [--threads 8]     on the Mac: python3 -I
  python -I glow_ch10_v3.py S01 --stills 72,460 --to <folder>            (before | after pictures)
S10: only its night half glows (the dissolve to the golden afternoon is at 10.0 - 11.5 s).
"""
import argparse, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "_kit"))
import acv_townglow as T  # noqa: E402

ROOT = "S:/ACViO" if os.name == "nt" else os.path.expanduser("~/ACViO")
P = os.path.join(ROOT, "Veerappan - The Man The Forest Hid", "05 Videos", "Graphics", "CH10 final v2", "Plates")
# shot: plate, gain, track, its first frame, until
SHOTS = {"S01": ("CH10_S01_descent-to-gajanur", 2.0, "K01_descent_night", 1, None),
         "S03": ("CH10_S03_first-night-walk", 2.0, "K02_walk_night", 1, None),
         "S04": ("CH10_S04_stf-at-dimbam", 2.0, "K02_walk_night", 504, None),
         "S10": ("CH10_S10_nagappa-gets-out", 2.0, "K05_home_night", 1, 10.0),
         "S11b": ("CH10_S11b_erode-night", 0.40, None, 1, None),
         "S13": ("CH10_S13_release-night", 1.3, "K07_release_night", 1, None)}
# S13's towns: name, the pair that gives the scale there and its real distance (km), the town's radius (km), lamps
EAST = [("Erode", "Erode", "Bhavani", 12.2, 2.6, 150), ("Bhavani", "Erode", "Bhavani", 12.2, 1.3, 50),
        ("Gobichettipalayam", "Sathyamangalam", "Gobichettipalayam", 22.7, 1.3, 55),
        ("Sathyamangalam", "Sathyamangalam", "Gobichettipalayam", 22.7, 1.1, 45), ("Anthiyur", "Sathyamangalam", "Gobichettipalayam", 22.7, .9, 35)]


def towns(shot):
    _, _, trk, f0, _ = SHOTS[shot]
    if not trk: return None
    pins = json.load(open(os.path.join(HERE, "data", "town_pins_v2.json")))[trk]
    at = lambda name, i: pins[name][min(f0 - 1 + i, len(pins[name]) - 1)]

    def f(i):
        d = lambda a, b: math.dist(at(a, i)[:2], at(b, i)[:2])
        if shot != "S13":                                   # Talavadi, sized by its distance to the farm
            x, y = at("Talavadi", i); return [(x, y, .20 * d("Talavadi", "farm"), 46)]
        return [(*at(n, i), km * d(a, b) / real, k) for n, a, b, real, km, k in EAST]
    return f


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("shots", nargs="*"); ap.add_argument("--stills"); ap.add_argument("--to"); ap.add_argument("--threads", type=int, default=8)
    a = ap.parse_args()
    for s in a.shots or list(SHOTS):
        name, gain, _, _, until = SHOTS[s]; src = os.path.join(P, name + "_plate_v2.mp4")
        out = a.to if a.stills else os.path.join(P, name + "_plate_v3.mp4")
        if not a.stills and os.path.exists(out): print("have", out); continue
        T.run(src, out, gain, until, 1.5, towns(s), [int(v) for v in a.stills.split(",")] if a.stills else None, a.threads)
