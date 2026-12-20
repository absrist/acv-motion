"""Flashback 1: grade the CH01 rich day forest renders (FB1-S02..S04) into the film's one look (two-tone, the ambulance
road colours), so they sit next to the new FB1 3D stills, with the same light grain as the pushes (acv_push.py). Look `twotone` in motion/_kit/acv_grade.py (2026-12-20).

  python -I fb1_twotone_grade.py
"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "_kit"))
import acv_grade as G

B = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender"
JOBS = (("CH01_S02_forest_push_rich_v1", "FB1_S02_forest_push_twotone_v1.mp4"),
        ("CH01_S03_zoom_gopinatham_rich_v1", "FB1_S03_zoom_gopinatham_twotone_v1.mp4"),
        ("CH01_S04_gorge_rich_v1", "FB1_S04_kaveri_gorge_twotone_v1.mp4"))

if __name__ == "__main__":
    for src, out in JOBS:
        o = f"{B}/Flashback 1 v2/{out}"
        if os.path.exists(o):
            print("have", out, flush=True); continue
        t = time.time(); r = G.encode(f"{B}/{src}/frames", o, "twotone_grain", workers=8)
        print(out, r[1], "frames", round(time.time() - t), "s", flush=True)
