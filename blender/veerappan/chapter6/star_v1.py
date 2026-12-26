"""The northern star (PC, 27 Dec 2026): X S22 and S23. "1 report gave the operation a name. Northern Star. ... It failed. ... He was losing his sight."
From black crowns up to 1 star, and then nothing else is in the picture. The star stands low, 11.5 degrees over the horizon, as it really does this far south. Then its focus goes: bigger, softer, only a pale stain.
  FB1_RES=1920x1080 blender -b --factory-startup -y --python star_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
os.environ.setdefault("FB1_FRAMES", "648"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wood6 import *
ARGS = K.args(); log = lambda *a: print("[star]", *a, flush=True); random.seed(22); P.R.seed(22); C.reset(); M = P.materials(); rs = random.Random(22); LAT = 11.5
H = lambda X, Y_: -.13 * np.clip(Y_ - 2, 0, 70) + 2.0 * Q.fbm(X, Y_, 30, 2, 5) + 7 * SS((Y_ - 190) / 260) * (.55 + .9 * Q.fbm(X, Y_, 150, 2, 7)); _, FL = C.terrain("ACV_forest_floor", -420, 420, -30, 620, (520, 520), H, leaf_floor()); gz = gz_of(FL); TP, LF = woods(.56); NEAR = []
for _ in range(9000):
    x, y = rs.uniform(-40, 40), rs.uniform(17, 78)
    if abs(x) < .72 * y + 4 and all((x - a) ** 2 + (y - b) ** 2 > (3.6 + .02 * y) ** 2 for a, b, *_ in NEAR): NEAR.append((x, y, rs.choice((0, 1, 2)), rs.uniform(8.5, 12.0)))
    if len(NEAR) >= 120: break
T.plant("ACV_wood_near", LF, NEAR, gz, .15, .07, seed=8, feet=False); far_woods(TP, gz, 5200, (-400, 400, 74, 610), lambda x, y: True, big=(9, 14), small=(9, 12)); log("woods", len(NEAR))
m = mood("night", low=(.0260, .0415, .0425), top=(.0052, .0095, .0110), soft=.34, sky=E("SKY", "1.0"), sun=E("SUN", ".40"), el=46, az=235, ang=20, a0=30, a1=520, am=.94, mist=.92, exp=E("EXP", "1.25")); D = 3000; a = math.radians(LAT); S_ = Vector((0, math.cos(a), math.sin(a))) * D
G0 = max(gz(x, y) + h - 1.55 for x, y, k, h in NEAR if y < 40 and abs(x) < 16); Z0 = gz(0, 0) + E("Z0", "6.6"); Z1 = Z0 + E("RISE", "11"); PXM = 1920 / 36 * 38 / D; log("near tops", round(G0, 1), "camera", round(Z0, 1), round(Z1, 1)); o, ms_ = halo("star", S_, 1.0, 1.0, (.86, .93, 1.0), 1.0); o.name = "ACV_star_one"; o.data.materials[0].name = "ACV_star_one"; pw = next(n for n in o.data.materials[0].node_tree.nodes if n.type == "MATH" and n.operation == "POWER"); hl, hs = halo("starglow", S_ * .999, 26 / PXM, .05, (.62, .80, .92), 2.6); hl.name = "ACV_star_glow"; hl.data.materials[0].name = "ACV_star_glow"
F0, F1 = 392, 600      # the focus begins to go / is gone
for f in range(1, FRAMES + 1):
    u = float(SS((f - F0) / (F1 - F0))); r_ = 2.6 + 172 * u ** 1.6; tw = 1 + (.10 * math.sin(f * .61) + .08 * math.sin(f * 1.37 + 1)) * (1 - u); bpy.data.objects["ACV_star_one"].scale = (r_ / PXM,) * 3; bpy.data.objects["ACV_star_one"].keyframe_insert("scale", frame=f); pw.inputs[1].default_value = 1.15 + .75 * u; pw.inputs[1].keyframe_insert("default_value", frame=f); st = E("STAR", "2.2") * tw * (2.6 / r_) ** 1.02 + E("STAIN", ".040") * u; ms_.inputs[1].default_value = st; ms_.inputs[1].keyframe_insert("default_value", frame=f); hs.inputs[1].default_value = .050 * (1 - u) * tw; hs.inputs[1].keyframe_insert("default_value", frame=f)
ks = []; TT = E("TT", ".60")
for t in np.linspace(0, 1, 15): e = float(ease(min(1, t / TT), .30)); el = math.radians(-4.5 + (LAT + 4.2 + 4.5) * e); p = Vector((0, 0, Z0 + (Z1 - Z0) * float(ease(min(1, t / (TT * 1.05)), .34)))); ks.append((t, p, p + Vector((0, math.cos(el), math.sin(el))) * 100, p + Vector((0, 60, 0))))
cam = fly(ks, 38, 8.0, warp=lambda x: x); bpy.data.objects["ACV_star_one"]["halo"] = 1; hl["halo"] = 1; face(cam)
for q in ("ACV_star_one", "ACV_star_glow"): c = bpy.data.objects[q]
m["late"] = lambda m: log("dim", dim(("ACV_leaf", "ACV_trunk"), E("LEAF", ".30"))); done(m, [], ["ACV_star"], ["ACV_star"], ARGS, log, sat=.10, warm_emit=["ACV_star"], leaves=(.1, .8))
