"""The film's last picture, Ending S13, version 2 (PC, 29 Dec 2026). In version 1 the flame hung in the air: its plate was too small to see, and nothing held it at the end.
Now there is a small brass lamp. It's lit on the stone in the shrine, lifted, moved in a circle as in a prayer, set down on the stone again, and burns on alone. Nobody is seen.
  blender -b renders/final/ENDING_S13_temple-flame_v1.blend -y --python chapter6/temple_lamp_v2.py -- <out.blend>
Then flame_layers_v1.py (day, flame FIRST LAST) and flame_comp_v2.py, which sets the times to the voice. Whole rounds of PER pictures can be cut out or repeated between T0+PER and STOP-PER."""
import bpy, bmesh, sys, math, os
from mathutils import Vector
E = lambda k, d: float(os.environ.get(k, d)); SS = lambda x: (lambda u: u * u * (3 - 2 * u))(min(max(x, 0), 1)); S5 = lambda x: (lambda u: u ** 3 * (u * (6 * u - 15) + 10))(min(max(x, 0), 1))
flick = lambda f, seed=0.0: 1 + .13 * math.sin(f * .43 + seed) + .10 * math.sin(f * .97 + 1.7 + seed) + .07 * math.sin(f * 2.31 + .6 * seed) + .05 * math.sin(f * 3.9 + 2 * seed)
out = sys.argv[sys.argv.index("--") + 1]; sc = bpy.context.scene; D = bpy.data.objects
LIT, PER, NR = int(E("LIT", "271")), int(E("PER", "68")), int(E("NR", "5")); T0 = LIT + 44; STOP = T0 + NR * PER; OUT = STOP + int(E("HOLD", "190")); END = OUT + 16
ped = D["ACV_temple_ped"]; bb = [ped.matrix_world @ Vector(c) for c in ped.bound_box]; TOP = max(b.z for b in bb); yf, yb = min(b.y for b in bb), max(b.y for b in bb)
H = E("LH", ".085"); RB = E("LR", ".12"); REST = Vector((0, yf + (yb - yf) * .40, TOP + H)); C0 = Vector((0, E("CY", "48.6"), E("CZ", "1.80"))); R_ = E("R", ".20")
# ---- the brass lamp: foot, stem, bowl; its rim is z 0, the flame stands in it
root, fm, pl, lp, h1, h2 = (D[n] for n in ("ACV_flame_root", "ACV_flame_drop", "ACV_brass_plate", "ACV_flame_lamp", "ACV_lantern_halo_fl1", "ACV_lantern_halo_fl2"))
k = RB / .12; h = H / .085; P = [(0, -.085), (.066, -.085), (.070, -.079), (.066, -.074), (.030, -.066), (.017, -.057), (.017, -.048), (.030, -.041), (.075, -.030), (.106, -.014), (.118, .001), (.120, .006), (.114, .007), (.104, -.002), (.074, -.016), (.030, -.022), (0, -.023)]
bm = bmesh.new(); n = 48; V_ = [[bm.verts.new((r * k * math.cos(2 * math.pi * i / n), r * k * math.sin(2 * math.pi * i / n), z * h)) for i in range(n)] if r > 0 else [bm.verts.new((0, 0, z * h))] for r, z in P]
for a, b in zip(V_, V_[1:]):
    for i in range(n):
        j = (i + 1) % n
        if len(a) == 1: bm.faces.new((a[0], b[j], b[i]))
        elif len(b) == 1: bm.faces.new((a[i], a[j], b[0]))
        else: bm.faces.new((a[i], a[j], b[j], b[i]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); [setattr(f, "smooth", True) for f in bm.faces]; mt = pl.data.materials[0].copy(); mt.name = "ACV_brass_lamp"; pb = next(x for x in mt.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
for kk, vv in (("Base Color", (E("BR", ".58"), E("BG", ".45"), E("BB", ".15"), 1)), ("Roughness", .36), ("Metallic", 1.0), ("Coat Weight", 0.0)):
    [mt.node_tree.links.remove(l) for l in list(pb.inputs[kk].links)]; pb.inputs[kk].default_value = vv
me = bpy.data.meshes.new("ACV_brass_lamp"); bm.to_mesh(me); bm.free(); me.materials.append(mt); pl.data = me; pl.name = "ACV_brass_lamp"; pl.location = (0, 0, 0); pl.scale = (1, 1, 1)
fm.location = (0, 0, E("FZ", "-.012")); lp.location = (0, -.03, .10); h1.location = (0, -.27, .07); h2.location = (0, E("BACK", ".05"), .07); fm.visible_shadow = pl.visible_shadow = False
# a weak light of its own for the brass, so the lamp is seen in front of its glow; it lights nothing else
rl = bpy.data.lights.new("ACV_flame_lamp_rim", "AREA"); rl.shape = "DISK"; rl.size = .22; rl.color = (1.0, E("RG", ".84"), E("RB", ".55")); rim = bpy.data.objects.new("ACV_flame_lamp_rim", rl); root.users_collection[0].objects.link(rim); rim.parent = root; rim.location = (-.42, -.62, .10); rim.rotation_euler = (Vector((0, 0, -.03)) - rim.location).to_track_quat("-Z", "Y").to_euler(); rim.visible_camera = False
rc = bpy.data.collections.new("ACV_only_the_lamp"); rc.objects.link(pl); rim.light_linking.receiver_collection = rc
# no hard glint that runs along the door frame while the lamp goes round
for o in [o for o in D if o.type == "MESH" and any(k in o.name.lower() for k in ("temple_door", "temple_jamb", "temple_lintel", "temple_room", "temple_sill", "temple_frame"))]:
    for i, m in enumerate(o.data.materials):
        if not m or not m.use_nodes: continue
        d = bpy.data.materials.get(m.name + "_matt") or m.copy(); d.name = m.name if m.name.endswith("_matt") else m.name + "_matt"; o.data.materials[i] = d
        for b in d.node_tree.nodes:
            if b.type != "BSDF_PRINCIPLED": continue
            for kk, vv in (("Coat Weight", 0.0), ("Specular IOR Level", .06)):
                [d.node_tree.links.remove(l) for l in list(b.inputs[kk].links)]; b.inputs[kk].default_value = vv
    print("[lamp] matt:", o.name, [m.name for m in o.data.materials if m], flush=True)
# no 2nd flame mirrored in the top step (in the dark it was as bright as the lamp): floor and steps don't mirror at all. Specular .06 isn't enough, the camera looks along them
DU = {}
for o in [o for o in D if o.type == "MESH" and o.name.startswith(("ACV_temple_plat", "ACV_temple_step", "ACV_temple_ps"))]:
    for i, m in enumerate(o.data.materials):
        if not m or not m.use_nodes or m.name.endswith("_dull"): continue
        d = DU.get(m.name) or m.copy(); DU[m.name] = d; d.name = m.name.replace("_matt", "") + "_dull"; o.data.materials[i] = d
        for b in d.node_tree.nodes:
            if b.type != "BSDF_PRINCIPLED": continue
            for kk, vv in (("Coat Weight", 0.0), ("Specular IOR Level", 0.0)):
                [d.node_tree.links.remove(l) for l in list(b.inputs[kk].links)]; b.inputs[kk].default_value = vv
mu = lambda o: next(x for x in o.data.materials[0].node_tree.nodes if x.type == "MATH" and x.operation == "MULTIPLY"); n1, n2 = mu(h1), mu(h2)
for o in (root, fm): o.animation_data_clear()
lp.data.animation_data_clear(); [m.node_tree.animation_data_clear() for m in (h1.data.materials[0], h2.data.materials[0])]
# ---- the way: stone > circle > stone
def place(f):
    a = 2 * math.pi * (f - T0) / PER; ring = Vector((C0.x - R_ * math.sin(a), C0.y, C0.z - R_ * math.cos(a))); up = S5((f - LIT - 20) / 60); dn = S5((f - STOP + 34) / 78); w = up * (1 - dn); p = REST.lerp(ring, w); p.z += .06 * math.sin(math.pi * w) * (1 if f < (LIT + STOP) / 2 else .6); return p, w, a
for f in range(LIT - 3, END + 1):
    on = SS((f - LIT) / 16) * (1 - SS((f - OUT) / 9)); fk = flick(f * .62, 1.0); p, w, a = place(f); root.location = p; root.keyframe_insert("location", frame=f)
    s = max(.001, on * (.94 + .06 * fk)); fm.scale = (s, s, max(.001, on * (.80 + .20 * fk))); fm.keyframe_insert("scale", frame=f); q = place(f + 1)[0].x - place(f - 1)[0].x; fm.rotation_euler = (0, -q * E("LEAN", "5.0"), 0); fm.keyframe_insert("rotation_euler", frame=f)      # the flame leans against its way
    lp.data.energy = E("LAMP", "26") * on * fk * (1 - E("DIM", ".72") * SS((f - STOP + 10) / 100)); lp.data.keyframe_insert("energy", frame=f); rl.energy = E("RIM", ".55") * on * fk; rl.keyframe_insert("energy", frame=f)
    n1.inputs[1].default_value = E("GLOW", ".30") * on * fk; n1.inputs[1].keyframe_insert("default_value", frame=f); n2.inputs[1].default_value = E("GLOW2", ".9") * on * fk; n2.inputs[1].keyframe_insert("default_value", frame=f)
sc.frame_start, sc.frame_end = 1, END; sc["lamp"] = "LIT %d T0 %d PER %d STOP %d OUT %d END %d" % (LIT, T0, PER, STOP, OUT, END); print("[lamp]", sc["lamp"], "rest", [round(v, 3) for v in REST], "stone top %.3f y %.2f to %.2f" % (TOP, yf, yb), "brass", mt.name, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=False); print("[lamp] saved", out, flush=True)
