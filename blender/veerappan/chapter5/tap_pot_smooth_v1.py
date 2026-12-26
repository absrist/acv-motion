"""the brass pot for the close start of V S13: rings joined, subdivided, smooth. blender -b tap_v2.blend -y --python this -- <new.blend>"""
import bpy, bmesh, sys
o = bpy.data.objects["ACV_brass_pot"]; b = bmesh.new(); b.from_mesh(o.data); n = len(b.verts); bmesh.ops.remove_doubles(b, verts=b.verts, dist=.0004); print("POT", n, "->", len(b.verts))
for e in b.edges: e.smooth = True
for f in b.faces: f.smooth = True
b.to_mesh(o.data); b.free()
if "sharp_edge" in o.data.attributes: o.data.attributes.remove(o.data.attributes["sharp_edge"])
m = o.modifiers.new("smooth", "SUBSURF"); m.levels = m.render_levels = 3
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1], copy=True); print("SAVED", sys.argv[-1])
