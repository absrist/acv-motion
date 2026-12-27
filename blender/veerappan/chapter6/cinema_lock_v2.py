"""CH06_S25 cinema, version 2 (PC, 27 Dec 2026): the padlock on the gate hung on nothing. 2 flat steel lugs now, one from each middle bar, laid on each other, with the shackle through both.
  blender -b renders/final/CH06_S25_cinema_v1.blend -y --python chapter6/cinema_lock_v2.py -- <out.blend>        (works on the packed scene; nothing else changes)"""
import bpy, bmesh, sys
from mathutils import Matrix, Vector
out = sys.argv[sys.argv.index("--") + 1]; g = bpy.data.objects["ACV_cin_gate_up"]; mat = g.data.materials[0]; bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap")
for x0, x1, z in ((-.012, .122, 1.6350), (.034, .168, 1.6405)):
    r = bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(((x0 + x1) / 2, -.066, z)) @ Matrix.Diagonal((x1 - x0, .072, .0048, 1)))
    r = bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(((x0 + .012 if x0 < 0 else x1 - .012), -.034, z)) @ Matrix.Diagonal((.024, .006, .050, 1)))      # welded to its bar
bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.0011, segments=2, affect="EDGES")
for f in bm.faces:
    for l in f.loops: l[uv].uv = (l.vert.co.x + l.vert.co.y, l.vert.co.z)
me = bpy.data.meshes.new("ACV_cin_gate_lugs"); bm.to_mesh(me); bm.free(); me.materials.append(mat); o = bpy.data.objects.new("ACV_cin_gate_lugs", me); g.users_collection[0].objects.link(o)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print("[lock] saved", out)
