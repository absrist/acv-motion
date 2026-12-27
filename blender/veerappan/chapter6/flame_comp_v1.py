"""Puts the 2 layers of Ending S13 together (see flame_layers_v1.py). Runs in Blender's own Python (it has the film's colour rules, OCIO):
  blender -b --factory-startup --python flame_comp_v1.py -- <layers folder> <out folder> [plan]
plan = a list of parts "flame frames : day at the start > day at the end", joined by commas; "-" = no flame yet. The film's first plan:
  "-x267:1>1, 268-589:1>1, 590-712:1>0, 713-985:0>0, -x15:0>0"
Each part names the flame's own frames, so a round can be cut out ("355-421" is 1 round) or said twice. Writes f_####.png, 16 bit."""
import sys, os, re, numpy as np, bpy, OpenImageIO as oi, PyOpenColorIO as oc
a = sys.argv[sys.argv.index("--") + 1:]; L, out = a[0], a[1]; plan = a[2] if len(a) > 2 else "-x267:1>1, 268-589:1>1, 590-712:1>0, 713-985:0>0, -x15:0>0"; EXP = float(os.environ.get("EXP", ".5")); os.makedirs(out, exist_ok=True)
cfg = oc.Config.CreateFromFile(bpy.utils.system_resource("DATAFILES", path="colormanagement") + "/config.ocio"); lv = oc.LegacyViewingPipeline(); lv.setDisplayViewTransform(oc.DisplayViewTransform(src=oc.ROLE_SCENE_LINEAR, display="sRGB", view="AgX")); lv.setLooksOverrideEnabled(True); lv.setLooksOverride("AgX - Medium High Contrast"); cpu = lv.getProcessor(cfg).getDefaultCPUProcessor()
def rd(f): i = oi.ImageInput.open(f); assert i, f; x = i.read_image(oi.FLOAT)[:, :, :3]; i.close(); return np.ascontiguousarray(x, np.float32)
day = rd(f"{L}/day_0001.exr"); n = 0; last = None; ss = lambda x: x * x * (3 - 2 * x)
def put(x, k):
    global last
    x = np.ascontiguousarray(x * 2 ** EXP, np.float32); cpu.applyRGB(x); y = (np.clip(x, 0, 1) * 65535 + .5).astype(np.uint16); o = oi.ImageOutput.create(f"{out}/f_{k:04d}.png"); o.open(f"{out}/f_{k:04d}.png", oi.ImageSpec(y.shape[1], y.shape[0], 3, oi.UINT16)); o.write_image(y); o.close()
for part in plan.split(","):
    fr, dd = part.strip().split(":"); d0, d1 = map(float, dd.split(">")); m = re.match(r"-x(\d+)$", fr); F = [None] * int(m[1]) if m else list(range(int(fr.split("-")[0]), int(fr.split("-")[1]) + 1))
    for i, f in enumerate(F): u = ss((i + 1) / len(F)); k = d0 + (d1 - d0) * u; n += 1; put(day * k + (rd(f"{L}/flame_{f:04d}.exr") if f else 0), n)
    print("PART", part.strip(), "up to frame", n, flush=True)
print("COMP", n, "frames", flush=True)
