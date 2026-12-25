"""CH12_S07_van-far v3 (Mac, 25 Dec 2026; v3: the earth beside the tar is narrower, darker and uneven, v2 looked like a kerb; the bands on the trees lighter; v1 was too bright for 10.50 PM and the road melted into the fields: darker, pale earth beside the tar, a finer road, the van a bit further): the van from far, for the 43 seconds of black of Chapter XII (18 October 2004, 10.50 to 11.10 PM). 2 stills: VAN_LIGHTS=1 (the headlights are on) and VAN_LIGHTS=0 (they went out: only a dark shape in the mist).
The road seen from the police's end. The approved van of the cold open, Chapter III's low-poly trees and mist. Old trees with white bands, flat fields. Nobody, no weapons, no lorry in this view, no holes, no smoke, no lamps (the user's low-poly rule of 24 Dec).
  VAN_LIGHTS=1 blender -b --factory-startup --python build_ch12_s07_van-far_v3.py -- <out.blend> <still.png> <samples> <frame>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "chapter3"))
import ch03_common as Q, ch03_yard as Y, ch03_trees as T
from ch03_common import *
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[van-far]", *a, flush=True); ON = os.environ.get("VAN_LIGHTS", "1") == "1"
rng = random.Random(18102004); C.reset(); M = P.materials(); AMB = os.path.join(VEER, "ambulance")
road = photo_grey("ACV_road_tar", "asphalt_02", "#2c302f", "#4a4e4b", (.42, .75), .9); soil = photo_grey("ACV_fields_plain", "gravelly_sand", "#3a3d37", "#5a5c53", (.86, .97), .25, nstr=.7); edge = photo_grey("ACV_road_edge", "gravelly_sand", "#4a4b43", "#706f64", (.86, .97), .5, nstr=.7)
# ---------------------------------------------------------------- the land: flat fields, a narrow road along y
RW = 2.6
def H(X, Y): d = np.clip((np.abs(X) - RW - 1.0) / 1.8, 0, 1); return -.05 - d * d * (3 - 2 * d) * (.22 + .10 * np.sin(X * .21 + 1) * np.cos(Y * .17)) + np.clip((np.abs(X) - 60) / 60, 0, 1) * .6
g, FLD = C.terrain("ACV_fields", -130, 130, -12, 260, (260, 270), H, soil); gz = lambda x, y: float(C.ground_z(FLD, np.array([x]), np.array([y]))[0]); C.plane("ACV_road", -RW, RW, -12, 260, 0.0, road, 1, 64)
def strip(name, side, y0=-12, y1=260, n=1360):      # a strip of earth with 2 uneven edges: it eats into the tar a little, and thins out into the field
    ys = np.linspace(y0, y1, n); w = lambda a, b, c: .5 * np.sin(ys * a + c) + .3 * np.sin(ys * b + 2 * c) + .2 * np.sin(ys * 5.3 + c); xi = RW - .10 + .13 * w(.9, 2.3, side); xo = RW + .62 + .30 * w(.5, 1.7, 3 + side)
    V = [(side * x, y, z) for y, a, b in zip(ys, xi, xo) for x, z in ((a, .006), (b, -.03))]; F = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2)[::side] for k in range(n - 1)]; return K.mesh(name, [tuple(map(float, v)) for v in V], F, edge)
strip("ACV_road_edge_l", -1); strip("ACV_road_edge_r", 1)
# ---------------------------------------------------------------- the van, on its own left, coming towards us
VY = 72.0; lamps = dict(z=.98, y=.69, r=.085, strength=1500.0 if ON else 0.0, spot_deg=58.0, lens_strength=70.0 if ON else 0.0, blend=.6, tilt_deg=3.5)
van = AV.build_vehicle(os.path.join(AMB, "van_profile.json"), "ACV_ambulance", C.col(), lamps=lamps, mirrors=dict(x=1.62, z=1.6, h=.32, l=.16), lightbar_w=.96); van.location = (1.15, VY, 0); van.rotation_euler.z = math.radians(-90); log("van")
# ---------------------------------------------------------------- few big trees in 2 rows, white bands on the near ones
TP = C.tree_protos(); LF = T.tidy(TP)
near = [(-6.8, 24, 0, 10.5), (7.6, 36, 2, 11.5), (-6.6, 55, 1, 12), (7.0, 88, 0, 12), (-6.6, 100, 2, 12.5), (6.6, 128, 1, 13)]
side = [(-22, 58, 4, 11), (25, 66, 1, 12), (-36, 82, 2, 12), (40, 92, 0, 13), (-52, 112, 1, 13), (58, 122, 2, 13)]
T.plant("ACV_road_trees", LF, near + side, gz, .25, .03, seed=8)
white = photo_grey("ACV_band_white", "white_plaster_02", "#d2d4cd", "#f2f3ee", (.8, .96), .4, nstr=.5)
for x, y, k, s in near:
    r0, tp = T.taper(LF[k].data); z0 = gz(x, y); r = lambda z: r0 * s * max(.5, 1 - tp * z / s) if tp < 3 else r0 * s; C.cyl("ACV_band", (x, y, z0 + .75), (x, y, z0 + 1.35), r(.75) * 1.10 + .012, white, seg=20, r2=r(1.35) * 1.06 + .012)
T.plant("ACV_road_bushes", LF, [(-4.6, 22, 5, 1.3), (5.0, 33, 5, 1.6), (-5.2, 45, 5, 1.5), (4.9, 62, 5, 1.7), (12, 40, 5, 1.8), (-13, 50, 5, 1.9)], gz, .10, .04, .5, seed=9, feet=False)
# ---------------------------------------------------------------- night: the sky a little lighter than the trees, mist from the ground
CAM = (-.55, 0, 2.55); LOOK = (.55, VY, 1.75)
C.light("night", key_energy=.75, key_rot=(50, 0, 160), world_strength=.20, haze=((0, 46, 4.5), (70, 100, 11), .0065))
P.mist_cards(CAM, LOOK, ((50, .05, .18, 3.0), (82, .10, .40, 8), (100, .16, .60, 13), (140, .25, .92, 26)))
for i in range(4): bpy.data.objects[f"ACV_mist_{i}"].location.z = .60
log("recolour", RC.recolour(subjects=["ACV_ambulance"], warm=["ACV_ambulance"], warm_emit=["ACV_ambulance"], subject_sat=.2, keep=["ACV_beam_haze", "ACV_mist", "ACV_key", "ACV_sky"])); P.grey_leaves()
C.camera_move("camA", CAM, CAM, LOOK, LOOK, 52, focus=(1.15, VY, 1.2), fstop=8.0, frames=FRAMES)
bpy.context.scene.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "1", .9, log)
