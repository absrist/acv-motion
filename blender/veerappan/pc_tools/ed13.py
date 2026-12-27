import sys; sys.path.insert(0,"C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/am")
from edlib import *
edit(V+"chapter12/build_ch12_s04_two-in-front_v1.py",[
('b.from_mesh(o.data); bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.z < .46], context="VERTS"); st =',
 'b.from_mesh(o.data); n0 = len(b.verts); bmesh.ops.remove_doubles(b, verts=list(b.verts), dist=.0006); log(n, "points", n0, "to", len(b.verts), "open edges", sum(e.is_boundary for e in b.edges)); bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.z < .46], context="VERTS"); st ='),
])
