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
