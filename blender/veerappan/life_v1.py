"""A scene whose camera stands still on purpose must still live (Mac, 28 Dec 2026; IX S04 the camp, X S17/S21 the guest house): the mist sheets drift, the smoke rises, the needle of the radio trembles and jumps when a voice comes.
  blender -b in.blend -y --python life_v1.py -- <new.blend> [frames=324] [mist=.45] [smoke=.35] [cue=60] [talk=5] [clear=1.4] [dense=1.4]
mist, smoke: metres a second (the nearest sheet; the ones behind go slower). cue: second at which the needle jumps, talk: how many seconds the voice lasts; without cue it only trembles."""
import bpy, sys, math, random
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; K = dict(x.split("=") for x in a[1:]); s = bpy.context.scene; s.frame_end = int(K.get("frames", s.frame_end)); fps = s.render.fps; E = s.frame_end; T = (E - 1) / fps
def line(d, path, i, v0, v1):                       # a straight, even movement from the 1st to the last picture
    d.keyframe_insert(path, index=i, frame=1); ac = d.id_data.animation_data.action
    def fc():
        for l in ac.layers:
            for st in l.strips:
                for b in st.channelbags:
                    for c in b.fcurves:
                        if c.data_path == d.path_from_id(path) and c.array_index == max(i, 0): return c
    c = fc(); c.keyframe_points.clear(); [c.keyframe_points.insert(f, v) for f, v in ((1, v0), (E, v1))]
    for k in c.keyframe_points: k.interpolation = "LINEAR"
for o in list(s.objects):
    for sl in o.material_slots:
        m = sl.material
        if not m or not m.node_tree or not any(k in m.name.lower() for k in ("mistbank", "smoke")): continue
        N = m.node_tree.nodes; mp = next(n for n in N if n.type == "MAPPING"); no = next(n for n in N if n.type == "TEX_NOISE"); sm = "smoke" in m.name.lower(); w, h = max(o.dimensions.x, o.dimensions.y), o.dimensions.z
        L, S = mp.inputs["Location"], mp.inputs["Scale"]; no.noise_dimensions = "4D"; W = no.inputs["W"]
        if sm: v = float(K.get("smoke", .35)); d = v * T / h * S.default_value[1]; line(L, "default_value", 1, L.default_value[1], L.default_value[1] - d)
        else: k = int(m.name[-1]) if m.name[-1].isdigit() else 0; v = float(K.get("mist", .45)) / (1 + .35 * k); d = v * T / w * S.default_value[0]; line(L, "default_value", 0, L.default_value[0], L.default_value[0] - d)
        r = next((q for q in N if q.type == "MAP_RANGE" and q.inputs["Value"].links and q.inputs["Value"].links[0].from_node == no), None); c = float(K.get("clear", 1))
        if r and c != 1: lo, hi = r.inputs["From Min"].default_value, r.inputs["From Max"].default_value; mid = (lo + hi) / 2; r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = mid - (mid - lo) / c, mid + (hi - mid) / c      # clearer clouds, the same amount of mist
        e = next((l.from_node for q in N if q.type == "MIX_SHADER" for l in q.inputs[0].links), None)
        if sm and e and "dense" in K: i = next(q for q in e.inputs if not q.links and q.enabled); i.default_value = min(1, i.default_value * float(K["dense"]))
        line(W, "default_value", -1, W.default_value, W.default_value + T * (.05 if sm else .012)); print("LIFE", o.name, "%.2f m/s" % v, "size", round(w, 1), round(h, 1), "scale", [round(x, 2) for x in S.default_value], "noise", round(no.inputs["Scale"].default_value, 2), flush=True)
n = s.objects.get("ACV_fc_needle")
if n:
    di = s.objects["ACV_lantern_dialface"]; p = max(di.data.polygons, key=lambda q: q.area); ax = (di.matrix_world.to_3x3() @ p.normal).normalized(); ti = [q.matrix_world.translation for q in s.objects if q.name.startswith("ACV_fc_metertick")]; V = [n.matrix_world @ v.co for v in n.data.vertices]
    c = di.matrix_world.translation; tip = max(V, key=lambda q: min((q - t).length for t in ti) * -1); base = max(V, key=lambda q: (q - tip).length); M0 = n.matrix_world.copy(); random.seed(5); cue = float(K["cue"]) if "cue" in K else 1e9; talk = float(K.get("talk", 5)); y = 0.; yv = 0.; n.rotation_mode = "QUATERNION"
    syl = 0.; nxt = cue
    for f in range(1, E + 1):                       # a needle on a spring: it follows the voice, a bit late
        t = (f - 1) / fps
        if t >= nxt and t < cue + talk: syl = random.uniform(.35, 1.) if random.random() < .78 else 0.; nxt = t + random.uniform(.13, .30)
        if t >= cue + talk or t < cue: syl = 0.
        want = 34 * syl + .9 * math.sin(t * 7.1) * math.sin(t * 1.7) + .5 * math.sin(t * 13.3 + 1)
        for _ in range(4): yv += ((want - y) * 160 - yv * 17) / fps / 4; y += yv / fps / 4
        n.matrix_world = Matrix.Translation(base) @ Matrix.Rotation(math.radians(y) * SGN if (SGN := (1 if (ax.cross(tip - base)).x > 0 else -1)) else 0, 4, ax) @ Matrix.Translation(-base) @ M0
        n.keyframe_insert("location", frame=f); n.keyframe_insert("rotation_quaternion", frame=f)
    print("LIFE needle axis", [round(x, 2) for x in ax], "base", [round(x, 3) for x in base], "tip", [round(x, 3) for x in tip], "cue", cue, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, relative_remap=True); print("OKSAVED", out)
