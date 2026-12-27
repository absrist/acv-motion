"""The film's ambulance van with a real inside (Mac, 27 Dec 2026): amb_vehicle's van, its back cut open, 2 door leaves on hinges, a bed, a stretcher, an oxygen cylinder, 2 glucose bottles, a weak light in the roof. No holes, no weapon, nobody.
   import van12 as VN;  v = VN.van(M, lamps=None, dome=8);  v["doors"][0].rotation_euler.z ... VN.doors(v, 0..1);  v["items"]["bed"] = [objects]
Van's frame: x forward, y left, z up, origin on the ground in the middle. The back wall stands at x = -2.49, its opening is y -.745 .. .745, z .70 .. 2.22"""
import json
from ch03_common import *
import ch03_yard as Y
AMB = os.path.join(VEER, "ambulance"); XR = lambda z: float(np.interp(z, [.69, .9, 1.31, 1.72, 1.86, 2.22, 2.4], [-2.49, -2.495, -2.49, -2.44, -2.42, -2.35, -2.30])); DW, Z0, Z1 = .745, .70, 2.22


def box_mesh(name, x0, x1, y0, y1, z0, z1, mat):
    o = C.box(name, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), mat, 0); return o


def van(M, name="ACV_ambulance", lamps=None, dome=8.0, items=True, tail=0.0):
    J = json.load(open(os.path.join(AMB, "van_profile.json"))); root = AV.build_vehicle(os.path.join(AMB, "van_profile.json"), name, C.col(), lamps=lamps, mirrors=dict(x=1.62, z=1.6, h=.32, l=.16), lightbar_w=.96); bpy.context.view_layer.update()
    kids = lambda: [o for o in bpy.data.objects if o.parent is root]; body = next(o for o in kids() if o.name.startswith(name + "_body")); paint = body.data.materials[0]
    inn = grain(solid(name + "_inside", "#aeb4ae", .62), 90, .10, .0004); flo = grain(solid(name + "_floor", "#4a504d", .72), 160, .3, .0008); rub = solid(name + "_seal", "#1c1f1f", .7); cur = grain(solid(name + "_curtain", "#8f948c", .95), 60, .5, .003); out = dict(root=root, items={}, doors=[])
    def put(o): o.parent = root; return o
    # ---- the hole: the opening and the room behind it
    for i, (a, b, c, d, e, f) in enumerate(((-3.2, -2.1, -DW, DW, Z0, Z1), (-2.32, .74, -.87, .87, .665, 2.36))):
        k = box_mesh(f"ACV_cut_van{i}", a, b, c, d, e, f, inn); put(k); k.hide_render = True; k.display_type = "WIRE"; m = body.modifiers.new(f"cut{i}", "BOOLEAN"); m.object = k; m.operation = "DIFFERENCE"; m.solver = "EXACT"; m.material_mode = "TRANSFER"
    while body.modifiers.find("cut0") > 0: body.modifiers.move(body.modifiers.find("cut0"), 0)
    while body.modifiers.find("cut1") > 1: body.modifiers.move(body.modifiers.find("cut1"), 1)
    put(box_mesh(name + "_floorplate", -2.46, .73, -.865, .865, .664, .676, flo))
    for s in (-1, 1): put(C.box(name + "_wheelbox", (-1.33, s * .775, .80), (1.06, .20, .27), inn, .03)); put(C.box(name + "_sealside", (-2.468, s * (DW + .004), 1.44), (.03, .014, 1.50), rub, .003))
    for ax in (-1.33, 1.75):      # a rubber lip round each wheel arch: at full size the arch was a row of straight edges
        for s in (-1, 1): put(K.tube(name + "_archlip", [(ax + .507 * math.cos(a), s * .974, .421 + .507 * math.sin(a)) for a in np.linspace(math.radians(-4), math.radians(184), 41)], .017, rub, 6))
    put(C.box(name + "_rail", (-.9, .0, 2.30), (2.9, .035, .02), inn, .004)); lm = emit(name + "_domelens", "#ffc98a", dome * .55); put(C.box(name + "_domebase", (-1.25, 0, 2.345), (.34, .15, .02), rub, .006)); put(C.box("ACV_lantern_dome", (-1.25, 0, 2.327), (.28, .10, .018), lm, .008))
    ld = bpy.data.lights.new("ACV_lantern_domelight", "AREA"); ld.shape = "RECTANGLE"; ld.size, ld.size_y = .28, .10; ld.energy = dome; ld.color = (1.0, .74, .46); lo = bpy.data.objects.new("ACV_lantern_domelight", ld); C.col().objects.link(lo); lo.location = (-1.25, 0, 2.312); put(lo); lo.visible_camera = False; out["dome"] = ld; out["lens"] = lm
    # ---- 2 door leaves with the sheet's own picture on the outside
    R, IW, IH = J["rear"], J["img_w"], J["img_h"]; zs = [Z0 - .02, .9, 1.1, 1.31, 1.5, 1.72, 1.86, 2.04, Z1 + .02]
    for s in (-1, 1):
        bm = bmesh.new(); ul = bm.loops.layers.uv.new("UVMap"); ys = [s * .003, s * (DW + .006)]; g = [[bm.verts.new((XR(z) - .012 + 2.49, y - s * (DW + .006), z)) for y in ys] for z in zs]
        for a, b in zip(g, g[1:]): bm.faces.new((a[0], a[1], b[1], b[0]))
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        for f in bm.faces:
            if f.normal.x > 0: f.normal_flip()
            for lp in f.loops: y = lp.vert.co.y + s * (DW + .006); lp[ul].uv = ((R["cx_px"] - y / R["scale"]) / IW, 1 - (R["ground_px"] - lp.vert.co.z / R["scale"]) / IH)
        o = FB.new_obj(f"{name}_door{'LR'[s < 0]}", bm, [paint, inn, rub], smooth=False); so = o.modifiers.new("t", "SOLIDIFY"); so.thickness = .042; so.offset = -1; so.material_offset = 1; so.material_offset_rim = 2; b = o.modifiers.new("b", "BEVEL"); b.width = .006; b.segments = 2; b.limit_method = "ANGLE"; put(o); o.location = (-2.49, s * (DW + .006), 0); out["doors"].append(o)
        for nm, dz, dy, mt, th in (("rim", .66, .56, rub, .030), ("pane", .60, .50, cur, .034)):      # the window from the inside: a dark seal and the pale curtain
            w_ = C.box(f"{name}_door{nm}", (.093, -s * .375, 1.795), (th, dy, dz), mt, .004); w_.rotation_euler.y = math.atan(.158); w_.parent = o      # the leaf leans with the van's back
        h = C.box(name + "_doorhandle", (.055, -s * .62, 1.22), (.02, .11, .025), rub, .005); h.parent = o
    for s in (-1, 1):
        if tail: put(C.box("ACV_lantern_tail", (-2.515, s * .872, 1.17), (.012, .10, .10), emit("ACV_lantern_tail", "#ff8a3c", tail), .003))
    if not items: return out
    # ---- the things inside
    steel = FB.flat(name + "_steel", FB.srgb("#a9afad"), rough=.30, metal=.9, coat=(0, .3)); canv = grain(solid("ACV_van_canvas", "#5c6a62", .92), 420, .4, .0006); matt = grain(solid("ACV_van_mattress", "#b9bcb2", .93), 300, .4, .0008); cylm = grain(solid("ACV_van_oxygen", "#1f2526", .42), 60, .12, .0004); cap = solid("ACV_van_oxytop", "#c9ccc5", .45); gl = bpy.data.materials.new("ACV_van_glass"); gl.use_nodes = True; B = gl.node_tree.nodes["Principled BSDF"]; B.inputs["Base Color"].default_value = (.80, .86, .84, 1); B.inputs["Roughness"].default_value = .12; B.inputs["Transmission Weight"].default_value = .75; B.inputs["IOR"].default_value = 1.35
    I = out["items"]; F0 = .676
    I["bed"] = [C.box("ACV_van_bedbase", (-.98, .54, F0 + .20), (1.95, .58, .40), inn, .012), C.box("ACV_van_mattress", (-.98, .54, F0 + .45), (1.93, .58, .11), matt, .035), Y.ell("ACV_van_mattress_pillow", (-.24, .54, F0 + .524), (.17, .24, .060), matt)]
    sy = -.16; z = F0 + .46; I["stretcher"] = [C.cyl("ACV_van_stretcherpole", (-2.72, sy + s * .245, z), (-.78, sy + s * .245, z), .016, steel, 14) for s in (-1, 1)] + [C.box("ACV_van_stretchercloth", (-1.68, sy, z + .006), (1.62, .478, .012), canv, .004)] + [C.cyl("ACV_van_stretcherleg", (x, sy + s * .22, z), (x + dx, sy + s * .22, F0 + .05), .010, steel, 10) for x, dx in ((-2.25, .42), (-1.83, -.42), (-1.35, .36), (-.99, -.36)) for s in (-1, 1)] + [C.cyl("ACV_van_stretcherwheel", (x, sy + s * .22 - .012, F0 + .042), (x, sy + s * .22 + .012, F0 + .042), .042, rub, 18) for x in (-2.25, -.99) for s in (-1, 1)] + [C.cyl("ACV_van_stretchergrip", (-2.86, sy + s * .245, z), (-2.68, sy + s * .245, z), .020, rub, 14) for s in (-1, 1)]
    ox, oy = -.18, -.60; I["oxygen"] = [P.lathe("ACV_van_oxygen", [(0, 0), (.098, 0), (.105, .012), (.105, 1.02), (.092, 1.10), (.055, 1.165), (.030, 1.19), (.030, 1.22), (0, 1.22)], cylm, (ox, oy, F0), 40), P.lathe("ACV_van_oxytop", [(.107, .90), (.107, .995)], cap, (ox, oy, F0), 40), C.cyl("ACV_van_oxyvalve", (ox, oy, F0 + 1.21), (ox, oy, F0 + 1.30), .016, steel, 14), C.cyl("ACV_van_oxyvalve", (ox - .05, oy, F0 + 1.27), (ox + .05, oy, F0 + 1.27), .010, steel, 12), C.cyl("ACV_van_oxygauge", (ox - .058, oy, F0 + 1.31), (ox - .040, oy, F0 + 1.31), .030, cap, 24), K.tube("ACV_van_strap", [(ox + .112 * math.cos(a), oy + .112 * math.sin(a), F0 + .62) for a in np.linspace(0, 6.283, 25)[:-1]], .007, rub, 2, True)]
    b_ = []
    for bx, by in ((-1.62, .30), (-1.42, .33)):
        zt = 2.285; g_ = 1.25; b_ += [K.tube("ACV_van_hook", [(bx, by, zt), (bx, by, zt - .05), (bx + .012, by, zt - .065)], .0022, steel, 3), P.lathe("ACV_van_glassbottle", [(r_ * g_, .21 - (.21 - z_) * g_) for r_, z_ in ((0, 0), (.020, .003), (.022, .035), (.040, .062), (.0425, .075), (.0425, .195), (.036, .208), (0, .21))], gl, (bx, by, zt - .285), 32), P.lathe("ACV_van_bottlecap", [(0, -.022), (.021, -.022), (.021, .006), (0, .006)], solid("ACV_van_bottlecap", "#8d938f", .5), (bx, by, zt - .3375), 24), K.tube("ACV_van_drip", [(bx, by, zt - .305), (bx + .01, by + .02, zt - .52), (bx + .05, by + .10, zt - .92), (bx + .02, by + .22, zt - 1.12)], .0021, cap, 4)]
    b_.append(C.box("ACV_van_bottlerail", (-1.52, .315, 2.29), (.42, .02, .012), steel, .003)); I["bottles"] = b_
    for l in I.values(): [setattr(o, "parent", root) for o in l]
    return out


def doors(v, left, right=None, frame=None):
    """how far each leaf is open: 0 shut, 1 = 162 degrees, folded back"""
    for o, s, u in ((v["doors"][1], 1, left), (v["doors"][0], -1, left if right is None else right)):
        o.rotation_euler.z = -s * u * math.radians(162)
        if frame is not None: o.keyframe_insert("rotation_euler", index=2, frame=frame)
