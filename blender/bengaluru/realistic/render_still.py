"""Light, haze, camera and render for a realistic Bengaluru scene (Ulsoor first). Mac, 2 Jan 2027.

  blender -b <scene.blend> --python render_still.py -- <out.png> <look: dawn|night> [samples] [scale%] [x y height heading pitch lens]

Haze is part of every material (height fog worked out per ray, coloured by the same sky), so it costs nothing, has no noise and shows
in reflections too. Env: UL_EXP exposure, UL_FOG thickness factor, UL_SAVE=1 keeps <out>.blend, UL_MIST=0 no mist sheets, UL_CPU=4 = 4 processor cores, no graphics card. UL_DEVICE=OPTIX on the PC (default METAL).
"""
import bpy, math, os, sys
import numpy as np
argv = sys.argv[sys.argv.index("--") + 1:]; OUT = os.path.abspath(argv[0]); LOOK = argv[1]; SPP = int(argv[2]) if len(argv) > 2 else 96; PCT = int(argv[3]) if len(argv) > 3 else 100
CX, CY, CH, HEAD, PITCH, LENS = [float(v) for v in argv[4:10]] if len(argv) > 9 else (-560, 110, 74, 120, 6, 28)
E = os.environ.get; sc = bpy.context.scene; LVL = sc.get("ul_lvl", 1.0); NIGHT = LOOK == "night"; HARD = LOOK == "hard"      # hard = the film's downside: a bright, cool, hazy late morning
_SK = next((d for d in (os.path.expanduser("~/ACViO/Assets/_Channel Assets/Library/06 3D/HDRI skies (Poly Haven, CC0)/"), "S:/ACViO/Assets/_Channel Assets/Library/06 3D/HDRI skies (Poly Haven, CC0)/") if os.path.isdir(d)), ""); import glob; SKY = sorted(glob.glob(_SK + ("overcast_soil_puresky*" if HARD or NIGHT else "kloppenheim_06_puresky*") + ".hdr"))[-1]
SUN_AZ, SUN_EL = float(E("UL_SUNAZ", "128" if HARD else "113")), float(E("UL_SUNEL", "34" if HARD else "4.5"))        # Bengaluru, early January, about 20 minutes after sunrise
# ---- sky: find the sun in the picture, turn it to its real bearing; a tiny soft copy gives the haze its colour ----
im = bpy.data.images.load(SKY); W, H = im.size; a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(H, W, 4)[:, :, :3]; lum = a.sum(2); _, jx = np.unravel_index(lum.argmax(), lum.shape); ang = (jx / W - .5) * 2 * math.pi
# Blender: u = .5 - atan2(y, x) / 2pi for a direction (x, y): turn the picture so that its sun stands at SUN_AZ
dx, dy = math.cos(-ang), math.sin(-ang); az_img = math.degrees(math.atan2(dx, dy)) % 360; ROT = math.radians(SUN_AZ - az_img); print("sky sun u", round(jx / W, 3), "bearing in picture", round(az_img), "turn", round(math.degrees(ROT)), flush=True)
w = bpy.data.worlds.new("UL_world"); sc.world = w; nt = w.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
def env(nt, img, vec=None):
    N, L = nt.nodes.new, nt.links.new; m = N("ShaderNodeMapping"); m.vector_type = "POINT"; m.inputs["Rotation"].default_value = (0, 0, ROT); e = N("ShaderNodeTexEnvironment"); e.image = img; L(vec or N("ShaderNodeTexCoord").outputs["Generated"], m.inputs[0]); L(m.outputs[0], e.inputs[0]); return e.outputs[0]
