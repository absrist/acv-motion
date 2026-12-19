"""Vehicles for the Veerappan reconstructions, built from ChatGPT turnaround sheets (Blender 5.3, PC, 2026-12-19).

van_profile.py traces a sheet (front | left side | rear | top, transparent PNG) into JSON: the side outline in metres with
the wheels and roof light bar cut out, the wheels, the light bar and each view's box and scale. build_vehicle() extrudes
that outline to the body width, paints it with the four views (blueprint box projection, so every door line, window,
curtain and lamp of the sheet sits on the model), adds real wheels, light bar, mirrors and lamps, and rounds every edge a
little (user, 2026-12-19 23:15: "a very tiny about of rounded edges, very tiny and subtle").

    import amb_vehicle as AV
    van = AV.build_vehicle("van_profile.json", "ACV_ambulance", coll, lamps=..., mirrors=..., lightbar_w=0.96)
    van.location = (x, y, 0); van.rotation_euler.z = heading
"""
import bpy, bmesh, json, math, os
from mathutils import Matrix, Vector


def lin(hexs):
    c = [int(hexs[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)


def solid(name, hexs, rough=0.5, metal=0.0, spec=0.5, coat=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; B = m.node_tree.nodes["Principled BSDF"]
    B.inputs["Base Color"].default_value = (*lin(hexs), 1); B.inputs["Roughness"].default_value = rough
    B.inputs["Metallic"].default_value = metal; B.inputs["Specular IOR Level"].default_value = spec
    B.inputs["Coat Weight"].default_value = coat
    return m


def emit(name, hexs, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n_ in list(N): N.remove(n_)
    o = N.new("ShaderNodeOutputMaterial"); e = N.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*lin(hexs), 1); e.inputs["Strength"].default_value = strength
    L.new(e.outputs[0], o.inputs["Surface"])
    return m


def blueprint_mat(name, img, white="#e5e3dc", rough=0.36, coat=0.25):
    """the sheet's four views as paint; where the sheet is transparent (edges), plain body white"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    B = N["Principled BSDF"]
    tx = N.new("ShaderNodeTexImage"); tx.image = img; tx.interpolation = "Cubic"; tx.extension = "EXTEND"
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*lin(white), 1)
    L.new(tx.outputs["Alpha"], mx.inputs[0]); L.new(tx.outputs["Color"], mx.inputs[7])
    L.new(mx.outputs[2], B.inputs["Base Color"])
    B.inputs["Roughness"].default_value = rough
    B.inputs["Coat Weight"].default_value = coat; B.inputs["Coat Roughness"].default_value = 0.18
    return m


def _obj(name, me, coll, parent):
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob); ob.parent = parent
    return ob


def _round(ob, width, segments=3, angle=30.0, harden=True):
    bv = ob.modifiers.new("ACV_round", "BEVEL"); bv.width = width; bv.segments = segments
    bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(angle); bv.use_clamp_overlap = True
    bv.harden_normals = harden
    return bv


def _box_mesh(name, c, size, mats):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts); bmesh.ops.translate(bm, vec=Vector(c), verts=bm.verts)
    me = bpy.data.meshes.new(name)
    for m_ in mats: me.materials.append(m_)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me


def _cyl_mesh(name, r, depth, mats, seg=48, axis="Y"):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r, depth=depth)
    if axis == "Y": bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(math.radians(90), 4, "X"))
    elif axis == "X": bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(math.radians(90), 4, "Y"))
    me = bpy.data.meshes.new(name)
    for m_ in mats: me.materials.append(m_)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me


def build_vehicle(js_path, name, coll, body_white="#e5e3dc", tyre_w=0.21, track=None, dual_rear=False, wheel_r=None,
                  lamps=None, mirrors=None, lightbar_w=None, bevel=0.035, extra_dark_below=None):
    """lamps: dict(z=, y=, r=, strength=, spot_w=, colour=) headlamps on the front face (None = unlit vehicle)
    mirrors: dict(x=, z=, h=, l=) mirror heads (metres, vehicle frame: X forward, Y left, Z up, origin on the ground at
    the middle of the outline)"""
    J = json.load(open(js_path)); base = os.path.dirname(os.path.abspath(js_path))
    sheet = J["sheet"] if os.path.isabs(J["sheet"]) else os.path.join(base, J["sheet"])
    img = bpy.data.images.load(sheet, check_existing=True); img.alpha_mode = "STRAIGHT"
    IW, IH = J["img_w"], J["img_h"]; S = J["side_scale"]; Wb = J["width_m"]; hw = Wb / 2.0; Lh = J["length_m"] / 2.0
    sx0 = J["side"]["front_px"]; wpx = J["side"]["w_px"]; gpx = J["side"]["ground_px"]
    F, R, T = J["front"], J["rear"], J["top"]

    root = bpy.data.objects.new(name, None); coll.objects.link(root); root.empty_display_size = 1.0
    paint = blueprint_mat(name + "_paint", img, body_white)
    dark = solid("ACV_veh_underbody", "#1d201f", 0.85)
    rubber = solid("ACV_veh_rubber", "#232524", 0.82, spec=0.35)
    steel = solid("ACV_veh_steel_rim", "#a8aaa5", 0.4, metal=0.6)
    black = solid("ACV_veh_black_plastic", "#2b2d2c", 0.55)

    # ---- body: the side outline, extruded to the body width
    prof = J["profile"]; arch = J["arch"]; n = len(prof)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    Lv = [bm.verts.new((x, +hw, z)) for x, z in prof]; Rv = [bm.verts.new((x, -hw, z)) for x, z in prof]
    bm.faces.new(Lv); bm.faces.new(Rv[::-1])
    strip = {}
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((Lv[i], Lv[j], Rv[j], Rv[i])); strip[f] = (i, j)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))

    def uv_for(co, nrm):
        ax = max(range(3), key=lambda k: abs(nrm[k])); X, Y, Z = co
        if ax == 1: px, py = sx0 + wpx / 2.0 - X / S, gpx - Z / S
        elif ax == 0 and nrm[0] > 0: px, py = F["cx_px"] + Y / F["scale"], F["ground_px"] - Z / F["scale"]
        elif ax == 0: px, py = R["cx_px"] - Y / R["scale"], R["ground_px"] - Z / R["scale"]
        elif nrm[2] > 0: px, py = T["cx_px"] + Y / T["scale"], T["front_px"] - (Lh - X) / T["scale"]
        else: return (0.0, 0.0)
        return (px / IW, 1.0 - py / IH)

    for f in bm.faces:
        if f in strip:
            i, j = strip[f]
            if (arch[i] and arch[j]) or f.normal.z < -0.6: f.material_index = 1
        for lp in f.loops: lp[uvl].uv = uv_for(lp.vert.co, f.normal)
    me = bpy.data.meshes.new(name + "_body"); me.materials.append(paint); me.materials.append(dark)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    body = _obj(name + "_body", me, coll, root); _round(body, bevel, 4)

    # ---- wheels: tyre with a rounded shoulder, steel rim, hub
    trk = track if track else Wb - 0.30
    rr = wheel_r if wheel_r else sum(w_["r"] for w_ in J["wheels"]) / len(J["wheels"])
    for k, w_ in enumerate(J["wheels"]):
        ys = []
        for sgn in (1, -1):
            if dual_rear and k > 0: ys += [sgn * (trk / 2 - tyre_w * 0.52), sgn * (trk / 2 + tyre_w * 0.52)]
            else: ys.append(sgn * trk / 2)
        for y in ys:
            t = _obj(f"{name}_tyre_{k}", _cyl_mesh(f"{name}_tyre", rr, tyre_w, [rubber]), coll, root)
            t.location = (w_["x"], y, rr); _round(t, min(0.06, rr * 0.16), 4, 25.0)
            outer = 1 if y > 0 else -1
            if not (dual_rear and k > 0 and abs(y) < trk / 2):
                rim = _obj(f"{name}_rim_{k}", _cyl_mesh(f"{name}_rim", rr * 0.58, 0.03, [steel]), coll, root)
                rim.location = (w_["x"], y + outer * (tyre_w / 2 - 0.009), rr); _round(rim, 0.012, 2)
                hub = _obj(f"{name}_hub_{k}", _cyl_mesh(f"{name}_hub", rr * 0.17, 0.05, [steel], seg=24), coll, root)
                hub.location = (w_["x"], y + outer * (tyre_w / 2 + 0.004), rr); _round(hub, 0.008, 2)

    # ---- roof light bar (unlit)
    if lightbar_w and J.get("light"):
        lb = J["light"]; cx = (lb["x0"] + lb["x1"]) / 2; ln = lb["x1"] - lb["x0"]; z0 = lb["z0"]; hz = lb["z1"] - lb["z0"]
        lens = solid("ACV_veh_lightbar_lens", "#9fb3b0", 0.25, spec=0.6)
        b1 = _obj(name + "_lightbar_base", _box_mesh(name + "_lb_base", (cx, 0, z0 + hz * 0.22), (ln, lightbar_w, hz * 0.44), [black]), coll, root)
        b2 = _obj(name + "_lightbar_lens", _box_mesh(name + "_lb_lens", (cx, 0, z0 + hz * 0.66), (ln * 0.94, lightbar_w * 0.98, hz * 0.62), [lens]), coll, root)
        _round(b1, 0.012, 2); _round(b2, 0.03, 3)

    # ---- mirrors on short arms
    if mirrors:
        for sgn in (1, -1):
            yc = sgn * (hw + 0.10)
            hd = _obj(f"{name}_mirror", _box_mesh(name + "_mirror", (mirrors["x"], yc, mirrors["z"]),
                                                  (mirrors["l"], 0.06, mirrors["h"]), [black]), coll, root)
            _round(hd, 0.015, 2)
            arm = _obj(f"{name}_mirror_arm", _box_mesh(name + "_marm", (mirrors["x"] + 0.02, sgn * (hw + 0.045), mirrors["z"] - mirrors["h"] * 0.32),
                                                       (0.03, 0.10, 0.03), [black]), coll, root)

    # ---- headlamps: glowing lenses on the front face + spot lights for the beams
    if lamps:
        band = [x for x, z in prof if abs(z - lamps["z"]) < 0.12]
        xf = max(band) if band else Lh
        lens_m = emit(name + "_headlamp", lamps.get("lens_colour", "#ffe7c4"), lamps.get("lens_strength", 40.0))
        for sgn in (1, -1):
            d_ = _obj(f"{name}_headlamp", _cyl_mesh(name + "_hl", lamps["r"], 0.02, [lens_m], seg=32, axis="X"), coll, root)
            d_.location = (xf + 0.004, sgn * lamps["y"], lamps["z"])
            ld = bpy.data.lights.new(f"{name}_beam", "SPOT"); ld.energy = lamps.get("strength", 180.0)
            ld.color = lamps.get("colour", (1.0, 0.86, 0.66)); ld.spot_size = math.radians(lamps.get("spot_deg", 58.0))
            ld.spot_blend = lamps.get("blend", 0.45); ld.shadow_soft_size = 0.05
            lo = bpy.data.objects.new(f"{name}_beam", ld); coll.objects.link(lo); lo.parent = root
            lo.location = (xf + 0.06, sgn * lamps["y"], lamps["z"])
            lo.rotation_euler = (0.0, math.radians(-90 + lamps.get("tilt_deg", 3.5)), math.radians(sgn * -lamps.get("toe_deg", 1.5)))
    return root
