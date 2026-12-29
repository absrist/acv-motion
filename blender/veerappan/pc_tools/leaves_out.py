"""Takes several leaf cards out of 1 tree in one go (30 Dec):  blender -b scene.blend -y --python leaves_out.py -- OUT.blend OBJECT POLYGON [POLYGON ...]     numbers from leaf_at.py or loose_leaves.py; all trees with the same mesh lose the same cards"""
import bpy, bmesh, sys
out, ob, *pol = sys.argv[sys.argv.index("--") + 1:]; me = bpy.data.objects[ob].data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); n0 = len(bm.faces); allf = set()
for p in map(int, pol):
    st = [bm.faces[p]]; I = set(st)
    while st:
        for v in st.pop().verts:
            for g in v.link_faces:
                if g not in I: I.add(g); st.append(g)
    assert len(I) <= 8, (p, len(I)); allf |= I
bmesh.ops.delete(bm, geom=list(allf), context="FACES"); bm.to_mesh(me); bm.free(); me.update(); print("[fix] pieces out:", len(allf), "of", n0, "| now", len(me.polygons), "| trees with this mesh:", me.users, "| not packed:", [i.name for i in bpy.data.images if i.source == "FILE" and i.filepath and not i.packed_file][:3])
bpy.ops.wm.save_as_mainfile(filepath=out, compress=False, copy=True); print("[fix] saved", out)
