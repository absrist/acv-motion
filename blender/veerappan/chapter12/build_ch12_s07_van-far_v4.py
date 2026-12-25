"""CH12_S07_van-far v4 (Mac, 25 Dec 2026; v4, PC 17:23: as dark as LOOK_01 (average 39), the worn white dashes of the cold open's road, poles with its tube lamps: 1 lit far behind the van, the near one dead as in road_v1; clean road edge and bands; v3: the earth beside the tar is narrower, darker and uneven, v2 looked like a kerb; the bands on the trees lighter; v1 was too bright for 10.50 PM and the road melted into the fields: darker, pale earth beside the tar, a finer road, the van a bit further): the van from far, for the 43 seconds of black of Chapter XII (18 October 2004, 10.50 to 11.10 PM). 2 stills: VAN_LIGHTS=1 (the headlights are on) and VAN_LIGHTS=0 (they went out: only a dark shape in the mist).
The road seen from the police's end. The approved van of the cold open, Chapter III's low-poly trees and mist. Old trees with white bands, flat fields. Nobody, no weapons, no lorry in this view, no holes, no smoke, no lamps (the user's low-poly rule of 24 Dec).
  VAN_LIGHTS=1 blender -b --factory-startup --python build_ch12_s07_van-far_v4.py -- <out.blend> <still.png> <samples> <frame>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "chapter3"))
import ch03_common as Q, ch03_yard as Y, ch03_trees as T
from ch03_common import *
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[van-far]", *a, flush=True); ON = os.environ.get("VAN_LIGHTS", "1") == "1"
rng = random.Random(18102004); C.reset(); M = P.materials(); AMB = os.path.join(VEER, "ambulance")
road = photo_grey("ACV_road_tar", "asphalt_02", "#2c302f", "#4a4e4b", (.42, .75), .9); soil = photo_grey("ACV_fields_plain", "gravelly_sand", "#3a3d37", "#5a5c53", (.86, .97), .25, nstr=.7); edge = photo_grey("ACV_road_edge", "gravelly_sand", "#4a4b43", "#706f64", (.86, .97), .5, nstr=.7)
# ---------------------------------------------------------------- the land: flat fields, a narrow road along y
RW = 2.6
def H(X, Y): d = np.clip((np.abs(X) - RW - 1.3) / 1.8, 0, 1); return -.05 - d * d * (3 - 2 * d) * (.22 + .10 * np.sin(X * .21 + 1) * np.cos(Y * .17)) + np.clip((np.abs(X) - 60) / 60, 0, 1) * .6
g, FLD = C.terrain("ACV_fields", -130, 130, -12, 260, (260, 270), H, soil); gz = lambda x, y: float(C.ground_z(FLD, np.array([x]), np.array([y]))[0]); C.plane("ACV_road", -RW, RW, -12, 260, 0.0, road, 1, 64)
def strip(name, side, y0=-12, y1=260, n=1360):      # a strip of earth with 2 uneven edges: it eats into the tar a little, and thins out into the field
    ys = np.linspace(y0, y1, n); w = lambda a, b, c: .5 * np.sin(ys * a + c) + .3 * np.sin(ys * b + 2 * c) + .2 * np.sin(ys * 1.7 + c); xi = RW - .10 + .05 * w(.35, .9, side); xo = RW + .62 + .16 * w(.22, .6, 3 + side)
    V = [(side * x, y, z) for y, a, b in zip(ys, xi, xo) for x, z in ((a, .006), (b, .004))]; F = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2)[::side] for k in range(n - 1)]; return K.mesh(name, [tuple(map(float, v)) for v in V], F, edge)
strip("ACV_road_edge_l", -1); strip("ACV_road_edge_r", 1)
# ---------------------------------------------------------------- the van, on its own left, coming towards us
VY = 72.0; lamps = dict(z=.98, y=.69, r=.085, strength=850.0 if ON else 0.0, spot_deg=58.0, lens_strength=70.0 if ON else 0.0, blend=.6, tilt_deg=3.5)
van = AV.build_vehicle(os.path.join(AMB, "van_profile.json"), "ACV_ambulance", C.col(), lamps=lamps, mirrors=dict(x=1.62, z=1.6, h=.32, l=.16), lightbar_w=.96); van.location = (1.15, VY, 0); van.rotation_euler.z = math.radians(-90); log("van")
dash = photo_grey("ACV_road_dash", "asphalt_02", "#6c6c66", "#c9c8c2", (.6, .9), .9); rd = random.Random(7)
for k in range(34): y_ = -10 + 7.5 * k; C.plane(f"ACV_dash_{k}", -.06, .06, y_, y_ + 3 - rd.uniform(0, .5), .003, dash, 1, 1)
pole = photo_grey("ACV_pole_grey", "concrete_wall_006", "#4a4d49", "#7a7d77", (.8, .95), .5); tube_m = emit("ACV_tube_light", "#8affe8", 5.0)
for y_, lit in ((38, False), (134, True)):      # left of the road seen from here = the cold open's side of the poles; every pole 40 m, the rest hidden by the trees and the mist
    px = -4.4; C.box("ACV_pole", (px, y_, 4.2), (.20, .20, 8.6), pole, .02); C.box("ACV_pole_arm", (px, y_, 8.1), (1.5, .10, .10), pole, .01); C.box("ACV_lamp_bracket", (px + .85, y_, 7.38), (1.7, .07, .07), pole, .01); C.box("ACV_lamp_fitting", (px + 1.7, y_, 7.26), (1.22, .13, .07), pole, .01)
    if lit:
        C.box("ACV_tube_light", (px + 1.7, y_, 7.20), (1.16, .06, .06), tube_m, .015); ld = bpy.data.lights.new("ACV_tube", "AREA"); ld.shape = "RECTANGLE"; ld.size = 1.16; ld.size_y = .06; ld.energy = 420; ld.color = (.42, 1.0, .90); lo = bpy.data.objects.new("ACV_tube", ld); C.col().objects.link(lo); lo.location = (px + 1.7, y_, 7.17)
# ---------------------------------------------------------------- few big trees in 2 rows, white bands on the near ones
TP = C.tree_protos(); LF = T.tidy(TP)
near = [(-6.8, 24, 0, 10.5), (7.6, 36, 2, 11.5), (-6.6, 55, 1, 12), (7.0, 88, 0, 12), (-6.6, 100, 2, 12.5), (6.6, 128, 1, 13)]
side = [(-22, 58, 4, 11), (25, 66, 1, 12), (-36, 82, 2, 12), (40, 92, 0, 13), (-52, 112, 1, 13), (58, 122, 2, 13)]
T.plant("ACV_road_trees", LF, near + side, gz, .25, .03, seed=8)
white = photo_grey("ACV_band_white", "white_plaster_02", "#d2d4cd", "#f2f3ee", (.8, .96), .4, nstr=.5)
for m_ in {o.data.materials[0] for o in bpy.data.objects if o.name.startswith(("ACV_road_trees", "ACV_foot_ACV_road_trees"))}:      # the white bands are paint on the bark, 0.75 to 1.35 m above the ground
    N, L_ = m_.node_tree.nodes, m_.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); bc = B.inputs["Base Color"]; ge = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); L_.new(ge.outputs["Position"], sp.inputs[0]); ra = N.new("ShaderNodeValToRGB"); mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0; mr.inputs["From Max"].default_value = 2; L_.new(sp.outputs["Z"], mr.inputs["Value"]); L_.new(mr.outputs[0], ra.inputs[0])
    e = ra.color_ramp; e.elements[0].position = .30; e.elements[0].color = (0, 0, 0, 1); e.elements[1].position = .315; e.elements[1].color = (.8, .8, .8, 1); k = e.elements.new(.60); k.color = (.8, .8, .8, 1); k = e.elements.new(.615); k.color = (0, 0, 0, 1)
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L_.new(ra.outputs[0], mx.inputs[0]); mx.inputs[7].default_value = (.62, .64, .60, 1)
    if bc.links: L_.new(bc.links[0].from_socket, mx.inputs[6])
    else: mx.inputs[6].default_value = bc.default_value
    L_.new(mx.outputs[2], bc)
T.plant("ACV_road_bushes", LF, [(-4.6, 22, 5, 1.3), (5.0, 33, 5, 1.6), (-5.2, 45, 5, 1.5), (4.9, 62, 5, 1.7), (12, 40, 5, 1.8), (-13, 50, 5, 1.9)], gz, .10, .04, .5, seed=9, feet=False)
# ---------------------------------------------------------------- night: the sky a little lighter than the trees, mist from the ground
CAM = (-.55, 0, 2.55); LOOK = (.55, VY, 1.75)
C.light("night", key_energy=.62, key_rot=(50, 0, 160), world_strength=.135, haze=((0, 46, 4.5), (70, 100, 11), .0048))
P.mist_cards(CAM, LOOK, ((50, .025, .16, 3.0), (82, .045, .36, 8), (100, .068, .55, 13), (140, .095, .92, 26)))
for i in range(4): bpy.data.objects[f"ACV_mist_{i}"].location.z = .60
log("recolour", RC.recolour(subjects=["ACV_ambulance"], warm=["ACV_ambulance"], warm_emit=["ACV_ambulance"], subject_sat=.2, keep=["ACV_tube", "ACV_beam_haze", "ACV_mist", "ACV_key", "ACV_sky"])); P.grey_leaves()
C.camera_move("camA", CAM, CAM, LOOK, LOOK, 52, focus=(1.15, VY, 1.2), fstop=8.0, frames=FRAMES)
bpy.context.scene.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "1", .9, log)
