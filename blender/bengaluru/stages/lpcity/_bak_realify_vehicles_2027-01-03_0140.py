"""realify_vehicles.py: close-up vehicles (kit v2) near the camera; run from realify.py when RF_VEH=1 (PC, 2 Jan 2027).

User, 2 Jan: "Fix the bikes, and cars or any buses. they need textures properly" and "The textures of details for the
vehicles are only needed for close up shots, we can skip that for ariel shots."
So each junction traffic kind keeps its simple GPT_veh_* template far away, and within RF_VEH_R metres of the camera
(default 70) its points instance the kit's detailed variants instead (assets/vehicles/kit_v2, newest
ACV_vehicle_kit_v2_*.blend), each with a real car colour (instance attribute "vcol", read by the kit's paint shader).
The variant and colour of a vehicle come from its position, so the stills of one move (same frame) agree.
Env: RF_VEH_R (metres), RF_VEH_KIT (a kit .blend to use instead of the newest).
"""
import bpy, os, glob

_R = float(os.environ.get("RF_VEH_R", "70"))
_here = os.path.dirname(os.path.abspath(__file__))
_kits = sorted(glob.glob(os.path.join(_here, "..", "assets", "vehicles", "kit_v2", "ACV_vehicle_kit_v2_*.blend")))
_kit = os.environ.get("RF_VEH_KIT") or (_kits[-1] if _kits else None)
# the paint of Bengaluru's cars (most are white, silver and grey), weights as shares of the traffic
_PALETTE = [("#EDEDEA", 0.30), ("#B9BDC0", 0.20), ("#6E7276", 0.13), ("#1E2022", 0.10), ("#8E1F1F", 0.08),
            ("#2E3F5C", 0.07), ("#C9C2B0", 0.07), ("#4A5A48", 0.05)]


def _lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)


def _sock(node, ident, out=False):
    for s in (node.outputs if out else node.inputs):
        if s.identifier == ident: return s
    raise KeyError(ident)


if not _kit:
    print("realify_vehicles: no kit v2 found, skipped", flush=True)
