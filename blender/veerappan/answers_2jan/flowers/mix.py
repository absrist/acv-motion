"""day.exr x how much day is left + flame.exr x its strength -> the film's look (AgX); blender -b --factory-startup --python mix.py -- <out.png> <day.exr> <flame.exr|-> <day 0..1> <night 0..1> <flame>"""
import sys, numpy as np, bpy, OpenImageIO as oi, PyOpenColorIO as oc
a = sys.argv[sys.argv.index("--") + 1:]; jobs = [a[i:i + 6] for i in range(0, len(a), 6)]; cfg = oc.Config.CreateFromFile(bpy.utils.system_resource("DATAFILES", path="colormanagement") + "/config.ocio"); lv = oc.LegacyViewingPipeline(); lv.setDisplayViewTransform(oc.DisplayViewTransform(src=oc.ROLE_SCENE_LINEAR, display="sRGB", view="AgX")); lv.setLooksOverrideEnabled(True); lv.setLooksOverride("AgX - Medium High Contrast"); cpu = lv.getProcessor(cfg).getDefaultCPUProcessor()
def rd(f): i = oi.ImageInput.open(f); assert i, f; x = i.read_image(oi.FLOAT)[:, :, :3]; i.close(); return np.ascontiguousarray(x, np.float32)
T = np.array([.40, .80, 1.0], np.float32)
for out, d, f, kd, kn, kf in jobs:
    kd, kn, kf = float(kd), float(kn), float(kf); D = rd(d); x = D * (kd + (1 - kd) * kn * T)
    if f != "-": x = x + rd(f) * kf
    x = np.ascontiguousarray(x * 2 ** .5, np.float32); cpu.applyRGB(x); y = (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8); o = oi.ImageOutput.create(out); o.open(out, oi.ImageSpec(y.shape[1], y.shape[0], 3, oi.UINT8)); o.write_image(y); o.close(); print("[mix]", out)
