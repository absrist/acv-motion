"""Is a prop sunk into what it stands on?   blender -b x.blend -y --python sunk_check_v1.py [-- name]
For every small thing (longest side under 1.3 m) straight lines go down through it at 5 places. If the top face of ANOTHER thing (table, seat, floor, ground)
lies between the thing's own top and bottom, it is stuck in there. Prints  SUNK scene | thing in support | mm deep of mm height | frame.
Parts of one thing (same parent, or the same first 2 words of the name) don't count. Stones, trees, posts and grass belong in the ground: they are left out.
Found 27 Dec: the cassette player in the mirror room, 51 of its 52 mm deep in the chair's seat."""
import bpy, sys, re, numpy as np
from mathutils import Vector
a = sys.argv; nm = a[a.index("--") + 1] if "--" in a and len(a) > a.index("--") + 1 else bpy.path.basename(bpy.data.filepath)[:-6]
sc = bpy.context.scene; end = int(sc.get("hold", 0)) or sc.frame_end
SKIP = re.compile(r"halo|glow|haze|mist|fog|beam|grass|tuft|leaf|leaves|tree|trunk|bush|stone|rock|pebble|root|post|pole|stake|peg|fence|wire|rope|string|cord|smoke|fire|ember|ash|water|river|lake|puddle|foam|star|sky|spray|rain|shadow|gobo|cut_|hole|crack|stain|patch|nail|hook|wall|floor|ceil|ground|land|terrain|hill|road|path|kerb|step|tile|roof|rafter|beam|frame|hinge|text|label|line", re.I)
def root(o):
    while o.parent: o = o.parent
    return o.name
key = lambda o: "_".join(re.sub(r"\.\d+$", "", o.name).split("_")[:2])
B = {}
for f in sorted({1, end}):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for o in list(sc.objects):
        if o.type not in ("MESH", "CURVE") or o.hide_render or SKIP.search(o.name) or not o.visible_get(): continue
        e = o.evaluated_get(dg)
        try: me = e.to_mesh()
        except RuntimeError: continue
        if not me or not me.vertices or len(me.vertices) > 400000: e.to_mesh_clear(); continue
        c = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", c); e.to_mesh_clear(); M = np.array(e.matrix_world); P = c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; lo = Vector([float(q) for q in P.min(0)]); hi = Vector([float(q) for q in P.max(0)]); d = hi - lo; h = d.z
        if max(d) > 1.3 or h < .006: continue
        for fx, fy in ((.5, .5), (.25, .3), (.75, .7), (.3, .75), (.7, .25)):
            x, y, z = lo.x + d.x * fx, lo.y + d.y * fy, hi.z + .002; own = []; oth = []
            for _ in range(40):
                hit, p, n, _i, ob, _m = sc.ray_cast(dg, Vector((x, y, z)), Vector((0, 0, -1)), distance=max(.001, z - lo.z + .004))
                if not hit: break
                if ob.name == o.name: own.append(p.z)
                elif n.z > .6 and not ob.hide_render and root(ob) != root(o) and key(ob) != key(o) and not re.search(r"halo|glow|haze|mist|beam|cut_|water", ob.name, re.I): oth.append((p.z, ob.name))
                z = p.z - .0004
            if len(own) < 2: continue
            for zs, sn in oth:
                dep = zs - min(own)
                if min(own) + .004 < zs < max(own) - .0005 and dep > .06 * h:
                    k = (o.name, sn)
                    if dep > B.get(k, (0,))[0]: B[k] = (dep, h, f)
for (o, s), (dep, h, f) in sorted(B.items(), key=lambda t: -t[1][0] / t[1][1])[:14]: print(f"SUNK {nm} | {o} in {s} | {dep * 1000:.0f} of {h * 1000:.0f} mm | frame {f}")
print(f"SUNKDONE {nm} {len(B)}")
