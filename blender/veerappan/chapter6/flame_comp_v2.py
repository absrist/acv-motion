"""Puts the 2 layers of Ending S13 together (see flame_layers_v2.py and temple_lamp_v2.py). Runs in Blender's own Python (it has the film's colour rules, OCIO):
  FADE=214-298 blender -b --factory-startup --python flame_comp_v2.py -- <layers folder> <out folder> "<plan>"
plan = parts of the flame layer, joined by commas; "-x62" = 62 pictures without a flame (only the day). FADE = the pictures of the finished clip in which the day goes out.
At the user's own pace (rough reading of 28 Dec, version 8, the shot begins at 1:02:39.04):  "-x62, 268-451, 588-861, -x24"  with FADE=214-298. Rounds are 68 pictures: cut out or repeat whole ones.
Writes f_####.png, 16 bit."""
import sys, os, re, numpy as np, bpy, OpenImageIO as oi, PyOpenColorIO as oc
a = sys.argv[sys.argv.index("--") + 1:]; L, out = a[0], a[1]; plan = a[2] if len(a) > 2 else "-x267:1>1, 268-589:1>1, 590-712:1>0, 713-985:0>0, -x15:0>0"; EXP = float(os.environ.get("EXP", ".5")); os.makedirs(out, exist_ok=True)
cfg = oc.Config.CreateFromFile(bpy.utils.system_resource("DATAFILES", path="colormanagement") + "/config.ocio"); lv = oc.LegacyViewingPipeline(); lv.setDisplayViewTransform(oc.DisplayViewTransform(src=oc.ROLE_SCENE_LINEAR, display="sRGB", view="AgX")); lv.setLooksOverrideEnabled(True); lv.setLooksOverride("AgX - Medium High Contrast"); cpu = lv.getProcessor(cfg).getDefaultCPUProcessor()
def rd(f): i = oi.ImageInput.open(f); assert i, f; x = i.read_image(oi.FLOAT)[:, :, :3]; i.close(); return np.ascontiguousarray(x, np.float32)
day = rd(f"{L}/day_0001.exr"); ss = lambda x: (lambda u: u * u * (3 - 2 * u))(min(max(x, 0), 1)); f0, f1 = map(int, os.environ.get("FADE", "214-298").split("-")); n = 0
plan = a[2] if len(a) > 2 else "-x62, 268-451, 588-861, -x24"
for part in plan.split(","):
    m = re.match(r"-x(\d+)$", part.strip()); F = [None] * int(m[1]) if m else list(range(int(part.split("-")[0]), int(part.split("-")[1]) + 1))
    for f in F:
        n += 1; k = 1 - ss((n - f0) / (f1 - f0)); x = np.ascontiguousarray((day * k + (rd(f"{L}/flame_{f:04d}.exr") if f else 0)) * 2 ** EXP, np.float32); cpu.applyRGB(x); y = (np.clip(x, 0, 1) * 65535 + .5).astype(np.uint16); o = oi.ImageOutput.create(f"{out}/f_{n:04d}.png"); o.open(f"{out}/f_{n:04d}.png", oi.ImageSpec(y.shape[1], y.shape[0], 3, oi.UINT16)); o.write_image(y); o.close()
    print("PART", part.strip(), "up to picture", n, flush=True)
print("COMP", n, "pictures", flush=True)
