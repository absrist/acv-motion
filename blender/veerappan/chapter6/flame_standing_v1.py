"""The film's last picture, Ending S13 (PC, 29 Dec 2026): the brass lamp is lit on its stone and burns; nobody lifts it (2 strangers said a lamp that circles with nobody seen looks as if it floats). The evening comes slowly round it; a trace of night light stays on the shrine as long as somebody speaks; then the shrine sinks into the dark too and only the lamp is left (like the title at the start, which sinks into the forest); then the picture fades out: the lamp itself never goes out.
Made from the layers of flame_layers_v2.py (day_0001, flame_0268 to 0291, flame_0745 to 0844), so the voice sets the times and nothing has to be rendered again.
  blender -b --factory-startup --python flame_standing_v1.py -- <layers folder> <out folder>
env (pictures of the finished clip, 24 a second; the values fit the user's rough reading in version 8, the shot begins at 1:02:39.04):
  N 544 whole length | DAY 62 before the lamp is lit | FADE 96-300 the evening | GAMMA 2.2 how even it looks | REST .32 light that stays in the night (average brightness 29; the film's other night scenes have 23 to 34; .12 had 12, and .24 was hard to read on a phone), TINT ".40 .80 1.0" its colour | SINK 352-470 it goes too | OUTF 482-520 the picture fades out | ONLY 40,90 = only these pictures
268 to 291 = the lamp is lit; 745 to 844 = it burns: repeated, 24 pictures dissolved into each other (light adds up, so a dissolve is a real change of light)."""
import sys, os, numpy as np, bpy, OpenImageIO as oi, PyOpenColorIO as oc
a = sys.argv[sys.argv.index("--") + 1:]; L, out = a[0], a[1]; E = os.environ.get; I = lambda k, d: int(E(k, d)); EXP = float(E("EXP", ".5")); os.makedirs(out, exist_ok=True)
cfg = oc.Config.CreateFromFile(bpy.utils.system_resource("DATAFILES", path="colormanagement") + "/config.ocio"); lv = oc.LegacyViewingPipeline(); lv.setDisplayViewTransform(oc.DisplayViewTransform(src=oc.ROLE_SCENE_LINEAR, display="sRGB", view="AgX")); lv.setLooksOverrideEnabled(True); lv.setLooksOverride("AgX - Medium High Contrast"); cpu = lv.getProcessor(cfg).getDefaultCPUProcessor()
def rd(f): i = oi.ImageInput.open(f); assert i, f; x = i.read_image(oi.FLOAT)[:, :, :3]; i.close(); return np.ascontiguousarray(x, np.float32)
M = {}
def fl(f):
    if f not in M:
        if len(M) > 130: M.pop(next(iter(M)))
        M[f] = rd(f"{L}/flame_{f:04d}.exr")
    return M[f]
day = rd(f"{L}/day_0001.exr"); ss = lambda x: (lambda u: u * u * (3 - 2 * u))(min(max(x, 0), 1)); two = lambda k, d: tuple(map(int, E(k, d).split("-"))); f0, f1 = two("FADE", "96-300"); o0, o1 = two("OUTF", "482-520"); s0, s9 = two("SINK", "352-470"); GA, REST, SG = float(E("GAMMA", "2.2")), float(E("REST", ".32")), float(E("SINKG", "1.2")); TINT = np.array([float(v) for v in E("TINT", ".40 .80 1.0").split()], np.float32)
N, D = I("N", 544), I("DAY", 62); X = 24; A0, A1 = 745, 844; LOOP = A1 - A0 + 1 - X; ONLY = [int(v) for v in E("ONLY", "").split(",") if v] or range(1, N + 1)
def flame(n):                  # n = 1 ... N -> the light of the flame in this picture
    t = n - D - 1
    if t < 0: return None
    k, j = divmod(max(o1 - n, 0), LOOP); f = A1 - j; x = fl(f)
    if j < X and k > 0: u = ss((j + 1) / (X + 1)); x = u * x + (1 - u) * fl(A0 + X - 1 - j)      # inside a dissolve: the next round is already there
    if t < 24 + X: g = fl(min(268 + t, 291)); u = ss((t - 24 + 1) / (X + 1)); x = u * x + (1 - u) * g
    return x
for n in ONLY:
    u = ss((n - f0) / (f1 - f0)); k = (1 - u) ** GA; g = flame(n); night = REST * TINT * (1 - ss((n - s0) / (s9 - s0))) ** SG; col = 1 - u * (1 - (.55 + .45 * TINT))      # the daylight turns a little cooler while it goes
    x = np.ascontiguousarray((day * (night + (1 - REST * TINT) * k * col) + (g if g is not None else 0)) * 2 ** EXP, np.float32); cpu.applyRGB(x); x = np.clip(x, 0, 1) * (1 - ss((n - o0) / (o1 - o0)))
    y = (x * 65535 + .5).astype(np.uint16); o = oi.ImageOutput.create(f"{out}/f_{n:04d}.png"); o.open(f"{out}/f_{n:04d}.png", oi.ImageSpec(y.shape[1], y.shape[0], 3, oi.UINT16)); o.write_image(y); o.close()
print("STANDING", len(list(ONLY)), "pictures", flush=True)
