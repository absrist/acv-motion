"""New rings for a finished packed scene of VI S46 (PC, 29 Dec 2026): only the picture "ACV_rings" changes (light on the wall, slope of the water).
  1. <venv python> -I ring_light_v1.py make <atlas.npy>      env as in hut_voice_v1.py: WIN BACK UNREST OFF SOFTPX SLOPE
  2. blender -b <old.blend> -y --python ring_light_v1.py -- put <atlas.npy> <new.blend>"""
import sys, os, math, random, numpy as np
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
if a[0] == "make":
    L = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hut_voice_v1.py"), encoding="utf8").read().replace("\r\n", "\n").split("\n"); i = next(k for k, l in enumerate(L) if l.startswith("lam, step = ")); j = next(k for k, l in enumerate(L) if l.startswith('log("light and rings:'))
    g = dict(E=lambda k, d: float(os.environ.get(k, d)), math=math, np=np, random=random, N=288, RW=.0372); exec("\n".join(L[i:j]), g); np.save(a[1], g["atlas"]); print("atlas", g["atlas"].shape, "light at most", round(float(g["atlas"][..., 0].max()), 2))
else:
    import bpy
    t = np.load(a[1]); m = bpy.data.images["ACV_rings"]; assert tuple(m.size) == (t.shape[1], t.shape[0]), (tuple(m.size), t.shape); old = np.empty(t.size, np.float32); m.pixels.foreach_get(old); print("old light at most", round(float(old.reshape(t.shape)[..., 0].max()), 2)); m.pixels.foreach_set(t.astype(np.float32).ravel()); m.update(); m.pack(); bpy.ops.wm.save_as_mainfile(filepath=a[2], compress=True); print("SAVED", a[2], "LEFT", [i.name for i in bpy.data.images if i.source == "FILE" and not i.packed_file and i.users])
