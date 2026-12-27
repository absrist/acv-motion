"""CH06 S48: the tape for Nedumaran (PC, 27 Dec 2026). 472.5-480.0 "But he gives her a tape, for Nedumaran. Come back."
Until now the cassette of Chapter I on its table stood here, for the 4th time in this chapter. Now the tape lies on her folded shawl: the last thing the shot before (HUTMAT) ends on. Nobody in the picture.
Frames 1 to 24 = frames 361 to 384 of HUTMAT (the same camera, the same light): in the edit the 2 shots dissolve over these 24 frames, so the tape just appears on the shawl. Then the camera rises to it.
  blender -b --factory-startup -y --python tape_on_shawl_v1.py -- <out.blend> <still.png> <samples> <frames>        base: renders/final/CH06_S47_tumbler-box-shawl_v1.blend; the tape: chapter1/cassette_close-up_v1.blend"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); FRAMES = 228; os.environ["FB1_FRAMES"] = str(FRAMES)
sys.path[:0] = [os.path.join(VEER, p) for p in ("flashback", "chapter2", "chapter3", "chapter7", "ambulance")] + [os.path.join(os.path.dirname(os.path.dirname(VEER)), "_kit")]
import bpy, numpy as np
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index("--") + 1:]; log = lambda *a: print("[tape]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d))
bpy.ops.wm.open_mainfile(filepath=os.path.join(VEER, "renders", "final", "CH06_S47_tumbler-box-shawl_v1.blend"))
import ch03_common as Q, ch07_cam as MV
sc = bpy.context.scene; w, h = (int(q) for q in os.environ.get("FB1_RES", "1920x1080").split("x")); sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100; D = bpy.data
src = os.path.join(VEER, "chapter1", "cassette_close-up_v1.blend")
with D.libraries.load(src) as (a, b): b.objects = list(a.objects)
new = [o for o in b.objects if o]; [sc.collection.objects.link(o) for o in new]; root = next(o for o in new if o.name.startswith("Cassette")); sc.frame_set(1); bpy.context.view_layer.update()
# ---------------------------------------------------------------- it lies on her shawl, a bit into the wool
shawl = next(o for o in D.objects if o.name.startswith("ACV_sub_shawl")); bb = [shawl.matrix_world @ Vector(c) for c in shawl.bound_box]; mid = sum(bb, Vector()) / 8; top = max(c.z for c in bb); log("shawl", [round(v, 3) for v in mid], "top", round(top, 4)); dg = bpy.context.evaluated_depsgraph_get(); inv = shawl.matrix_world.inverted()
def z_at(x, y): p = inv @ Vector((x, y, top + .3)); d = (inv.to_3x3() @ Vector((0, 0, -1))).normalized(); ok, q, n, i = shawl.ray_cast(p, d); return (shawl.matrix_world @ q).z if ok else None
X, Y_, T = E("PX", ".612"), E("PY", ".128"), math.radians(E("PT", "-17")); R = Matrix.Rotation(T, 3, "Z"); F = [R @ Vector((sx * u, sy * v, 0)) for u in (.0, .025, .048) for v in (0, .016, .030) for sx in (-1, 1) for sy in (-1, 1)]; H = [(f, z_at(X + f.x, Y_ + f.y)) for f in F]; miss = [f for f, z in H if z is None]; H = [(f, z) for f, z in H if z is not None]; log("under it", len(H), "points, off the wool", len(miss), "heights", round(min(z for _, z in H), 4), round(max(z for _, z in H), 4))
M_ = np.array([[f.x, f.y, 1] for f, _ in H]); zz = np.array([z for _, z in H]); c, *_ = np.linalg.lstsq(M_, zz, rcond=None); up = Vector((-c[0], -c[1], 1)).normalized(); lift = float(np.percentile(zz - M_ @ c, 80)); q = Vector((0, 0, 1)).rotation_difference(up); root.rotation_mode = "QUATERNION"; root.rotation_quaternion = q @ Matrix.Rotation(T, 4, "Z").to_quaternion(); root.location = (X, Y_, float(c[2]) + lift - E("SINK", ".0012")); root.scale = (1, 1, 1); log("tape at", [round(v, 4) for v in root.location], "tilt", round(math.degrees(Vector((0, 0, 1)).angle(up)), 1)); bpy.context.view_layer.update()
sh = next(x for x in D.materials["ACV_cassette_shell"].node_tree.nodes if x.type == "BSDF_PRINCIPLED"); log("shell", [round(v, 3) for v in sh.inputs["Base Color"].default_value], "coat", sh.inputs["Coat Weight"].default_value)
for m, k in (("ACV_cassette_shell", E("KSHELL", ".70")), ("ACV_cassette_label", E("KLABEL", ".88"))):      # the paper and the plastic in the sun: k < 1 = darker
    b_ = next(x for x in D.materials[m].node_tree.nodes if x.type == "BSDF_PRINCIPLED"); s_ = b_.inputs["Base Color"]
    if k != 1:
        nt = D.materials[m].node_tree; mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (k, k, k, 1)
        if s_.links: nt.links.new(s_.links[0].from_socket, mx.inputs[6])
        else: mx.inputs[6].default_value = s_.default_value
        nt.links.new(mx.outputs[2], s_)
# ---------------------------------------------------------------- the light goes on where HUTMAT stops: the branch in front of the sun sways by the same sums, 360 frames later
OV, N0 = 24, 384; OFF = N0 - OV; g = D.objects["ACV_leaf_sway"]
def base(q): return np.array([1, .17 * math.sin(q * .86) + .05 * math.sin(q * 2.1 + 1), .11 * math.sin(q * .57 + .8) + .035 * math.sin(q * 1.7), math.sin(q * .71 + .4)])
fs = np.arange(1, N0 + 1); Z = np.array([base(f / 24) for f in fs]); val = []
for f in fs: sc.frame_set(int(f)); val.append([*g.location, *g.rotation_euler])
val = np.array(val); co_, res, *_ = np.linalg.lstsq(Z, val, rcond=None); err = float(np.abs(Z @ co_ - val).max()); log("the branch:", g.name, "largest difference to its own sums", round(err, 6)); assert err < .002
g.animation_data_clear()
for f in range(1, FRAMES + 1): v = base((f + OFF) / 24) @ co_; g.location, g.rotation_euler = v[:3], v[3:]; g.keyframe_insert("location", frame=f); g.keyframe_insert("rotation_euler", frame=f)
# ---------------------------------------------------------------- a thin cloud: while the camera rises the light on the wool goes down; the tape keeps its sun (light linking), so it is the brightest thing
SS = lambda x: float(np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))); DIM = E("DIM", ".42"); only, all_but = D.collections.new("ACV_only_the_tape"), D.collections.new("ACV_not_the_tape")
for o in new:
    if o is not root: only.objects.link(o); all_but.objects.link(o)
for q in all_but.collection_objects: q.light_linking.link_state = "EXCLUDE"
for l in [o for o in D.objects if o.type == "LIGHT" and not o.hide_render and o.data.energy > 0]:
    e0 = l.data.energy; l.data.animation_data_clear()
    if l.data.type == "SUN": t_ = D.objects.new(l.name + "_tape", l.data.copy()); sc.collection.objects.link(t_); t_.matrix_world = l.matrix_world.copy(); t_.data.energy = e0 * E("TSUN", "1.0"); t_.light_linking.receiver_collection = only; l.light_linking.receiver_collection = all_but
    for f in range(1, FRAMES + 1): l.data.energy = e0 * (1 + (DIM - 1) * SS((f - 26) / 90)); l.data.keyframe_insert("energy", frame=f)
    log("light", l.name, l.data.type, round(e0, 2))
# ---------------------------------------------------------------- camera: the end of HUTMAT, then up and over to the tape
old = sc.camera; same = []
for f in range(OFF + 1, N0 + 1):      # its focus sits on a small helper object
    sc.frame_set(f); p_, q_, fo = old.matrix_world.translation.copy(), old.matrix_world.to_quaternion(), old.data.dof.focus_object; same.append((p_, q_, (fo.matrix_world.translation - p_).dot(q_ @ Vector((0, 0, -1))) if fo else old.data.dof.focus_distance, old.data.lens))
P = lambda s: tuple(float(v) for v in os.environ[s].split(",")) if s in os.environ else None
p0, q0, d0, l0 = same[-1]; fw = q0 @ Vector((0, 0, -1)); tp = tuple(root.location); c1 = P("C1") or (.592, -.110, top + .235); a1 = P("L1") or (tp[0] + .012, tp[1] + .010, tp[2]); fst = E("FST", "4.0"); log("HUTMAT ends at", [round(v, 3) for v in p0], "focus", round(d0, 3), "lens", round(l0, 1), "f", round(old.data.dof.aperture_fstop, 1)); f_old = old.data.dof.aperture_fstop
cam = MV.path(FRAMES, [(0, tuple(p0), tuple(p0 + fw * d0), tuple(p0 + fw * d0), 0, l0), (.5, tuple(p0.lerp(Vector(c1), .46) + Vector((0, 0, E("UP", ".020")))), tuple((p0 + fw * d0).lerp(Vector(a1), .62)), tp, 0, l0), (1, c1, a1, tp, 0, E("LENS", str(l0)))], l0, fst, .22, clip=.01, f0=OV, hold=0, even=E("EVEN", ".9")); cd = cam.data
for f, (p, q, d, l) in enumerate(same, 1): cam.location, cam.rotation_quaternion, cd.dof.focus_distance, cd.lens = p, (q if q.dot(cam.rotation_quaternion) >= 0 else -q), d, l; cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f); cd.dof.keyframe_insert("focus_distance", frame=f); cd.keyframe_insert("lens", frame=f)
for f in range(1, FRAMES + 1): u = min(1, max(0, (f - OV) / 90)); u = u * u * (3 - 2 * u); cd.dof.aperture_fstop = f_old + (fst - f_old) * u; cd.dof.keyframe_insert("aperture_fstop", frame=f)
if old and old is not cam: D.objects.remove(old, do_unlink=True)
sc.frame_start, sc.frame_end = 1, FRAMES; sc.frame_set(1); sc.view_settings.exposure += E("EXP", "0")
smp = int(A[2]) if len(A) > 2 else 48; fr = [int(q) for q in (A[3] if len(A) > 3 else "1").split(",")]; sc.cycles.samples = smp; sc.render.use_motion_blur = False
bpy.ops.wm.save_as_mainfile(filepath=A[0], relative_remap=True); log("saved", A[0])
try:
    p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in p.devices]; sc.cycles.device = "GPU"
except Exception as e: log("GPU?", e)
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"; sc.render.use_persistent_data = True
for f in fr: sc.frame_set(f); sc.render.filepath = A[1][:-4] + f"_{f}.png"; bpy.ops.render.render(write_still=True); log("still", f)