bg, wo = N("ShaderNodeBackground"), N("ShaderNodeOutputWorld"); gain = N("ShaderNodeMix"); gain.data_type = "RGBA"; gain.blend_type = "MULTIPLY"; gain.inputs[0].default_value = 1; SKYTINT = (.97, 1.0, 1.04, 1) if HARD else (1.06, .96, .92, 1) if not NIGHT else (.30, .42, .75, 1); SKYK = float(E("UL_SKY", "0.62" if not NIGHT else "0.065")); gain.inputs[7].default_value = SKYTINT; L(env(nt, im), gain.inputs[6])
# thin the picture's hot core so the sun itself comes from the lamp
cl = N("ShaderNodeMix"); cl.data_type = "RGBA"; cl.blend_type = "DARKEN"; cl.inputs[0].default_value = 1; CK = float(E("UL_CORE", "40")); cl.inputs[7].default_value = (CK, CK * .82, CK * .62, 1); L(gain.outputs[2], cl.inputs[6]); HZMIX = N("ShaderNodeMix"); HZMIX.data_type = "RGBA"; L(cl.outputs[2], HZMIX.inputs[6]); L(HZMIX.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = SKYK; L(bg.outputs[0], wo.inputs[0])
# haze colour: the band of sky just over the horizon, blurred wide
band = a[H // 2 + int(H * .012): H // 2 + int(H * .07)].mean(0); band = np.minimum(band, [3.6, 2.3, 1.35]); bw = 64; band = band[: W // bw * bw].reshape(bw, -1, 3).mean(1); kk = np.exp(-np.linspace(-2, 2, 9) ** 2); kk /= kk.sum(); band = np.stack([np.convolve(np.r_[band[-4:, c], band[:, c], band[:4, c]], kk, "valid") for c in range(3)], 1)
hz = bpy.data.images.new("UL_haze", bw, 32, float_buffer=True, is_data=True); q = np.ones((32, bw, 4), np.float32); q[:, :, :3] = band[None] * np.array(SKYTINT[:3]) + (np.array([float(v) for v in E("UL_GLOW", ".42,.28,.19").split(",")]) if NIGHT else 0);      # at night the city lights the haze a little
hz.pixels.foreach_set(q.ravel()); hz.pack()
# the sky melts into the same haze at the horizon (so no hard line where the city ends)
tcw = N("ShaderNodeTexCoord"); sw, cw, me_ = N("ShaderNodeSeparateXYZ"), N("ShaderNodeCombineXYZ"), N("ShaderNodeMath"); L(tcw.outputs["Generated"], sw.inputs[0]); L(sw.outputs[0], cw.inputs[0]); L(sw.outputs[1], cw.inputs[1]); L(env(nt, hz, cw.outputs[0]), HZMIX.inputs[7]); m1 = N("ShaderNodeMath"); m1.operation = "MULTIPLY"; m1.inputs[1].default_value = -float(E("UL_HZFALL", "24")); mx0 = N("ShaderNodeMath"); mx0.operation = "MAXIMUM"; mx0.inputs[1].default_value = 0; L(sw.outputs[2], mx0.inputs[0]); L(mx0.outputs[0], m1.inputs[0]); me_.operation = "EXPONENT"; L(m1.outputs[0], me_.inputs[0]); L(me_.outputs[0], HZMIX.inputs[0])
# ---- the haze group, put in front of every material's output ----
F = float(E("UL_FOG", ".5")); RHO, HS, RHO2 = .0016 * F, 26.0, .000115 * F
g = bpy.data.node_groups.new("UL_fog", "ShaderNodeTree"); g.interface.new_socket("S", in_out="INPUT", socket_type="NodeSocketShader"); g.interface.new_socket("S", in_out="OUTPUT", socket_type="NodeSocketShader"); N, L = g.nodes.new, g.links.new
def mth(op, a_, b_=0.0, clamp=False):
    x = N("ShaderNodeMath"); x.operation = op; x.use_clamp = clamp
    for i, v in enumerate((a_, b_)): L(v, x.inputs[i]) if hasattr(v, "node") else setattr(x.inputs[i], "default_value", v)
    return x.outputs[0]
gi, go = N("NodeGroupInput"), N("NodeGroupOutput"); lp, ge = N("ShaderNodeLightPath"), N("ShaderNodeNewGeometry"); inc = N("ShaderNodeVectorMath"); inc.operation = "SCALE"; inc.inputs["Scale"].default_value = -1; L(ge.outputs["Incoming"], inc.inputs[0]); sp, sd = N("ShaderNodeSeparateXYZ"), N("ShaderNodeSeparateXYZ"); L(ge.outputs["Position"], sp.inputs[0]); L(inc.outputs[0], sd.inputs[0]); R = lp.outputs["Ray Length"]; zp = mth("SUBTRACT", sp.outputs[2], LVL); dz = mth("MULTIPLY", sd.outputs[2], R); zc = mth("SUBTRACT", zp, dz)
ex = lambda z_: mth("EXPONENT", mth("DIVIDE", mth("MULTIPLY", mth("MAXIMUM", z_, -5.0), -1.0), HS)); adz = mth("MAXIMUM", mth("ABSOLUTE", dz), .5); dens = mth("DIVIDE", mth("MULTIPLY", mth("ABSOLUTE", mth("SUBTRACT", ex(zp), ex(zc))), HS), adz); flat = mth("LESS_THAN", mth("ABSOLUTE", dz), .6); dens = mth("ADD", mth("MULTIPLY", dens, mth("SUBTRACT", 1.0, flat)), mth("MULTIPLY", ex(zp), flat))
tau = mth("MULTIPLY", R, mth("ADD", mth("MULTIPLY", dens, RHO), RHO2)); fac = mth("SUBTRACT", 1.0, mth("EXPONENT", mth("MULTIPLY", tau, -1.0))); see = mth("MAXIMUM", lp.outputs["Is Camera Ray"], lp.outputs["Is Glossy Ray"]); fac = mth("MULTIPLY", fac, see)
fv = N("ShaderNodeCombineXYZ"); L(sd.outputs[0], fv.inputs[0]); L(sd.outputs[1], fv.inputs[1]); fv.inputs[2].default_value = 0; em = N("ShaderNodeEmission"); L(env(g, hz, fv.outputs[0]), em.inputs[0]); em.inputs[1].default_value = SKYK * float(E("UL_HAZEK", "1.0")); mx = N("ShaderNodeMixShader"); L(fac, mx.inputs[0]); L(gi.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], go.inputs[0])
def add_fog(m):
    t = m.node_tree
    for o_ in [n for n in t.nodes if n.bl_idname == "ShaderNodeOutputMaterial"]:
        if o_.inputs[0].links: s_ = o_.inputs[0].links[0].from_socket; x = t.nodes.new("ShaderNodeGroup"); x.node_tree = g; t.links.new(s_, x.inputs[0]); t.links.new(x.outputs[0], o_.inputs[0])
# ---- thin mist lying on the water, torn by noise; sheets a metre apart ----
if E("UL_MIST", "1") == "1" and "UL_water" in bpy.data.objects:
    wat = bpy.data.objects["UL_water"]; co = [v.co[:] for v in wat.data.vertices]; x0, x1 = min(c[0] for c in co), max(c[0] for c in co); y0, y1 = min(c[1] for c in co), max(c[1] for c in co); cs = bpy.context.scene.collection
    for i in range(8):
        z = LVL + .8 + i * 1.15; me = bpy.data.meshes.new("mist"); me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)]); ob = bpy.data.objects.new(f"UL_mist_{i}", me); cs.objects.link(ob); ob.visible_shadow = False; ob.visible_diffuse = False; m = bpy.data.materials.new(f"UL_mist_{i}"); me.materials.append(m); t = m.node_tree; t.nodes.clear(); N, L = t.nodes.new, t.links.new
        geo, mp, n1, r1, n2 = N("ShaderNodeNewGeometry"), N("ShaderNodeMapping"), N("ShaderNodeTexNoise"), N("ShaderNodeMapRange"), N("ShaderNodeTexNoise"); mp.inputs["Scale"].default_value = (.0085, .005, .0); mp.inputs["Location"].default_value = (i * .05, 0, i * .13); L(geo.outputs["Position"], mp.inputs[0]); L(mp.outputs[0], n1.inputs["Vector"]); n1.inputs["Scale"].default_value = 1; n1.inputs["Detail"].default_value = 7; n1.inputs["Roughness"].default_value = .58; n1.inputs["Distortion"].default_value = .6; L(n1.outputs[0], r1.inputs[0]); r1.interpolation_type = "SMOOTHERSTEP"; r1.inputs[1].default_value = .44 + i * .012; r1.inputs[2].default_value = .78; r1.inputs[4].default_value = float(E("UL_MISTK", ".07")) * (1 - i / 11)
        L(t.nodes.new("ShaderNodeLightPath").outputs["Is Camera Ray"], (mm := N("ShaderNodeMath")).inputs[1]); mm.operation = "MULTIPLY"; L(r1.outputs[0], mm.inputs[0]); tr, e2, mxs, o_ = N("ShaderNodeBsdfTransparent"), N("ShaderNodeEmission"), N("ShaderNodeMixShader"), N("ShaderNodeOutputMaterial"); iv, sv, cv = N("ShaderNodeVectorMath"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeCombineXYZ"); iv.operation = "SCALE"; iv.inputs["Scale"].default_value = -1; L(geo.outputs["Incoming"], iv.inputs[0]); L(iv.outputs[0], sv.inputs[0]); L(sv.outputs[0], cv.inputs[0]); L(sv.outputs[1], cv.inputs[1]); L(env(t, hz, cv.outputs[0]), e2.inputs[0]); e2.inputs[1].default_value = SKYK * 1.08; L(mm.outputs[0], mxs.inputs[0]); L(tr.outputs[0], mxs.inputs[1]); L(e2.outputs[0], mxs.inputs[2]); L(mxs.outputs[0], o_.inputs[0])
if NIGHT: exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "night_block.py")).read())
if E("UL_BLOCK"): exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), E("UL_BLOCK"))).read())      # things only one shot needs, e.g. gauge_block.py for 8.1
for m in list(bpy.data.materials):
    if m.users and not m.name.startswith("UL_mist"): add_fog(m)
