# leaf_out.py: takes 1 loose leaf card (with the pieces joined to it) out of a tree and saves the packed scene as a new file:  blender -b scene.blend -y --python leaf_out.py -- OUT.blend OBJECT POLYGON   (numbers from loose_leaves.py; 29 Dec 2026)
import bpy, bmesh, sys
out = sys.argv[sys.argv.index("--") + 1]; me = bpy.data.objects[sys.argv[sys.argv.index("--") + 2]].data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); n0 = len(bm.faces); st = [bm.faces[int(sys.argv[sys.argv.index("--") + 3])]]; I = set(st)
while st:
    f = st.pop()
    for v in f.verts:
        for g in v.link_faces:
            if g not in I: I.add(g); st.append(g)
print("[fix] pieces of the leaf card:", len(I), "of", n0, "size", [round(max(v.co[k] for f in I for v in f.verts) - min(v.co[k] for f in I for v in f.verts), 2) for k in range(3)], "users of the tree:", sum(o.data == me for o in bpy.data.objects))
assert len(I) <= 8; bmesh.ops.delete(bm, geom=list(I), context="FACES"); bm.to_mesh(me); bm.free(); me.update(); print("[fix] faces now", len(me.polygons), "images not packed:", [i.name for i in bpy.data.images if i.source == "FILE" and i.filepath and not i.packed_file][:3])
bpy.ops.wm.save_as_mainfile(filepath=out, compress=False, copy=True); print("[fix] saved")
