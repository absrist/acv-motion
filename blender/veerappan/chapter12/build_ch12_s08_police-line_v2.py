"""v2 (27 Dec, 16:30): the truck is turned. User, 15:14: "I dont think the truck was completely blocking on the road ... I think the truck was facing away from the ambulance nose". It stands at the road's edge in the van's own lane, ahead of it, its back to the van (India Today's drawing of Nov 2004; The Hindu: a lorry parked by the road, policemen hidden in it). For us: on the right, its nose towards us. The men are mirrored with it.
CH12, S06 to S08 with people (PC, 27 Dec 2026). User: "even his last ambulance scene, where he is shot, we can show some cops, shooting at the ambulance, without showing their faces".
The road of build_ch12_c-g_road_v1.py (SHOT=C), seen from behind the police: dark backs, caps, rifles; the van small in the middle of the road.
  SHOT=WAIT   10.40 PM: the van's 2 lights have stopped, the men wait
  SHOT=FIRE   10.50 PM: the lights are out, 1 or 2 rifles flash (FL = which men fire, for example "1,4")
Fair to both stories: what everybody agrees on is that the police shot at the van. No flash from the van: who fired first stays in the voice. Nobody is hit in the picture, no body, no blood, no badge, no face.
  SHOT=FIRE blender -b <road_c.blend> -y --python build_ch12_s08_police-line_v2.py -- <out.blend> <still.png> <samples> [w h]"""
import bpy, os, sys, math, random
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(HERE); sys.path[:0] = [os.path.join(V, "figures"), os.path.join(V, "flashback"), os.path.join(V, "chapter2"), os.path.join(V, "chapter6")]
import people3d as PP, pose3d as PO
A = sys.argv[sys.argv.index("--") + 1:]; OUTB, STILL, SMP = A[0], A[1], int(A[2]); RES = (int(A[3]), int(A[4])) if len(A) > 4 else (960, 540); E = lambda k, d: float(os.environ.get(k, d)); SHOT = os.environ.get("SHOT", "FIRE"); sc = bpy.context.scene; log = lambda *a: print("[line]", *a, flush=True)
# ---------------------------------------------------------------- the van stands still, nearer than in S06
sc.frame_set(700); van = next(o for o in bpy.data.objects if o.animation_data and o.name.startswith("ACV_ambulance") and o.parent is None); vs = [van] + list(van.children_recursive); keep = {o: o.data.energy for o in vs if o.type == "LIGHT"}; ems = {}
for o in vs:
    if o.type == "MESH":
        for sl in o.material_slots:
            if sl.material and sl.material.node_tree:
                for n in sl.material.node_tree.nodes:
                    if n.type == "EMISSION": ems[n] = (n.inputs[1].default_value, sl.material.node_tree)
for o in vs: o.animation_data_clear(); o.hide_render = False
for o, e in keep.items(): o.data.animation_data_clear(); o.data.energy = e * (E("HEAD", ".24") if SHOT == "WAIT" else 0); o.data.spot_size *= E("SPOT", ".72") if o.data.type == "SPOT" else 1
for n, (e, nt) in ems.items(): nt.animation_data_clear(); n.inputs[1].default_value = e * (1 if SHOT == "WAIT" else 0)
van.location = (1.15, E("VY", "17"), 0); van.rotation_euler.z = math.radians(-90 + E("VROT", "4")); log("van at", tuple(van.location), "lights", len(keep), "lenses", len(ems))
lo = bpy.data.objects["ACV_lorry"]; lo.location = (E("LOX", "3.35"), E("LOY", "2.5"), -.04); lo.rotation_euler = (math.radians(-1.6), 0, math.radians(-90))      # v2: back to the van, nose to us; its outer wheels stand on the lower edge of the field, so it leans a little
# ---------------------------------------------------------------- the men. x, y, turn, pose, height. The aim is the van
fld = bpy.data.objects.get("ACV_fields"); dg = bpy.context.evaluated_depsgraph_get()
def gz(x, y):
    if abs(x) < 2.55: return 0.0
    ok, p, _, _ = fld.ray_cast(fld.matrix_world.inverted() @ Vector((x, y, 5)), Vector((0, 0, -1))); return (fld.matrix_world @ p).z if ok else 0.0