else:
    with bpy.data.libraries.load(_kit, link=False) as (_src, _dst):
        _dst.collections = [c for c in _src.collections if c.startswith("ACV_k2_")]
    _kc = {c.name: c for c in _dst.collections if c is not None}
    _root = _kc.get("ACV_k2_kit")
    if _root and _root.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(_root)
    for _c in _kc.values():
        for _o in _c.objects: _o.hide_render = True; _o.location.z = -5000.0
    _cam = bpy.context.scene.camera; _done = []
    # ---- wheels on the road (user, 2 Jan: "The wheels of the vehicles aren't touching the road, check for all") ----
    # The traffic points float about 8 cm over the junction road (some up to 40 cm off), and the vehicles only turned
    # left and right. Each point near a camera is set down on the highest real surface under its wheels (road, deck,
    # ground) and gets a pitch and a roll from its axles, so every wheel touches. The kit's vehicles point along +X
    # with their lowest point at the origin.
    import math as _m, numpy as _np
    from mathutils import Vector as _V
    _scn = bpy.context.scene; _dgw = bpy.context.evaluated_depsgraph_get()
    _cams = []
    if os.environ.get("RF_MOVE"):
        _smw = {"__name__": "silk_moves"}; exec(open(os.path.join(_here, "silk_moves.py"), encoding="utf-8").read(), _smw)
        _c0 = globals().get("c0") or _V((0, 0, 0))
        for _mv in os.environ["RF_MOVE"].split(","):
            for _t in [float(x) for x in os.environ.get("RF_TS", "0,0.5,1").split(",")]:
                _cams.append(_np.array(_c0 + _smw["pose"](_mv, _t)[0]))
    else:
        _cams.append(_np.array(_cam.matrix_world.translation))
    _cams = _np.array(_cams)
    _surf = [o for o in _scn.objects if o.type == "MESH" and (o.name.startswith("ACV_road_") or o.name in ("ACV_junction_roads", "ACV_flyovers", "ACV_terrain"))]
    _surf_inv = [(o, o.matrix_world.inverted()) for o in _surf]
    def _ground_z(x, y, z):
        """the surface under (x, y) nearest the road level the point was made for (about 8 cm under it), from 2 m over it to
        3 m under it (realify_ground may have laid the road a little higher or lower); None if nothing there"""
        best = None; ter = None
        for o, mi in _surf_inv:
            ok, loc, nor, idx = o.ray_cast(mi @ _V((x, y, z + 2.0)), (mi.to_3x3() @ _V((0, 0, -1))).normalized(), distance=5.0, depsgraph=_dgw)
            if ok:
                zz = (o.matrix_world @ loc).z
                if o.name == "ACV_terrain": ter = zz; continue                 # the ground lies under the road: a road wins
                if best is None or abs(zz - (z - 0.08)) < abs(best - (z - 0.08)): best = zz
        if best is None or (ter is not None and ter > best + 0.03): return ter          # no road, or the road is under the ground
        return best
    # wheel contact points per kind: half wheelbase (front, rear) and half track along +Y
    _AX = {"scooter": (0.60, 0.55, 0.0), "motorbike": (0.62, 0.55, 0.0), "auto": (0.95, 0.92, 0.55), "hatchback": (1.21, 1.29, 0.72),
           "sedan": (1.26, 1.26, 0.72), "suv": (1.46, 1.46, 0.78), "bus": (3.35, 2.8, 0.95), "truck": (2.4, 2.07, 0.95)}   # measured on the kit
    _fr0 = float(_scn.frame_current); _nset = 0; _dz = []
    for _o in list(_scn.objects):
        if not _o.name.startswith("ACV_junction_") or _o.type != "MESH" or "fr" not in _o.data.attributes: continue
        _kind = _o.name[len("ACV_junction_"):]; _ax = _AX.get(_kind)
        if _ax is None: continue
        _me = _o.data; _n = len(_me.vertices); _mw = _np.array(_o.matrix_world); _mwi = _np.linalg.inv(_mw)
        _fr = _np.empty(_n, _np.float32); _me.attributes["fr"].data.foreach_get("value", _fr)
        _an = _np.empty(_n, _np.float32); _me.attributes["ang"].data.foreach_get("value", _an)
        _p = _np.empty(_n * 3, _np.float32); _me.attributes["position"].data.foreach_get("vector", _p); _p = _p.reshape(-1, 3)
        _w = (_np.c_[_p, _np.ones(_n)] @ _mw.T)[:, :3]
        _near = _np.min(_np.linalg.norm(_w[None, :, :2] - _cams[:, None, :2], axis=2), axis=0) < max(_R + 15, float(os.environ.get("RF_SEAT_R", "300")))
        _sel = _np.nonzero(_near & (_np.abs(_fr - _fr0) < 0.5))[0]
        _pitch = _np.zeros(_n, _np.float32); _roll = _np.zeros(_n, _np.float32)
        if "pitch" in _me.attributes: _me.attributes["pitch"].data.foreach_get("value", _pitch)
        if "roll" in _me.attributes: _me.attributes["roll"].data.foreach_get("value", _roll)
        for i in _sel:
            x, y, z = _w[i]; a = float(_an[i]); fx, fy = _m.cos(a), _m.sin(a); lx, ly = -fy, fx
            hf, hr, ht = _ax
            zs = {}
            for key, (df, dl) in {"fl": (hf, ht), "fr": (hf, -ht), "rl": (-hr, ht), "rr": (-hr, -ht)}.items():
                zs[key] = _ground_z(x + fx * df + lx * dl, y + fy * df + ly * dl, z)
            got = [v for v in zs.values() if v is not None]
            if not got: continue
            med = float(_np.median(got)); thr = 0.06 * (hf + hr) + 0.05             # a wheel far off the others hit a kerb or a gap
            for key in zs:
                if zs[key] is None or abs(zs[key] - med) > thr: zs[key] = med
            zf = (zs["fl"] + zs["fr"]) / 2; zr = (zs["rl"] + zs["rr"]) / 2
            zl = (zs["fl"] + zs["rl"]) / 2; zrt = (zs["fr"] + zs["rr"]) / 2
            th = -_m.atan2(zf - zr, hf + hr)                              # nose up when the front is higher (rotation about +Y)
            ph = _m.atan2(zl - zrt, 2 * ht) if ht > 0 else 0.0            # left side up when the left is higher (about +X)
            zc = zr + (zf - zr) * hr / (hf + hr)                          # the road under the origin, on the line through both axles
            _dz.append(z - zc); _w[i, 2] = zc; _pitch[i] = th; _roll[i] = ph; _nset += 1
        _p = (_np.c_[_w, _np.ones(_n)] @ _mwi.T)[:, :3].astype(_np.float32)
        _me.attributes["position"].data.foreach_set("vector", _p.ravel())
        for nm_, arr in (("pitch", _pitch), ("roll", _roll)):
            at = _me.attributes.get(nm_) or _me.attributes.new(nm_, "FLOAT", "POINT"); at.data.foreach_set("value", arr)
        _me.update()
        # the node group reads them into the rotation (X = roll, Y = pitch, Z = heading as before)
        _ngw = bpy.data.node_groups.get("ACV_junction_%s_gn" % _kind)
        if _ngw and "Combine XYZ" in _ngw.nodes and not _ngw.nodes["Combine XYZ"].inputs["X"].is_linked:
            for nm_, sock in (("roll", "X"), ("pitch", "Y")):
                na = _ngw.nodes.new("GeometryNodeInputNamedAttribute"); na.data_type = "FLOAT"; na.inputs["Name"].default_value = nm_
                _ngw.links.new(na.outputs[0], _ngw.nodes["Combine XYZ"].inputs[sock])
    if _dz:
        _dz = _np.array(_dz); print("realify_vehicles: %d vehicles set on the road; they floated %.3f m on average (%.3f to %.3f)" % (_nset, _dz.mean(), _dz.min(), _dz.max()), flush=True)
    for _o in list(bpy.context.scene.objects):
        if not _o.name.startswith("ACV_junction_") or _o.type != "MESH" or not _o.modifiers: continue
        _kind = _o.name[len("ACV_junction_"):]
        _col = _kc.get("ACV_k2_" + _kind)
        _ng = bpy.data.node_groups.get("ACV_junction_%s_gn" % _kind)
        if not _col or not len(_col.all_objects) or not _ng or "Instance on Points" not in _ng.nodes: continue
        nt = _ng.nodes; lk = _ng.links
        dg = nt["Delete Geometry"]; iop = nt["Instance on Points"]; go = nt["Group Output"]; rot = nt["Euler to Rotation"]
        ci = nt.new("GeometryNodeObjectInfo"); ci.inputs["Object"].default_value = _cam; ci.transform_space = "RELATIVE"
        pos = nt.new("GeometryNodeInputPosition")
        dist = nt.new("ShaderNodeVectorMath"); dist.operation = "DISTANCE"
        lk.new(pos.outputs[0], dist.inputs[0]); lk.new(ci.outputs["Location"], dist.inputs[1])
        cmp = nt.new("FunctionNodeCompare"); cmp.data_type = "FLOAT"; cmp.operation = "LESS_THAN"
        lk.new(_sock(dist, "Value", out=True), cmp.inputs["A"]); cmp.inputs["B"].default_value = _R
        sep = nt.new("GeometryNodeSeparateGeometry"); sep.domain = "POINT"
        lk.new(dg.outputs[0], sep.inputs["Geometry"]); lk.new(cmp.outputs[0], sep.inputs["Selection"])
        lk.new(sep.outputs["Inverted"], iop.inputs["Points"])                    # far: the simple template, as before
        # a stable id per vehicle from where it stands (same frame -> same id in every still of a move)
        sx = nt.new("ShaderNodeSeparateXYZ"); lk.new(pos.outputs[0], sx.inputs[0])
        m1 = nt.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; lk.new(sx.outputs["X"], m1.inputs[0]); m1.inputs[1].default_value = 4.0
        f1 = nt.new("ShaderNodeMath"); f1.operation = "FLOOR"; lk.new(m1.outputs[0], f1.inputs[0])
        m2 = nt.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; lk.new(sx.outputs["Y"], m2.inputs[0]); m2.inputs[1].default_value = 4.0
        f2 = nt.new("ShaderNodeMath"); f2.operation = "FLOOR"; lk.new(m2.outputs[0], f2.inputs[0])
        ma = nt.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"; lk.new(f1.outputs[0], ma.inputs[0]); ma.inputs[1].default_value = 9973.0
        lk.new(f2.outputs[0], ma.inputs[2])
        fi = nt.new("FunctionNodeFloatToInt"); fi.rounding_mode = "ROUND"; lk.new(ma.outputs[0], fi.inputs[0])
        cinfo = nt.new("GeometryNodeCollectionInfo"); cinfo.transform_space = "ORIGINAL"
        cinfo.inputs["Collection"].default_value = _col
        cinfo.inputs["Separate Children"].default_value = True; cinfo.inputs["Reset Children"].default_value = True
        iop2 = nt.new("GeometryNodeInstanceOnPoints")
        lk.new(sep.outputs["Selection"], iop2.inputs["Points"]); lk.new(cinfo.outputs[0], iop2.inputs["Instance"])
        lk.new(rot.outputs[0], iop2.inputs["Rotation"]); iop2.inputs["Pick Instance"].default_value = True
        rv = nt.new("FunctionNodeRandomValue"); rv.data_type = "INT"
        _sock(rv, "Min").default_value = 0; _sock(rv, "Max").default_value = max(0, len(_col.all_objects) - 1)
        _sock(rv, "Seed").default_value = 11; lk.new(fi.outputs[0], _sock(rv, "ID"))
        lk.new(_sock(rv, "Value", out=True), iop2.inputs["Instance Index"])
        rc = nt.new("FunctionNodeRandomValue"); rc.data_type = "FLOAT"
        _sock(rc, "Seed").default_value = 29; lk.new(fi.outputs[0], _sock(rc, "ID"))
        ramp = nt.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = "CONSTANT"
        els = ramp.color_ramp.elements; acc = 0.0
        while len(els) < len(_PALETTE): els.new(0.5)
        for (hx, wgt), el in zip(_PALETTE, els):
            el.position = acc; el.color = (*_lin(hx), 1.0); acc += wgt
        lk.new(_sock(rc, "Value", out=True), ramp.inputs[0])
        st = nt.new("GeometryNodeStoreNamedAttribute"); st.data_type = "FLOAT_COLOR"; st.domain = "INSTANCE"
        st.inputs["Name"].default_value = "vcol"
        lk.new(iop2.outputs[0], st.inputs["Geometry"]); lk.new(ramp.outputs["Color"], st.inputs["Value"])
        jn = nt.new("GeometryNodeJoinGeometry")
        for l in list(go.inputs[0].links): lk.remove(l)
        lk.new(iop.outputs[0], jn.inputs[0]); lk.new(st.outputs[0], jn.inputs[0]); lk.new(jn.outputs[0], go.inputs[0])
        _done.append("%s(%d)" % (_kind, len(_col.all_objects)))
    # night: tail lamps glow and everything is wet; a rainy day: wet, brake lights dimmer; a dry day: no lamps
    _wet = float(globals().get("WET", 0.0)); _night = bool(globals().get("NIGHT", False))
    for _m in bpy.data.materials:
        if _m.get("acv_kit") == "k2" and _m.node_tree:
            if "ACV_wet" in _m.node_tree.nodes: _m.node_tree.nodes["ACV_wet"].outputs[0].default_value = max(_wet, 0.0)
            if "ACV_lamps" in _m.node_tree.nodes: _m.node_tree.nodes["ACV_lamps"].outputs[0].default_value = 6.0 if _night else (2.0 if globals().get("RAINDAY") else 0.0)   # a rainy day: brake lights in the jam
    print("realify_vehicles: kit", os.path.basename(_kit), "within %.0f m of the camera for" % _R, ", ".join(_done) or "nothing", flush=True)
