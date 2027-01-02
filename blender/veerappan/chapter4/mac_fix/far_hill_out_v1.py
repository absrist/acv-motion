# CH04_S05b: behind the last bend a far piece of the cliff stood like stairs against the mist (coarse mesh, 115 to 140 m away). Takes out the ground beyond y -45, which only showed there; trees, road, light and camera stay.   (Mac, 3 Jan 2027)
# blender -b -y scene_v1.blend --python far_hill_out_v1.py -- OUT.blend
import bpy, bmesh, sys
out = sys.argv[sys.argv.index("--") + 1]
for n in ("ACV_road_near", "ACV_slope"):
    o = bpy.data.objects[n]; mw = o.matrix_world; b = bmesh.new(); b.from_mesh(o.data); f = [x for x in b.faces if (mw @ x.calc_center_median()).y < -45]; k = len(b.faces)
    assert 0 < len(f) < k / 2; bmesh.ops.delete(b, geom=f, context="FACES"); b.to_mesh(o.data); b.free(); print("CUT", n, len(f), "of", k)
bpy.ops.wm.save_as_mainfile(filepath=out, copy=True, compress=True)