# ---- a few egrets crossing the water in front of the light (Ulsoor has them every morning) ----
if not NIGHT and E("UL_BIRDS", "0") == "1":
    rg = np.random.default_rng(5); V, Fb = [], []; bx, by, bz = [float(k) for k in E("UL_FLOCK", "-455,48,50").split(",")]
    for i in range(9):
        a_ = math.radians(rg.normal(28, 7)); f_ = np.array([math.sin(a_), math.cos(a_), 0]); s_ = np.array([f_[1], -f_[0], 0]); up = np.array([0, 0, 1.0]); c_ = np.array([bx, by, bz]) + f_ * (4 - abs(i - 4)) * 2.6 + s_ * (i - 4) * 2.3 + (f_ + s_) * rg.normal(0, .8) + up * rg.normal(0, .5); w_ = rg.uniform(-.12, .42); d_ = rg.uniform(-.25, .1); o_ = len(V)
        V += [c_ + f_ * .48, c_ - f_ * .5, c_ + s_ * .28 + up * w_ * .6 + f_ * .12, c_ + s_ * .62 + up * (w_ + d_) - f_ * .12, c_ - s_ * .28 + up * w_ * .6 + f_ * .12, c_ - s_ * .62 + up * (w_ + d_) - f_ * .12, c_ + up * .09, c_ - up * .09]
        Fb += [(o_, o_ + 2, o_ + 6), (o_ + 6, o_ + 2, o_ + 1), (o_ + 2, o_ + 3, o_ + 1), (o_, o_ + 6, o_ + 4), (o_ + 6, o_ + 1, o_ + 4), (o_ + 4, o_ + 1, o_ + 5), (o_, o_ + 7, o_ + 2), (o_, o_ + 4, o_ + 7), (o_ + 7, o_ + 1, o_ + 2), (o_ + 7, o_ + 4, o_ + 1)]
    me = bpy.data.meshes.new("UL_egrets"); me.from_pydata([tuple(v_) for v_ in V], [], Fb); ob = bpy.data.objects.new("UL_egrets", me); sc.collection.objects.link(ob); m = bpy.data.materials.new("UL_egret"); p_ = m.node_tree.nodes["Principled BSDF"]; p_.inputs["Base Color"].default_value = (.86, .84, .78, 1); p_.inputs["Roughness"].default_value = .7; me.materials.append(m); add_fog(m)