MEN = [(1.40, -3.6, "stand_aim", 1.74), (.46, -4.55, "kneel_aim", 1.70), (-3.10, -3.3, "kneel_aim", 1.72), (-3.50, -5.1, "stand_aim", 1.73), (-4.75, 1.3, "stand_aim", 1.70)]; MEN = MEN[:int(E("N", "6"))]
col = bpy.data.collections.new("ACV_police"); sc.collection.children.link(col); cops = []; rn = random.Random(5)
for i, (x, y, how, h) in enumerate(MEN):
    if SHOT == "WAIT" and i not in (1, 2): how = "ready"
    f = PO.cop(f"ACV_cop_{i}", how, h, coll=col); a = math.atan2(-(van.location.x - x), van.location.y - 1 - y); f.location = (x, y, gz(x, y) - .012); f.rotation_euler.z = a + (rn.uniform(-.05, .05) if how != "ready" else rn.uniform(-.2, .2)); cops.append(f)
# ---------------------------------------------------------------- a rifle that fires: a small star, its light, a soft glow without a rim
# the user, 27 Dec 13:09: "Let the gun muzzle flashes match the same color as Veerappan's color. basically red."
CORE, LIGHT, HALO = {"red": ((1.0, .130, .040), (1.0, .052, .040), (1.0, .052, .040)), "amber": ((1.0, .80, .50), (1.0, .74, .42), (1.0, .62, .28))}[os.environ.get("FCOL", "red")]
def flash(f, k=1.0):
    bpy.context.view_layer.update(); p = f.matrix_world @ Vector(f["muzzle"]); d = (f.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized(); cam = sc.camera.matrix_world.translation
    l = bpy.data.lights.new("ACV_flash", "POINT"); l.energy = E("FLASH", "95") * k; l.color = LIGHT; l.shadow_soft_size = .07; o = bpy.data.objects.new("ACV_flash", l); col.objects.link(o); o.location = p + d * .30; o.visible_camera = False
    m = bpy.data.materials.new("ACV_flash_star"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); e = N.new("ShaderNodeEmission"); e.inputs[0].default_value = (*CORE, 1); e.inputs[1].default_value = E("STAR", "3.5") * k; q = N.new("ShaderNodeOutputMaterial"); L.new(e.outputs[0], q.inputs[0])
    if os.environ.get("FCOL", "red") == "red":      # hot only right at the muzzle, his red at the tips. AgX turns a bright red pink, so the outer part stays weak
        ge = N.new("ShaderNodeNewGeometry"); ds = N.new("ShaderNodeVectorMath"); ds.operation = "DISTANCE"; ds.inputs[1].default_value = tuple(p); L.new(ge.outputs["Position"], ds.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs[1].default_value = .02; mr.inputs[2].default_value = .17; L.new(ds.outputs["Value"], mr.inputs[0]); cr = N.new("ShaderNodeMix"); cr.data_type = "RGBA"; cr.inputs[6].default_value = (1.0, .34, .12, 1); cr.inputs[7].default_value = (1.0, .035, .010, 1); L.new(mr.outputs[0], cr.inputs[0]); L.new(cr.outputs[2], e.inputs[0]); st = N.new("ShaderNodeMapRange"); st.inputs[1].default_value = 0; st.inputs[2].default_value = 1; st.inputs[3].default_value = E("STAR", "3.5") * k; st.inputs[4].default_value = .55 * k; L.new(mr.outputs[0], st.inputs[0]); L.new(st.outputs[0], e.inputs[1])
    r = random.Random(int(p.x * 1000)); vs_, fs = [], []
    side = d.cross(Vector((0, 0, 1))).normalized(); up = side.cross(d).normalized()
    n_ = r.choice((4, 5)); w0 = r.uniform(0, 6)
    for j in range(n_ + 1):      # 1 long tongue forward, a few uneven ones to the sides
        if j == 0: t, ln, w = d, .42, .045
        else: ang = w0 + j / n_ * 6.2832 + r.uniform(-.45, .45); t = (d * r.uniform(.6, 1.3) + side * math.cos(ang) + up * math.sin(ang)).normalized(); ln, w = r.uniform(.05, .17), r.uniform(.014, .026)
        s1 = t.cross(up if abs(t.dot(up)) < .8 else side).normalized() * w; s2 = t.cross(s1).normalized() * w; b = len(vs_); vs_ += [p - t * .02, p + t * ln * .3 + s1, p + t * ln * .3 + s2, p + t * ln * .3 - s1, p + t * ln * .3 - s2, p + t * ln]; fs += [(b, b + 1 + i, b + 1 + (i + 1) % 4) for i in range(4)] + [(b + 5, b + 1 + (i + 1) % 4, b + 1 + i) for i in range(4)]
    me = bpy.data.meshes.new("ACV_flash_star"); me.from_pydata([tuple(v) for v in vs_], [], fs); me.materials.append(m); o = bpy.data.objects.new("ACV_flash_star", me); col.objects.link(o); o.visible_diffuse = o.visible_shadow = o.visible_glossy = False
    m = bpy.data.materials.new("ACV_flash_glow"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); tc = N.new("ShaderNodeTexCoord"); ln_ = N.new("ShaderNodeVectorMath"); ln_.operation = "LENGTH"; L.new(tc.outputs["Object"], ln_.inputs[0]); a_ = E("GLOWA", ".045"); s_ = N.new("ShaderNodeMath"); s_.inputs[1].default_value = a_; L.new(ln_.outputs["Value"], s_.inputs[0]); inv = N.new("ShaderNodeMath"); inv.operation = "DIVIDE"; inv.inputs[0].default_value = a_; L.new(s_.outputs[0], inv.inputs[1]); pw = N.new("ShaderNodeMath"); pw.operation = "SUBTRACT"; pw.use_clamp = True; pw.inputs[1].default_value = a_ / (1 + a_); L.new(inv.outputs[0], pw.inputs[0]); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = E("GLOW", ".60") * k; ge = N.new("ShaderNodeNewGeometry"); sz = N.new("ShaderNodeSeparateXYZ"); L.new(ge.outputs["Position"], sz.inputs[0]); fz = N.new("ShaderNodeMapRange"); fz.interpolation_type = "SMOOTHSTEP"; fz.inputs[1].default_value = -.05; fz.inputs[2].default_value = .85; L.new(sz.outputs[2], fz.inputs[0]); mf = N.new("ShaderNodeMath"); mf.operation = "MULTIPLY"; L.new(pw.outputs[0], mf.inputs[0]); L.new(fz.outputs[0], mf.inputs[1]); L.new(mf.outputs[0], mu.inputs[0]); e = N.new("ShaderNodeEmission"); e.inputs[0].default_value = (*HALO, 1); L.new(mu.outputs[0], e.inputs[1]); tr = N.new("ShaderNodeBsdfTransparent"); ad = N.new("ShaderNodeAddShader"); L.new(e.outputs[0], ad.inputs[0]); L.new(tr.outputs[0], ad.inputs[1]); q = N.new("ShaderNodeOutputMaterial"); L.new(ad.outputs[0], q.inputs[0])
    R = E("GLOWR", "2.6"); n = 48; me = bpy.data.meshes.new("ACV_flash_glow"); me.from_pydata([(math.cos(6.2832 * i / n), math.sin(6.2832 * i / n), 0) for i in range(n)], [], [tuple(range(n))]); me.materials.append(m); o = bpy.data.objects.new("ACV_flash_glow", me); col.objects.link(o); o.location = p + d * .1; o.rotation_euler = (cam - o.location).to_track_quat("Z", "Y").to_euler(); o.scale = (R,) * 3; o.visible_diffuse = o.visible_shadow = o.visible_glossy = o.visible_volume_scatter = False
# ---------------------------------------------------------------- the camera: behind them, at a man's height
cam = sc.camera; cam.animation_data_clear(); [c.driver_remove("location") for c in ()]
for c in list(cam.constraints): cam.constraints.remove(c)
cam.parent = None; cam.location = (E("CX", "-1.0"), E("CY", "-13.4"), E("CZ", "2.10")); look = Vector((E("LX", ".55"), 17, E("LZ", "1.30"))); cam.rotation_euler = (look - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = E("LENS", "45"); cam.data.animation_data_clear(); cam.data.dof.use_dof = True; cam.data.dof.focus_object = None; cam.data.dof.focus_distance = E("FOC", "10"); cam.data.dof.aperture_fstop = E("FST", "5.6"); cam.data.clip_start = .05
for o in bpy.data.objects:      # the mist cards were made for the old camera
    if o.name.startswith("ACV_mist_"): o.visible_shadow = False
if SHOT == "FIRE":
    for s in os.environ.get("FL", "1,3").split(","): i, k = (s.split(":") + ["1"])[:2]; flash(cops[int(i)], float(k))
if SHOT == "FIRE":      # the sky almost out: only the flashes show the men
    k = E("DIM", ".34")
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.name.startswith(("ACV_key", "ACV_tube")): o.data.energy *= k
    for n in sc.world.node_tree.nodes:
        if n.type == "BACKGROUND": n.inputs[1].default_value *= k
sc.view_settings.exposure = E("EXP", str(sc.view_settings.exposure)); log("exposure", sc.view_settings.exposure); sc.render.engine = "CYCLES"; sc.cycles.samples = SMP; sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.resolution_percentage = 100; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", True) for d in p.devices]; sc.cycles.device = "GPU"; sc.cycles.use_denoising = True; sc.render.filepath = STILL; sc.render.image_settings.file_format = "PNG"
bpy.ops.wm.save_as_mainfile(filepath=OUTB, compress=True); bpy.ops.render.render(write_still=True); log("RENDERED", STILL)
