"""Bengaluru vehicle kit v2: close-up vehicles carved from ChatGPT turnaround sheets (PC, 2027-01-02).

The user (2 Jan): "Fix the bikes, and cars or any buses. they need textures properly" and "The textures of details for the
vehicles are only needed for close up shots, we can skip that for aerial shots." So this kit is for vehicles near the camera.

How: sheet_trace.py gives the side, front and top outlines; here each outline becomes a prism and the three are intersected
(a visual hull), so the body is right from the front, the side and above (not a flat extrusion). The four views are painted
on by blending the projections by the surface normal (no seams). White paint in the sheet is recoloured per vehicle from the
instance attribute "vcol" (or the object colour when not instanced). Glass, rubber, paint, visor and lamps get their own
roughness / coat / emission from colour masks. Cars, buses, autos and lorries get real round wheels whose outer face carries
the painted rim; two-wheelers keep their thin wheels inside the hull.

    import veh_build as VB
    ob = VB.build("scooter_commuter.json", "ACV_k2_scooter_commuter", coll, kind="two_wheeler")
Frame: X forward, Y left, Z up, metres, origin on the ground under the middle (same as the GPT_veh_* templates).
"""
import bpy, bmesh, json, math, os
from mathutils import Vector, Matrix


def lin(hexs):
    c = [int(hexs[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)


# ------------------------------------------------------------------ geometry
def _prism(bm, poly2d, axis, a, b):
    """poly2d in the plane of the two other axes; extruded along axis from a to b; returns the new faces"""
    def P(u, v, t):
        if axis == "Y": return (u, t, v)          # side outline (X, Z)
        if axis == "X": return (t, u, v)          # front outline (Y, Z)
        return (u, v, t)                          # top outline (X, Y)
    va = [bm.verts.new(P(u, v, a)) for u, v in poly2d]; vb = [bm.verts.new(P(u, v, b)) for u, v in poly2d]
    fs = [bm.faces.new(va), bm.faces.new(vb[::-1])]
    n = len(poly2d)
    for i in range(n):
        j = (i + 1) % n
        fs.append(bm.faces.new((va[i], va[j], vb[j], vb[i])))
    return fs


def _clean_poly(poly, min_d=0.004):
    out = []
    for p in poly:
        if not out or math.dist(out[-1], p) > min_d: out.append(tuple(p))
    if len(out) > 3 and math.dist(out[0], out[-1]) < min_d: out.pop()
    return out


def _prism_obj(name, poly, axis, a, b, coll):
    bm = bmesh.new(); _prism(bm, _clean_poly(poly), axis, a, b)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    return ob


def hull_mesh(J, name, coll):
    L = J["length_m"]; Hm = J["height_m"]; big = 4.0 + L
    side = _prism_obj(name + "_hs", J["side_poly"], "Y", -big, big, coll)
    front = _prism_obj(name + "_hf", J["front_poly"], "X", -big, big, coll)
    top = _prism_obj(name + "_ht", J["top_poly"], "Z", -1.0, Hm + 2.0, coll)
    for cutter in (front, top):
        m = side.modifiers.new("hull_" + cutter.name, "BOOLEAN"); m.operation = "INTERSECT"; m.solver = "EXACT"; m.object = cutter
    dg = bpy.context.evaluated_depsgraph_get(); ev = side.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev); me.name = name + "_hull"
    for o in (side, front, top):
        d_ = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d_)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0015)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.0008)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(me); bm.free()
    return me


# ------------------------------------------------------------------ uv: one map per view, blended in the shader
def add_view_uvs(me, J):
    IW, IH = J["img_w"], J["img_h"]; S = J["side"]; F, R, T = J["front"], J["rear"], J["top"]
    maps = {k: me.uv_layers.new(name=k) for k in ("uv_side", "uv_front", "uv_rear", "uv_top")}

    def uv(k, co):                       # each view has its own scale per axis (sheet_trace stretches them to the real size)
        X, Y, Z = co
        if k == "uv_side": px, py = S["cx_px"] - X / S["sx"], S["ground_px"] - Z / S["sz"]
        elif k == "uv_front": px, py = F["cx_px"] + Y / F["sy"], F["ground_px"] - Z / F["sz"]
        elif k == "uv_rear": px, py = R["cx_px"] - Y / R["sy"], R["ground_px"] - Z / R["sz"]
        else: px, py = T["cx_px"] + Y / T["sy"], T["front_px"] - (T["x_front"] - X) / T["sx"]
        return (px / IW, 1.0 - py / IH)

    for k, lay in maps.items():
        for p in me.polygons:
            for li in p.loop_indices:
                lay.data[li].uv = uv(k, me.vertices[me.loops[li].vertex_index].co)