# ---- sun ----
sd_ = bpy.data.lights.new("UL_sun", "SUN"); so = bpy.data.objects.new("UL_sun", sd_); sc.collection.objects.link(so); so.rotation_euler = (math.radians(90 - SUN_EL), 0, math.radians(180 - SUN_AZ)); sd_.angle = math.radians(float(E("UL_SUNSIZE", "1.2"))); so.visible_glossy = E("UL_GLINT", "0") == "1"
if NIGHT: so.rotation_euler = (math.radians(50), 0, math.radians(20)); sd_.energy = .012; sd_.color = (.6, .75, 1)
else: sd_.energy = float(E("UL_SUN", "3.2" if HARD else "14")); sd_.color = (1, .93, .84) if HARD else (1, .56, .27)
for m in bpy.data.materials:
    if m.users:
        for n in m.node_tree.nodes:
            if n.name == "UL_LIT": n.outputs[0].default_value = float(E("UL_LITK", ".8")) if NIGHT else .05
            if n.name == "UL_WINPOW": n.outputs[0].default_value = float(E("UL_WINK", "1.7")) if NIGHT else .35
# the sun's path on the water: longer and broken up when the breeze is stronger
for n in (bpy.data.materials["UL_water"].node_tree.nodes if "UL_water" in bpy.data.materials else []):
    if n.bl_idname == "ShaderNodeBump": n.inputs["Distance"].default_value = float(E("UL_RIPPLE", "1.3" if NIGHT else ".9"))
