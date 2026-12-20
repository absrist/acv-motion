"""Flashback 1: slow pushes on the six 4K stills (user, 2026-12-20: "Pushes on the stills"), 16 s each = the shot
list's 14 s + 1 s of handle at each end. Kit: motion/_kit/acv_push.py. Runs one process per shot.

  python -I fb1_pushes.py            (all)      python -I fb1_pushes.py S06a   (one)
"""
import os, sys, time
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "_kit"))
import acv_push, acv_stillwater

# moving water (user, 20:40 "Add the moving water"): water passes from fb1_water_pass.py, lens from each scene's camera;
# these shots are written as _push_v2 (v1 = the plain push, kept)
WATER = {"S01": ("dam", 40.0), "S06a": ("waterhole", 50.0)}

D = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Flashback 1 v2/"
#        id      still                                              out                                       push toward (u, v)   zoom
SHOTS = [("S01", "FB1_S01_mettur_dam_1934_4k_twotone_v1.png",        "FB1_S01_mettur_dam_1934_push_v1.mp4",        (0.47, 0.40), 1.10),  # the drowned temple
         ("S05", "FB1_S05_gopinatham_dusk_4k_twotone_v1.png",        "FB1_S05_gopinatham_dusk_push_v1.mp4",        (0.68, 0.66), 1.10),  # the lit doorways
         ("S06a", "FB1_S06a_first_elephant_waterhole_4k_twotone_v1.png", "FB1_S06a_first_elephant_push_v1.mp4",   (0.52, 0.55), 1.08),  # the herd
         ("S07", "FB1_S07_tusks_4k_twotone_v2.png",                  "FB1_S07_tusks_push_v1.mp4",                  (0.60, 0.62), 1.08),  # tusks by the lantern
         ("S08", "FB1_S08_checkpost_night_4k_twotone_v1.png",        "FB1_S08_checkpost_night_push_v1.mp4",        (0.45, 0.55), 1.10),  # lorry at the barrier
         ("S06", "FB1_S06_sandalwood_hideout_4k_twotone_v2.png",     "FB1_S06_sandalwood_hideout_push_v1.mp4",     (0.50, 0.60), 1.08)]  # billets and lantern


def run(job):
    i, (sid, still, out, to, zoom) = job
    src, fx = D + still, None
    if sid in WATER:
        src = acv_push.load(D + still); W = acv_stillwater.StillWater(D + "_water_passes/" + sid, WATER[sid][0], src, WATER[sid][1])
        fx, out = W.frame, out.replace("_push_v1", "_push_v2")
    t = time.time(); acv_push.push(src, D + out, to, zoom, seconds=16, seed=i + 1, fx=fx)
    return f"{sid} {out} {round(time.time() - t)} s"


if __name__ == "__main__":
    want = sys.argv[1:]
    jobs = [(i, s) for i, s in enumerate(SHOTS) if not want or s[0] in want]
    with Pool(len(jobs)) as pool:
        for r in pool.imap_unordered(run, jobs):
            print(r, flush=True)