# ------------------------------------------------------------------ material
def _n(nt, t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items():
        if hasattr(n, k): setattr(n, k, v)
        else: n.inputs[k].default_value = v
    return n


def _math(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: nt.links.new(x, n.inputs[i])
    return n.outputs[0]


def _mixf(nt, fac, a, b):
    n = nt.nodes.new("ShaderNodeMix"); n.data_type = "FLOAT"
    for i, x in ((0, fac), (2, a), (3, b)):
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: nt.links.new(x, n.inputs[i])
    return n.outputs[0]


def _mixc(nt, fac, a, b):
    n = nt.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"
    for i, x in ((0, fac), (6, a), (7, b)):
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        elif isinstance(x, tuple): n.inputs[i].default_value = (*x[:3], 1.0)
        else: nt.links.new(x, n.inputs[i])
    return n.outputs[2]


def _band(nt, x, a, b, soft=0.03):
    """1 between a and b (soft edges)"""
    lo = _n(nt, "ShaderNodeMapRange", clamp=True); lo.inputs["From Min"].default_value = a - soft; lo.inputs["From Max"].default_value = a + soft
    nt.links.new(x, lo.inputs["Value"])
    hi = _n(nt, "ShaderNodeMapRange", clamp=True); hi.inputs["From Min"].default_value = b + soft; hi.inputs["From Max"].default_value = b - soft
    nt.links.new(x, hi.inputs["Value"])
    return _math(nt, "MULTIPLY", lo.outputs[0], hi.outputs[0])


def sheet_material(name, img, kind):
    """kind: car | bus | auto | truck | two_wheeler"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, Lk = nt.nodes, nt.links
    B = N["Principled BSDF"]
    geo = N.new("ShaderNodeNewGeometry")
    vt = N.new("ShaderNodeVectorTransform"); vt.vector_type = "NORMAL"; vt.convert_from = "WORLD"; vt.convert_to = "OBJECT"
    Lk.new(geo.outputs["Normal"], vt.inputs[0])
    sep = N.new("ShaderNodeSeparateXYZ"); Lk.new(vt.outputs[0], sep.inputs[0])
    _pw = float(os.environ.get("KIT_BLEND_POW", "8"))               # 8: each face takes its own view (4 let a view bleed onto doors)
    ax, ay, az = (_math(nt, "POWER", _math(nt, "ABSOLUTE", sep.outputs[k]), _pw) for k in ("X", "Y", "Z"))
    tot = _math(nt, "ADD", _math(nt, "ADD", ax, ay), _math(nt, "ADD", az, 1e-5))
    posx = _math(nt, "GREATER_THAN", sep.outputs["X"], 0.0); posz = _math(nt, "GREATER_THAN", sep.outputs["Z"], 0.0)
    w_side = _math(nt, "DIVIDE", ay, tot)
    w_front = _math(nt, "DIVIDE", _math(nt, "MULTIPLY", ax, posx), tot)
    w_rear = _math(nt, "DIVIDE", _math(nt, "MULTIPLY", ax, _math(nt, "SUBTRACT", 1.0, posx)), tot)
    w_top = _math(nt, "DIVIDE", _math(nt, "MULTIPLY", az, posz), tot)
    w_bot = _math(nt, "DIVIDE", _math(nt, "MULTIPLY", az, _math(nt, "SUBTRACT", 1.0, posz)), tot)
    # the paint colour: the instance's "vcol" if it has one, else the object's colour
    oi = N.new("ShaderNodeObjectInfo"); at = N.new("ShaderNodeAttribute"); at.attribute_type = "INSTANCER"; at.attribute_name = "vcol"
    tint = _mixc(nt, at.outputs["Alpha"], oi.outputs["Color"], at.outputs["Color"])
    under = lin("#1b1d1c")
    fallback = lin("#18191a")                                      # where a view has no paint: a dark inside (auto's open side, gaps)
    col = None; alpha_sum = None
    for k, w in (("uv_side", w_side), ("uv_front", w_front), ("uv_rear", w_rear), ("uv_top", w_top)):
        uvn = N.new("ShaderNodeUVMap"); uvn.uv_map = k
        tx = N.new("ShaderNodeTexImage"); tx.image = img; tx.interpolation = "Cubic"; tx.extension = "CLIP"
        Lk.new(uvn.outputs[0], tx.inputs["Vector"])
        c_ = _mixc(nt, tx.outputs["Alpha"], fallback, tx.outputs["Color"])
        wc = N.new("ShaderNodeMix"); wc.data_type = "RGBA"; wc.blend_type = "MULTIPLY"; wc.inputs[0].default_value = 1.0
        Lk.new(c_, wc.inputs[6]); cw = N.new("ShaderNodeCombineColor"); Lk.new(w, cw.inputs[0]); Lk.new(w, cw.inputs[1]); Lk.new(w, cw.inputs[2])
        Lk.new(cw.outputs[0], wc.inputs[7])
        if col is None: col = wc.outputs[2]
        else:
            ad = N.new("ShaderNodeMix"); ad.data_type = "RGBA"; ad.blend_type = "ADD"; ad.inputs[0].default_value = 1.0
            Lk.new(col, ad.inputs[6]); Lk.new(wc.outputs[2], ad.inputs[7]); col = ad.outputs[2]
    col = _mixc(nt, w_bot, col, under)
    # masks from the painted colour
    hsv = N.new("ShaderNodeSeparateColor"); hsv.mode = "HSV"; Lk.new(col, hsv.inputs[0])
    Hh, Ss, Vv = hsv.outputs[0], hsv.outputs[1], hsv.outputs[2]
    paint = _math(nt, "MULTIPLY", _band(nt, Ss, -1.0, 0.13, 0.05), _band(nt, Vv, 0.6, 2.0, 0.07))
    if kind == "two_wheeler":                                      # only low parts are scooter panels, not the rider's shirt
        pz = N.new("ShaderNodeSeparateXYZ"); tc = N.new("ShaderNodeTexCoord"); Lk.new(tc.outputs["Object"], pz.inputs[0])
        paint = _math(nt, "MULTIPLY", paint, _band(nt, pz.outputs["Z"], -1.0, 1.05, 0.05))
    if kind in ("bus", "auto", "truck", "rider"):
        paint = _math(nt, "MULTIPLY", paint, 0.0)                  # real liveries and clothes: no recolouring
    lum = _math(nt, "DIVIDE", Vv, 0.93)
    repaint = N.new("ShaderNodeMix"); repaint.data_type = "RGBA"; repaint.blend_type = "MULTIPLY"; repaint.inputs[0].default_value = 1.0
    cl = N.new("ShaderNodeCombineColor"); Lk.new(lum, cl.inputs[0]); Lk.new(lum, cl.inputs[1]); Lk.new(lum, cl.inputs[2])
    Lk.new(tint, repaint.inputs[6]); Lk.new(cl.outputs[0], repaint.inputs[7])
    base = _mixc(nt, paint, col, repaint.outputs[2])
    glass = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", _band(nt, Hh, 0.47, 0.75, 0.03), _band(nt, Ss, 0.12, 1.5, 0.04)), _band(nt, Vv, -1.0, 0.42, 0.05))
    dark = _band(nt, Vv, -1.0, 0.22, 0.05)
    if kind == "two_wheeler":                                      # no windows; the helmet and visor are glossy instead
        glass = _math(nt, "MULTIPLY", dark, _band(nt, pz.outputs["Z"], 1.22, 9.0, 0.04))
    elif kind == "rider":                                          # the helmet shell and visor glossy (object coords after rider_join: on the bike)
        rz_ = N.new("ShaderNodeSeparateXYZ"); rtc = N.new("ShaderNodeTexCoord"); Lk.new(rtc.outputs["Object"], rz_.inputs[0])
        glass = _math(nt, "MULTIPLY", dark, _band(nt, rz_.outputs["Z"], float(os.environ.get("KIT_HELMET_Z", "1.28")), 9.0, 0.04))
    elif kind in ("truck", "bus"):                                 # glass only in the window band (a blue-grey box or blue panels are paint)
        oz = N.new("ShaderNodeSeparateXYZ"); tco = N.new("ShaderNodeTexCoord"); Lk.new(tco.outputs["Object"], oz.inputs[0])
        if kind == "bus": glass = _math(nt, "MULTIPLY", glass, _band(nt, oz.outputs["Z"], 1.25, 2.95, 0.05))
        else: glass = _math(nt, "MULTIPLY", glass, _math(nt, "MULTIPLY", _band(nt, oz.outputs["Z"], 1.35, 2.75, 0.05), _band(nt, oz.outputs["X"], float(os.environ.get("KIT_CAB_X", "1.4")), 99.0, 0.05)))
    red = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", _math(nt, "MAXIMUM", _band(nt, Hh, -1.0, 0.035, 0.015), _band(nt, Hh, 0.955, 2.0, 0.015)),
                                                   _band(nt, Ss, 0.55, 1.5, 0.06)), _band(nt, Vv, 0.35, 2.0, 0.06))
    if kind == "rider": red = _math(nt, "MULTIPLY", red, 0.0)                # clothes never glow like a tail lamp
    wet = N.new("ShaderNodeValue"); wet.name = wet.label = "ACV_wet"; wet.outputs[0].default_value = 0.0
    lamps = N.new("ShaderNodeValue"); lamps.name = lamps.label = "ACV_lamps"; lamps.outputs[0].default_value = 0.0
    rough = _mixf(nt, dark, 0.62, 0.7)
    rough = _mixf(nt, paint, rough, 0.3 if kind != "bus" else 0.42)
    if kind in ("bus", "auto", "truck"):
        rough = _mixf(nt, _band(nt, Vv, 0.3, 2.0, 0.08), rough, 0.4)
    rough = _mixf(nt, glass, rough, 0.05)
    rough = _mixf(nt, red, rough, 0.2)
    rough = _math(nt, "MULTIPLY", rough, _math(nt, "SUBTRACT", 1.0, _math(nt, "MULTIPLY", wet.outputs[0], 0.55)))
    wla = N.new("ShaderNodeAttribute"); wla.attribute_name = "well"; wla.attribute_type = "GEOMETRY"
    base = _mixc(nt, wla.outputs["Fac"], base, lin("#121314")); rough = _mixf(nt, wla.outputs["Fac"], rough, 0.85)
    Lk.new(base, B.inputs["Base Color"]); Lk.new(rough, B.inputs["Roughness"])
    Lk.new(_mixf(nt, paint, 0.0, 0.18), B.inputs["Metallic"])
    coat = _math(nt, "MAXIMUM", _math(nt, "MULTIPLY", paint, 0.45 if kind != "bus" else 0.15), _math(nt, "MULTIPLY", glass, 0.6))
    Lk.new(_math(nt, "ADD", coat, _math(nt, "MULTIPLY", wet.outputs[0], 0.35)), B.inputs["Coat Weight"]); B.inputs["Coat Roughness"].default_value = 0.1
    Lk.new(_mixf(nt, glass, 0.5, 0.75), B.inputs["Specular IOR Level"])
    B.inputs["Emission Color"].default_value = (1.0, 0.05, 0.03, 1.0)
    Lk.new(_math(nt, "MULTIPLY", red, lamps.outputs[0]), B.inputs["Emission Strength"])
    m["acv_kit"] = "k2"
    return m


def solid(name, hexs, rough=0.5, metal=0.0, coat=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; B = m.node_tree.nodes["Principled BSDF"]
    B.inputs["Base Color"].default_value = (*lin(hexs), 1); B.inputs["Roughness"].default_value = rough
    B.inputs["Metallic"].default_value = metal; B.inputs["Coat Weight"].default_value = coat
    return m


def _cyl(name, r, depth, seg=40):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r, depth=depth)
    bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(math.radians(90), 4, "X"))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


# ------------------------------------------------------------------ build
def build(js_path, name, coll, kind="car", tyre_w=None, front_single=False, tyre_r=None):
    """tyre_r: the real tyre radius in m; the traced circle also takes in the wheel arch, so it stays the arch cut-out only"""
    J = json.load(open(js_path)); base = os.path.dirname(os.path.abspath(js_path))
    sheet = next((c for c in (J["sheet"], os.path.join(base, J["sheet"]), os.path.join(base, "gpt_sheets", os.path.basename(J["sheet"])),
                               os.path.join(base, "gpt_sheets", "keyed", os.path.basename(J["sheet"]))) if os.path.exists(c)), J["sheet"])
    img = bpy.data.images.load(os.path.abspath(sheet), check_existing=True); img.alpha_mode = "STRAIGHT"
    mat = sheet_material(name + "_paint", img, kind)
    rub = solid("ACV_k2_rubber", "#1f2120", 0.78)
    bm = bmesh.new(); bm.from_mesh(hull_mesh(J, name, coll))
    for f in bm.faces: f.material_index = 0
    if not J.get("keep_wheels") and J["wheels"]:        # the inside of each wheel arch: a dark well (it took the roof's paint from the top view)
        wl_ = bm.faces.layers.float.new("well"); nwl = 0
        for f in bm.faces:
            c = f.calc_center_median()
            for wh in J["wheels"]:
                if abs(f.normal.y) < 0.7 and (c.x - wh["x"]) ** 2 + (c.z - wh["r"]) ** 2 < (wh["r"] + 0.08) ** 2: f[wl_] = 1.0; nwl += 1; break
    if not J.get("keep_wheels") and J["wheels"]:
        tw = tyre_w or {"car": 0.2, "bus": 0.3, "truck": 0.28, "auto": 0.13}.get(kind, 0.2)
        track = J["width_m"] - tw * 1.05; xf = max(w_["x"] for w_ in J["wheels"])
        for wh in J["wheels"]:
            rt = min(wh["r"], tyre_r) if tyre_r else wh["r"]                  # on the road: the tyre touches it
            for y in ([0.0] if (front_single and wh["x"] == xf) else [track / 2, -track / 2]):
                tb = bmesh.new()
                bmesh.ops.create_cone(tb, cap_ends=True, cap_tris=False, segments=40, radius1=rt, radius2=rt, depth=tw)
                bmesh.ops.rotate(tb, verts=tb.verts, matrix=Matrix.Rotation(math.radians(90), 4, "X"))
                bmesh.ops.translate(tb, vec=Vector((wh["x"], y, rt)), verts=tb.verts)
                tb.normal_update()
                for f in tb.faces: f.material_index = 0 if abs(f.normal.y) > 0.9 else 1    # the outer caps carry the painted rim
                tm = bpy.data.meshes.new("tmp"); tb.to_mesh(tm); tb.free(); bm.from_mesh(tm); bpy.data.meshes.remove(tm)
        for wh in J["wheels"]:                              # a dark block between each pair of tyres: no looking through the arches
            ra = min(wh["r"], (tyre_r or wh["r"]) + 0.12); inner = max(track - tw * 1.1, 0.2)
            tb = bmesh.new(); bmesh.ops.create_cube(tb, size=1.0)
            bmesh.ops.scale(tb, vec=Vector((2 * ra, inner, 2 * ra - 0.1)), verts=tb.verts)
            bmesh.ops.translate(tb, vec=Vector((wh["x"], 0.0, ra + 0.05)), verts=tb.verts)
            for f in tb.faces: f.material_index = 1
            tm = bpy.data.meshes.new("tmp"); tb.to_mesh(tm); tb.free(); bm.from_mesh(tm); bpy.data.meshes.remove(tm)
    out = bpy.data.meshes.new(name); bm.to_mesh(out); bm.free()
    out.materials.append(mat); out.materials.append(rub)
    add_view_uvs(out, J)
    for p_ in out.polygons: p_.use_smooth = True
    try: out.set_sharp_from_angle(angle=math.radians(80 if kind == "rider" else 38))   # a carved helmet: soft ridges
    except Exception as e: print("sharp by angle:", e)
    for m_ in list(bpy.data.meshes):
        if m_.name.startswith(name + "_hull") and m_.users == 0: bpy.data.meshes.remove(m_)
    ob = bpy.data.objects.new(name, out); coll.objects.link(ob)
    ob["acv_kind"] = kind; ob["acv_len"] = J["length_m"]
    return ob