# ---- camera, render ----
cd = bpy.data.cameras.new("UL_cam"); co = bpy.data.objects.new("UL_cam", cd); sc.collection.objects.link(co); sc.camera = co; cd.lens = LENS; cd.clip_start = 1; cd.clip_end = 60000; cd.shift_y = float(E("UL_SHIFTY", "0")); co.location = (CX, CY, LVL + CH); co.rotation_euler = (math.radians(90 - PITCH), 0, math.radians(-HEAD))
r = sc.render; r.engine = "CYCLES"; c = sc.cycles; pf = bpy.context.preferences.addons["cycles"].preferences; DEV_ = E("UL_DEVICE", "METAL"); pf.compute_device_type = DEV_; pf.get_devices(); [setattr(d, "use", d.type == DEV_) for d in pf.devices]; c.device = "GPU"; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = .015; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_use_gpu = True; c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 3; c.transparent_max_bounces = 24; c.sample_clamp_indirect = 6; c.caustics_reflective = False; c.caustics_refractive = False; r.use_persistent_data = True
if E("UL_CPU"): c.device = "CPU"; c.denoising_use_gpu = False; r.threads_mode = "FIXED"; r.threads = int(E("UL_CPU"))      # a small look on N processor cores while another job has the graphics card
r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, PCT; r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "16" if PCT == 100 else "8"; r.filepath = OUT; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = E("UL_AGX", "AgX - Medium High Contrast" if NIGHT else "AgX - High Contrast"); sc.view_settings.exposure = float(E("UL_EXP", "1.3" if NIGHT else "0"))
if E("UL_SAVE") == "1": bpy.ops.wm.save_as_mainfile(filepath=OUT[:-4] + ".blend", compress=True)
VIEWS = E("UL_VIEWS")          # several test views in one run: "a:x,y,h,heading,pitch,lens;b:..." -> <out>_a.png, <out>_b.png
for v in (VIEWS.split(";") if VIEWS else [None]):
    if v:
        n_, q_ = v.split(":"); x_, y_, h_, hd, pt, ln = [float(k) for k in q_.split(",")]; co.location = (x_, y_, LVL + h_); co.rotation_euler = (math.radians(90 - pt), 0, math.radians(-hd)); cd.lens = ln; r.filepath = OUT[:-4] + "_" + n_ + ".png"
    if E("UL_TRACK"):      # a line on the ground as screen points for the overlay: [x, y, visible] per point -> <out>_track.json
        import json; from bpy_extras.object_utils import world_to_camera_view as w2c; from mathutils import Vector; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); T_ = []
        for q_ in np.load(E("UL_TRACK")):
            hit, loc, *_ = sc.ray_cast(dg, Vector((q_[0], q_[1], q_[2] + 3)), (co.location - Vector(q_) - Vector((0, 0, 3))).normalized()); u_ = w2c(sc, co, Vector(q_)); T_.append([round(u_.x * 1920, 1), round((1 - u_.y) * 1080, 1), int(u_.z > 0 and not hit)])
        json.dump(T_, open(r.filepath[:-4] + "_track.json", "w"))
    bpy.ops.render.render(write_still=True)
