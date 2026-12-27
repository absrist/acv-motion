"""Men in a long dhoti or lungi who were sent through walk3d (ankles that end in the air, slits in the cloth) get the real shins and the simulated cloth of dhoti3d.py, in a finished, packed scene. Seen on 28 Dec 2026 in VII S01 and IX S02b.
Any other kind is built again with walk3d as it is now (28 Dec: man-trousers without the notch in his shirt's hem). He walks the same line, equally fast, in the same light, with the same look; only his steps are new. Since 28 Dec walk3d.walk() sends these 3 kinds to dhoti3d by itself (env ACV_LONGCLOTH=0 = the old way).
  blender -b scene.blend -y --python cloth_legs_v1.py -- <new.blend> ROOT:PHASE[:SINK] ...      PHASE 0 to 1, SINK = metres his soles go into the ground (.012 earth, .004 road)"""
import bpy, sys, os, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import people3d as PP, walk3d as W, dhoti3d as DH
A = sys.argv[sys.argv.index("--") + 1:]; sc = bpy.context.scene; log = lambda *a: print("[legs]", *a, flush=True)
for m in list(bpy.data.meshes):
    if m.name.startswith("PPL_"): m.name = "old_" + m.name      # so that the tools make their own again
for spec in A[1:]:
    rn, ph, *rest = spec.split(":"); sink = float(rest[0]) if rest else .012; old = bpy.data.objects[rn]; kind, H, mir = old["kind"], old["height"], bool(old["mirror"]); kids = list(old.children); body = next(c for c in kids if c.name.endswith("_body")); lamps = [c for c in kids if c.type == "LIGHT"]; assert len(kids) == 1 + len(lamps), [c.name for c in kids]      # a rifle or a rope hangs on the old body's points: not made for that
    cu = {(c.data_path, c.array_index): c for c in W.curves(old.animation_data.action)}; F = np.arange(1, sc.frame_end + 9); ev = lambda k: np.array([cu[k].evaluate(int(f)) for f in F]); X, Y, Z = (ev(("location", i)) for i in range(3)); assert (np.diff(Y) > 0).all(), "he doesn't walk along +Y"
    v = float(np.hypot(np.diff(X), np.diff(Y)).sum() / ((len(F) - 1) / 24)); sl0, sl1 = (X[1] - X[0]) / (Y[1] - Y[0]), (X[-1] - X[-2]) / (Y[-1] - Y[-2]); path = lambda y: float(np.interp(y, Y, X) + (min(y - Y[0], 0) * sl0) + (max(y - Y[-1], 0) * sl1)); k_ = min(10, len(F) - 1); z0, z1 = (Z[k_] - Z[0]) / (Y[k_] - Y[0]), (Z[-1] - Z[-1 - k_]) / (Y[-1] - Y[-1 - k_]); gz = lambda x, y: float(np.interp(y, Y, Z) + min(y - Y[0], 0) * z0 + max(y - Y[-1], 0) * z1) + sink
    mats = [q.material for q in body.material_slots]; mat = mats[0]; cols = [c for c in bpy.data.collections if body.name in c.objects]; home = next((c for c in bpy.data.collections if old.name in c.objects), sc.collection); old.name, body.name = rn + "_old", rn + "_body_old"
    new = PP.person(rn, kind, H, mir, home); PP.look(new, "pale"); nb = next(c for c in new.children if c.name.endswith("_body")); nb.material_slots[0].material = mat; new.location = (X[0], Y[0], Z[0]); new.rotation_euler.z = -math.atan2(path(Y[0] + .25) - path(Y[0] - .25), .5)
    r = (DH.walk if kind in DH.KINDS else W.walk)(new, start=(X[0], Y[0]), frames=(1, int(F[-1])), phase=float(ph), speed=v, ground=gz, sink=sink, path=path)
    if kind not in DH.KINDS:
        for q, m in zip(nb.material_slots, mats): q.link = "OBJECT"; q.material = m
        for f in (1, 7, 13, 60, 200):
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); pt = [(lambda e, me: (lambda q: (me.vertices.foreach_get("co", q), np.c_[q.reshape(-1, 3), np.ones(len(me.vertices))] @ np.array(e.matrix_world).T)[1])(np.empty(len(me.vertices) * 3, np.float32)))(o.evaluated_get(dg), o.evaluated_get(dg).data)[:, :3] for o in (body, nb)]; n_ = min(map(len, pt)); d_ = np.linalg.norm(pt[0][:n_] - pt[1][:n_], axis=1); log("frame", f, "points", len(pt[0]), len(pt[1]), "moved more than 2 mm:", int((d_ > .002).sum()), "most", round(float(d_.max()), 4))
    for a in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_shadow", "visible_transmission", "visible_volume_scatter", "hide_render"): setattr(nb, a, getattr(body, a))
    for c in cols:
        if nb.name not in c.objects: c.objects.link(nb)
        st = [q.light_linking.link_state for q, o in zip(c.collection_objects, c.objects) if o == body] if len(c.collection_objects) == len(c.objects) else []
        if st: [setattr(q.light_linking, "link_state", st[0]) for q, o in zip(c.collection_objects, c.objects) if o == nb]
    if bpy.data.objects.get(nb.name) and not any(nb.name in c.objects for c in bpy.data.collections): home.objects.link(nb)
    for c in lamps: mpi = c.matrix_parent_inverse.copy(); c.parent = new; c.matrix_parent_inverse = mpi      # his own lamps go with the new man
    bpy.data.objects.remove(body); bpy.data.objects.remove(old); sc.frame_set(1); d = max(abs(float(new.matrix_world.translation.x) - X[0]), abs(float(new.matrix_world.translation.y) - Y[0])); sc.frame_set(sc.frame_end); e = math.hypot(new.matrix_world.translation.x - X[sc.frame_end - 1], new.matrix_world.translation.y - Y[sc.frame_end - 1]); log(rn, kind, "speed", round(v, 3), "gives", round(r, 3), "| away from his old place: start", round(d, 4), "end", round(e, 4), "m | in", [c.name for c in cols])
bpy.data.orphans_purge(do_recursive=True); sc.frame_set(1); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=A[0], compress=True); log("saved", A[0])
