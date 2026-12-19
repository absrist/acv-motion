"""Veerappan cold open, scene 7 (and Chapter XII): the flash-forward to the night of 18 October 2004 near Papparapatti,
Dharmapuri district (Blender 5.3, PC, 2026-12-19). Official account: the fake ambulance stops on a dark village road, a
lorry across the road ahead. Rain or not is disputed, so the road is dry (with a pinch of gloss, user 23:45).

  blender -b --factory-startup --python build_road_v1.py -- [out.blend]
  stills:  blender -b road/road_v1.blend --python ../kidnap/render_farm.py -- <out.png> camA [W H samples]

Look: two-tone (Frame Rules 2026-12-19 22:24), low-poly minimal with realistic textures (23:40), tiny rounded edges
(23:15). ChatGPT look frame: 03 Storyboard/GPT References/08 Ambulance flash-forward (two-tone). Vehicles from ChatGPT
turnaround sheets via van_profile.py + amb_vehicle.py. Trees, leaf cards and bark come from the farm scene
(kidnap/farm/farm_v1.blend, appended). Moon: 4 days after the 14 Oct 2004 new moon (solar eclipse day), so the thin
crescent had set by ~21:30; only faint skylight at ~22:15.
"""
import bpy, bmesh, math, os, random, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import amb_vehicle as AV

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUTB = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "road", "road_v1.blend")
FARM = os.path.join(HERE, "..", "kidnap", "farm", "farm_v1.blend")
rng = np.random.default_rng(18102004); random.seed(18102004)
lin, solid = AV.lin, AV.solid

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene; col = scn.collection; vl = scn.view_layers[0]


def new_obj(name, data, coll=None):
    ob = bpy.data.objects.new(name, data); (coll or col).objects.link(ob)
    return ob


def noise(N, L, vec, scale, detail=3.0, rough=0.55):
    n_ = N.new("ShaderNodeTexNoise"); n_.inputs["Scale"].default_value = scale
    n_.inputs["Detail"].default_value = detail; n_.inputs["Roughness"].default_value = rough
    if vec is not None: L.new(vec, n_.inputs["Vector"])
    return n_


def maprange(N, L, a, b, c, e, src):
    n_ = N.new("ShaderNodeMapRange"); n_.clamp = True
    for k, v in zip(("From Min", "From Max", "To Min", "To Max"), (a, b, c, e)): n_.inputs[k].default_value = v
    L.new(src, n_.inputs["Value"])
    return n_.outputs["Result"]


def ramp(N, L, src, stops):
    r_ = N.new("ShaderNodeValToRGB"); cr = r_.color_ramp
    cr.elements[0].position = stops[0][0]; cr.elements[0].color = (*lin(stops[0][1]), 1)
    cr.elements[1].position = stops[-1][0]; cr.elements[1].color = (*lin(stops[-1][1]), 1)
    for p_, h_ in stops[1:-1]:
        e = cr.elements.new(p_); e.color = (*lin(h_), 1)
    L.new(src, r_.inputs["Fac"])
    return r_.outputs["Color"]


def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    return m, nt.nodes, nt.links, nt.nodes["Principled BSDF"]


# ---------------------------------------------------------------- materials (two-tone greys; gloss a pinch)
def road_mat():
    """dry village tarmac: patched, grainy, a worn dashed centre line; roughness ~0.45 so the beams leave a soft sheen"""
    m, N, L, B = mat("ACV_road_tar_dry")
    tc = N.new("ShaderNodeTexCoord"); obj = tc.outputs["Object"]
    patch = noise(N, L, obj, 0.09, 4.0, 0.6); grain = noise(N, L, obj, 38.0, 2.0)
    base = ramp(N, L, patch.outputs["Fac"], [(0.35, "#555955"), (0.5, "#606460"), (0.65, "#6b6f6b")])
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(obj, sep.inputs[0])
    # centre line: |y| < 0.06, dashes 3 m on / 4.5 m off along x, worn by noise
    ay = N.new("ShaderNodeMath"); ay.operation = "ABSOLUTE"; L.new(sep.outputs["Y"], ay.inputs[0])
    ly = N.new("ShaderNodeMath"); ly.operation = "LESS_THAN"; L.new(ay.outputs[0], ly.inputs[0]); ly.inputs[1].default_value = 0.06
    md = N.new("ShaderNodeMath"); md.operation = "FLOORED_MODULO"; L.new(sep.outputs["X"], md.inputs[0]); md.inputs[1].default_value = 7.5
    dl = N.new("ShaderNodeMath"); dl.operation = "LESS_THAN"; L.new(md.outputs[0], dl.inputs[0]); dl.inputs[1].default_value = 3.0
    wear = maprange(N, L, 0.42, 0.62, 0.0, 1.0, noise(N, L, obj, 2.2, 3.0).outputs["Fac"])
    line = N.new("ShaderNodeMath"); line.operation = "MULTIPLY"; L.new(ly.outputs[0], line.inputs[0]); L.new(dl.outputs[0], line.inputs[1])
    lw = N.new("ShaderNodeMath"); lw.operation = "MULTIPLY"; L.new(line.outputs[0], lw.inputs[0]); L.new(wear, lw.inputs[1])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(lw.outputs[0], mx.inputs[0]); L.new(base, mx.inputs[6])
    mx.inputs[7].default_value = (*lin("#c9c8c2"), 1)
    gm = N.new("ShaderNodeMix"); gm.data_type = "RGBA"; gm.blend_type = "MULTIPLY"; gm.inputs[0].default_value = 1.0
    L.new(mx.outputs[2], gm.inputs[6]); L.new(ramp(N, L, grain.outputs["Fac"], [(0.3, "#e2e2e2"), (0.7, "#ffffff")]), gm.inputs[7])
    L.new(gm.outputs[2], B.inputs["Base Color"])
    L.new(maprange(N, L, 0.3, 0.7, 0.30, 0.48, patch.outputs["Fac"]), B.inputs["Roughness"])
    B.inputs["Specular IOR Level"].default_value = 0.5
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.08; bp.inputs["Distance"].default_value = 0.002
    L.new(grain.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], B.inputs["Normal"])
    return m


def soil_mat(name, stops, rough=0.85, scale=0.6):
    m, N, L, B = mat(name)
    tc = N.new("ShaderNodeTexCoord"); n1 = noise(N, L, tc.outputs["Object"], scale, 5.0, 0.62)
    n2 = noise(N, L, tc.outputs["Object"], 14.0, 2.0)
    c_ = ramp(N, L, n1.outputs["Fac"], stops)
    gm = N.new("ShaderNodeMix"); gm.data_type = "RGBA"; gm.blend_type = "MULTIPLY"; gm.inputs[0].default_value = 1.0
    L.new(c_, gm.inputs[6]); L.new(ramp(N, L, n2.outputs["Fac"], [(0.3, "#c8c8c8"), (0.7, "#ffffff")]), gm.inputs[7])
    L.new(gm.outputs[2], B.inputs["Base Color"]); B.inputs["Roughness"].default_value = rough
    B.inputs["Specular IOR Level"].default_value = 0.3
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.5; bp.inputs["Distance"].default_value = 0.01
    L.new(n2.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], B.inputs["Normal"])
    return m


def fields_mat():
    """dry farmland: plots (voronoi cells 25-60 m) in slightly different greys, crop rows, scrub texture"""
    m, N, L, B = mat("ACV_fields_dry")
    tc = N.new("ShaderNodeTexCoord"); obj = tc.outputs["Object"]
    vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 0.025; vo.feature = "F1"
    vo.inputs["Randomness"].default_value = 0.85; L.new(obj, vo.inputs["Vector"])
    plot = ramp(N, L, vo.outputs["Color"], [(0.0, "#454845"), (0.5, "#555854"), (1.0, "#61645f")])
    rows = N.new("ShaderNodeTexWave"); rows.inputs["Scale"].default_value = 1.2; rows.inputs["Distortion"].default_value = 0.6
    L.new(obj, rows.inputs["Vector"])
    rw = ramp(N, L, rows.outputs["Fac"], [(0.2, "#d8d8d8"), (0.8, "#ffffff")])
    n2 = noise(N, L, obj, 3.0, 4.0)
    sc = ramp(N, L, n2.outputs["Fac"], [(0.35, "#bdbdbd"), (0.65, "#ffffff")])
    g1 = N.new("ShaderNodeMix"); g1.data_type = "RGBA"; g1.blend_type = "MULTIPLY"; g1.inputs[0].default_value = 1.0
    L.new(plot, g1.inputs[6]); L.new(rw, g1.inputs[7])
    g2 = N.new("ShaderNodeMix"); g2.data_type = "RGBA"; g2.blend_type = "MULTIPLY"; g2.inputs[0].default_value = 1.0
    L.new(g1.outputs[2], g2.inputs[6]); L.new(sc, g2.inputs[7])
    L.new(g2.outputs[2], B.inputs["Base Color"]); B.inputs["Roughness"].default_value = 0.9
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6; bp.inputs["Distance"].default_value = 0.05
    L.new(n2.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], B.inputs["Normal"])
    return m


sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "_kit"))
import acv_library as LIB
SURF = "03 Textures/Megascans surfaces (Fab, Standard License)"


def scan_maps(N, folder, stem, vec):
    """one Megascans surface (Library, Fab Standard License): colour sRGB, normal + roughness non-colour (red channel)"""
    base = os.path.join(LIB.path(SURF + "/" + folder), stem + "_4K_")
    out = {}
    for k_, cs in (("BaseColor", "sRGB"), ("Normal", "Non-Color"), ("Roughness", "Non-Color")):
        t_ = N.new("ShaderNodeTexImage"); t_.image = bpy.data.images.load(base + k_ + ".jpg", check_existing=True)
        t_.image.colorspace_settings.name = cs; t_.interpolation = "Cubic"
        N.id_data.links.new(vec, t_.inputs["Vector"]); out[k_] = t_.outputs["Color"]
    return out


def mud_mat(name, rep=(2.0, 3.3), macro=0.025, damp=0.06, damp_amt=0.75, sat=0.12, clod=2.2, bunds=True, ruts=None):
    """farm mud (user, 2026-12-20 00:20, circling the fields: "Can you make these more muddy texture"). Close up: Fab's Dry
    Mud Ground and Dry Riverbed scans at real size, blended by a 25 m noise so neither repeats. From the camera (20-60 m)
    the scans are too fine to read, so the mud gets shape of its own: clods (voronoi lumps ~45 cm) on bigger heaves (2 m),
    hollows darker than the crusts, low earthen bunds between plots, darker glossy damp patches (flattened, they catch
    the lamps) and, on the shoulders, two tyre ruts. Two-tone greys."""
    m, N, L, B = mat(name)
    tc = N.new("ShaderNodeTexCoord"); obj = tc.outputs["Object"]
    mA = N.new("ShaderNodeMapping"); mA.inputs["Scale"].default_value = (1 / rep[0], 1 / rep[0], 1); L.new(obj, mA.inputs["Vector"])
    mB = N.new("ShaderNodeMapping"); mB.inputs["Scale"].default_value = (1 / rep[1], 1 / rep[1], 1)
    mB.inputs["Rotation"].default_value[2] = math.radians(37); L.new(obj, mB.inputs["Vector"])
    A = scan_maps(N, "Dry Mud Ground", "Dry_Mud_Ground_ti0lebsew", mA.outputs[0])
    Bm = scan_maps(N, "Dry Riverbed", "Dry_Riverbed_xdyneag", mB.outputs[0])
    blend = maprange(N, L, 0.42, 0.58, 0.0, 1.0, noise(N, L, obj, macro, 3.0).outputs["Fac"])

    def mix(a, b, f, kind="RGBA", mode="MIX"):
        x_ = N.new("ShaderNodeMix"); x_.data_type = kind
        if kind == "RGBA": x_.blend_type = mode
        if isinstance(f, float): x_.inputs[0].default_value = f
        else: L.new(f, x_.inputs[0])
        if kind == "RGBA":
            for s_, v_ in ((6, a), (7, b)):
                if isinstance(v_, tuple): x_.inputs[s_].default_value = v_
                else: L.new(v_, x_.inputs[s_])
            return x_.outputs[2]
        for s_, v_ in ((2, a), (3, b)):
            if isinstance(v_, float): x_.inputs[s_].default_value = v_
            else: L.new(v_, x_.inputs[s_])
        return x_.outputs[0]

    def op(o, a, b=None, c=None):
        n_ = N.new("ShaderNodeMath"); n_.operation = o
        for k_, v_ in enumerate((a, b, c)):
            if v_ is None: continue
            if isinstance(v_, float): n_.inputs[k_].default_value = v_
            else: L.new(v_, n_.inputs[k_])
        return n_.outputs[0]

    # ---- height: clods on heaves (+ bunds, - ruts), flattened where damp
    vc_ = N.new("ShaderNodeTexVoronoi"); vc_.inputs["Scale"].default_value = clod; vc_.inputs["Randomness"].default_value = 1.0
    wv = N.new("ShaderNodeVectorMath"); wv.operation = "ADD"; L.new(obj, wv.inputs[0])
    L.new(noise(N, L, obj, 1.3, 2.0).outputs["Color"], wv.inputs[1]); L.new(wv.outputs[0], vc_.inputs["Vector"])
    clods = maprange(N, L, 0.0, 0.75, 1.0, 0.0, vc_.outputs["Distance"])
    heave = noise(N, L, obj, 0.45, 4.0, 0.55).outputs["Fac"]
    H = op("MULTIPLY_ADD", clods, 0.55, op("MULTIPLY", heave, 0.6))
    if bunds:
        vb = N.new("ShaderNodeTexVoronoi"); vb.feature = "DISTANCE_TO_EDGE"; vb.inputs["Scale"].default_value = 0.022
        vb.inputs["Randomness"].default_value = 0.85; L.new(obj, vb.inputs["Vector"])
        ridge = maprange(N, L, 0.0, 0.016, 1.0, 0.0, vb.outputs["Distance"])
        H = op("MULTIPLY_ADD", ridge, 0.9, H)
    if ruts:                                            # (y centre, half width): tyre ruts along the shoulders
        sp = N.new("ShaderNodeSeparateXYZ"); L.new(obj, sp.inputs[0])
        ay = op("ABSOLUTE", sp.outputs["Y"]); rm = None
        for yc, hw in ruts:
            d_ = op("ABSOLUTE", op("SUBTRACT", ay, float(yc)))
            one = maprange(N, L, hw * 0.5, hw, 1.0, 0.0, d_)
            rm = one if rm is None else op("MAXIMUM", rm, one)
        rm = op("MULTIPLY", rm, maprange(N, L, 0.35, 0.6, 0.4, 1.0, noise(N, L, obj, 0.4, 2.0).outputs["Fac"]))
        H = op("MULTIPLY_ADD", rm, -0.7, H)
    dmask = maprange(N, L, 0.47, 0.6, 0.0, 1.0, noise(N, L, obj, damp, 4.0, 0.6).outputs["Fac"])
    if ruts: dmask = op("MAXIMUM", dmask, op("MULTIPLY", rm, 0.85))
    Hf = op("MULTIPLY", H, op("MULTIPLY_ADD", dmask, -0.7, 1.0))
    # ---- colour: scans, greys, crusts light / hollows dark, plots, damp darker
    col = mix(A["BaseColor"], Bm["BaseColor"], blend)
    hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = sat; L.new(col, hs.inputs["Color"])
    vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 0.022; vo.inputs["Randomness"].default_value = 0.85
    L.new(obj, vo.inputs["Vector"])
    plot = ramp(N, L, vo.outputs["Color"], [(0.0, "#7c7c7c"), (1.0, "#b2b2b2")])
    cav = ramp(N, L, Hf, [(0.05, "#7a7a7a"), (0.55, "#d6d6d6"), (1.0, "#ffffff")])
    c1 = mix(hs.outputs[0], plot, 1.0, mode="MULTIPLY"); c2 = mix(c1, cav, 1.0, mode="MULTIPLY")
    c3 = mix(c2, (*lin("#585858"), 1), dmask, mode="MULTIPLY")
    L.new(c3, B.inputs["Base Color"])
    # ---- normal: scan normals + the mud's own bump
    nm = N.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 1.4
    L.new(mix(A["Normal"], Bm["Normal"], blend), nm.inputs["Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.9; bp.inputs["Distance"].default_value = 0.12
    L.new(Hf, bp.inputs["Height"]); L.new(nm.outputs[0], bp.inputs["Normal"]); L.new(bp.outputs["Normal"], B.inputs["Normal"])
    # ---- roughness: the scans' own, a pinch of gloss, damp patches and ruts much glossier
    sr = N.new("ShaderNodeSeparateColor"); L.new(mix(A["Roughness"], Bm["Roughness"], blend), sr.inputs[0])
    L.new(op("MULTIPLY", sr.outputs[0], op("MULTIPLY_ADD", dmask, -damp_amt, 0.9)), B.inputs["Roughness"])
    B.inputs["Specular IOR Level"].default_value = 0.45
    return m


RW = 3.5; SH = 1.9                                           # half road width, shoulder width (m)
M = dict(road=road_mat(),
         shoulder=mud_mat("ACV_road_shoulder_mud", rep=(1.6, 2.7), macro=0.08, damp=0.2, damp_amt=0.6, clod=3.5, bunds=False,
                          ruts=((RW + 0.45, 0.22), (RW + 1.45, 0.22))),
         fields=mud_mat("ACV_fields_mud"),
         wall=solid("ACV_school_wall", "#c9c8c2", 0.75), roof=solid("ACV_school_roof", "#8d8f8a", 0.6),
         hole=solid("ACV_dark_opening", "#151817", 0.9, spec=0.1),
         house=solid("ACV_far_house", "#bdbcb6", 0.8), tile=solid("ACV_far_tile", "#7d7f7a", 0.7),
         pole=solid("ACV_concrete_pole", "#c4c3bd", 0.55), galv=solid("ACV_galvanised_pipe", "#9a9d98", 0.35, metal=0.7), iron=solid("ACV_iron", "#3a3c3b", 0.45, metal=0.6),
         hill=solid("ACV_hills", "#2a302d", 0.95, spec=0.2),
         warm=AV.emit("ACV_window_warm", "#F4A340", 2.4))


# ---------------------------------------------------------------- ground, road, shoulders
def plane(name, x0, x1, y0, y1, z, m_, nx=1, ny=1):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=nx, y_segments=ny, size=0.5)
    for v in bm.verts: v.co = Vector((x0 + (v.co.x + 0.5) * (x1 - x0), y0 + (v.co.y + 0.5) * (y1 - y0), z))
    me = bpy.data.meshes.new(name); me.materials.append(m_); bm.to_mesh(me); bm.free()
    return new_obj(name, me)


plane("ACV_fields", -1500, 2500, -1500, 1500, -0.06, M["fields"])
plane("ACV_road", -400, 900, -RW, RW, 0.0, M["road"], 64, 1)
for s_ in (1, -1):
    y0, y1 = sorted((s_ * RW, s_ * (RW + SH)))
    plane(f"ACV_shoulder_{s_}", -400, 900, y0, y1, -0.025, M["shoulder"], 64, 1)
log = lambda *a: print("[road]", *a, flush=True)

# ---------------------------------------------------------------- vehicles (ChatGPT turnaround sheets)
vc = bpy.data.collections.new("ACV_vehicles"); col.children.link(vc)
van = AV.build_vehicle(os.path.join(HERE, "van_profile.json"), "ACV_ambulance", vc,
                       lamps=dict(z=0.98, y=0.69, r=0.085, strength=1200.0, spot_deg=64.0, lens_strength=90.0, blend=0.5, tilt_deg=3.0),
                       mirrors=dict(x=1.62, z=1.6, h=0.32, l=0.16), lightbar_w=0.96)
VAN = (0.0, 1.75)
van.location = (*VAN, 0.0)
lorry = AV.build_vehicle(os.path.join(HERE, "lorry_profile.json"), "ACV_lorry", vc, body_white="#d6d5cf", tyre_w=0.27,
                         track=2.0, dual_rear=True, wheel_r=0.56, mirrors=dict(x=2.85, z=2.05, h=0.36, l=0.18), bevel=0.04)
LORRY = (27.0, -0.6)
lorry.location = (*LORRY, 0.0); lorry.rotation_euler.z = math.radians(-90)       # across the road, cab to the right
log("vehicles")

# ---------------------------------------------------------------- trees from the farm (leaf cards), white-banded trunks
with bpy.data.libraries.load(FARM, link=False) as (src, dst):
    dst.collections = ["ACV_tree_protos"]
TP = dst.collections[0]; col.children.link(TP)
vl.layer_collection.children[TP.name].exclude = True
tr = bpy.data.materials.get("ACV_trunk")
if tr:                                                      # lime-washed band at the foot of roadside trees (TN roads)
    N, L = tr.node_tree.nodes, tr.node_tree.links; B = N["Principled BSDF"]
    src_ = B.inputs["Base Color"].links[0].from_socket
    tc = N.new("ShaderNodeTexCoord"); sx = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sx.inputs[0])
    wob = noise(N, L, tc.outputs["Object"], 40.0, 2.0)
    zz = N.new("ShaderNodeMath"); zz.operation = "ADD"; L.new(sx.outputs["Z"], zz.inputs[0])
    ww = N.new("ShaderNodeMath"); ww.operation = "MULTIPLY_ADD"; L.new(wob.outputs["Fac"], ww.inputs[0])
    ww.inputs[1].default_value = 0.012; ww.inputs[2].default_value = -0.006; L.new(ww.outputs[0], zz.inputs[1])
    band = N.new("ShaderNodeMath"); band.operation = "LESS_THAN"; L.new(zz.outputs[0], band.inputs[0]); band.inputs[1].default_value = 0.085
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(band.outputs[0], mx.inputs[0]); L.new(src_, mx.inputs[6])
    mx.inputs[7].default_value = (*lin("#dcdbd5"), 1); L.new(mx.outputs[2], B.inputs["Base Color"])
    rg = N.new("ShaderNodeMath"); rg.operation = "MULTIPLY_ADD"; L.new(band.outputs[0], rg.inputs[0])
    rg.inputs[1].default_value = -0.25; rg.inputs[2].default_value = 0.7; L.new(rg.outputs[0], B.inputs["Roughness"])


def scatter(name, coll, x, y, kind, scale, rotz):
    pm = bpy.data.meshes.new(name + "_pts"); pm.vertices.add(len(x))
    pm.vertices.foreach_set("co", np.stack([x, y, np.zeros_like(x)], -1).astype(np.float32).ravel())
    for an, at, val in (("kind", "INT", kind), ("scale", "FLOAT", scale), ("rot", "FLOAT", rotz)):
        pm.attributes.new(an, at, "POINT").data.foreach_set("value", np.asarray(val, np.int32 if at == "INT" else np.float32))
    ob = new_obj(name, pm)
    ng = bpy.data.node_groups.new("ACV_scatter_" + name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    GN = ng.nodes; GL = ng.links
    gi = GN.new("NodeGroupInput"); go = GN.new("NodeGroupOutput")
    m2p = GN.new("GeometryNodeMeshToPoints"); iop = GN.new("GeometryNodeInstanceOnPoints")
    ci = GN.new("GeometryNodeCollectionInfo"); ci.transform_space = "ORIGINAL"
    ci.inputs["Collection"].default_value = coll; ci.inputs["Separate Children"].default_value = True
    ci.inputs["Reset Children"].default_value = True
    na = {}
    for k_, t_ in (("scale", "FLOAT"), ("rot", "FLOAT"), ("kind", "INT")):
        na[k_] = GN.new("GeometryNodeInputNamedAttribute"); na[k_].data_type = t_; na[k_].inputs["Name"].default_value = k_
    cxyz = GN.new("ShaderNodeCombineXYZ")
    GL.new(gi.outputs[0], m2p.inputs["Mesh"]); GL.new(m2p.outputs["Points"], iop.inputs["Points"]); GL.new(ci.outputs[0], iop.inputs["Instance"])
    iop.inputs["Pick Instance"].default_value = True; GL.new(na["kind"].outputs["Attribute"], iop.inputs["Instance Index"])
    GL.new(na["rot"].outputs["Attribute"], cxyz.inputs["Z"]); GL.new(cxyz.outputs[0], iop.inputs["Rotation"])
    GL.new(na["scale"].outputs["Attribute"], iop.inputs["Scale"]); GL.new(iop.outputs["Instances"], go.inputs[0])
    ob.modifiers.new("scatter", "NODES").node_group = ng
    return ob


# cameras first: trees stay out of the sight lines
CAMS = dict(camA=dict(loc=(-18.0, -2.4, 10.6), look=(17.0, 1.2, 0.0), lens=35.0),
            camB=dict(loc=(-7.0, 5.2, 4.2), look=(12.0, -0.8, 1.2), lens=32.0))


def seg_d(p, a, b):
    p, a, b = Vector(p), Vector(a), Vector(b); ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (a + ab * t - p).length


def sight_ok(x, y, s_):
    """a crown (radius ~0.6*scale, at 0.4-1.0*scale height) must not sit between a camera and the road it looks down"""
    for c_ in CAMS.values():
        cl = Vector(c_["loc"]); tg = Vector(c_["look"])
        if math.hypot(x - cl.x, y - cl.y) < 24.0: return False      # no crown hanging in front of the lens
        for t in (0.0, 0.25, 0.5, 0.75):
            p = cl.lerp(tg, t)
            if p.z > 0.35 * s_ and math.hypot(x - p.x, y - p.y) < 0.65 * s_ + 1.5: return False
    return True


TX, TY, TK, TS = [], [], [], []
for side in (1, -1):                                        # tamarind / neem avenue along both edges
    x = -140.0 + random.uniform(0, 8)
    while x < 420:
        if random.random() > 0.12:
            y = side * (RW + SH + random.uniform(1.2, 3.4)); s_ = random.uniform(8.5, 13.0)
            k_ = random.choice((0, 0, 2, 2, 4, 1, 3))
            if sight_ok(x, y, s_) and abs(x - LORRY[0]) > 10.0:          # no crown over the lorry (its low leaf cards read as stickers)
                TX.append(x); TY.append(y); TK.append(k_); TS.append(s_)
        x += random.uniform(10.0, 16.0)
for _ in range(1400):                                       # lone field trees, thinning with distance from the road
    x, y = random.uniform(-300, 900), random.uniform(-700, 700)
    if abs(y) < 14 or random.random() > 0.35: continue
    s_ = random.uniform(6.0, 12.0)
    if sight_ok(x, y, s_): TX.append(x); TY.append(y); TK.append(random.choice((0, 1, 2, 3, 4))); TS.append(s_)
for _ in range(450):                                        # roadside scrub (lantana-like)
    x = random.uniform(-120, 300); side = random.choice((1, -1)); y = side * (RW + SH + random.uniform(0.6, 16.0))
    s_ = random.uniform(0.9, 2.8)
    if sight_ok(x, y, s_): TX.append(x); TY.append(y); TK.append(5); TS.append(s_)
scatter("ACV_road_trees", TP, np.array(TX, np.float32), np.array(TY, np.float32), np.array(TK, np.int32),
        np.array(TS, np.float32), rng.uniform(0, 6.283, len(TX)).astype(np.float32))
log("trees", len(TX))


# ---------------------------------------------------------------- buildings (low-poly), poles and wires, hills
def box(name, c, size, m_, rnd=0.02, coll=None):
    ob = new_obj(name, AV._box_mesh(name, c, size, [m_]), coll); AV._round(ob, rnd, 2)
    return ob


# a disused single-storey building by the road near the lorry (unlit): walls, flat roof slab, dark windows and door
bx, by = 40.0, -(RW + SH + 9.0)
box("ACV_bldg_walls", (bx, by, 1.6), (16.0, 6.5, 3.2), M["wall"])
box("ACV_bldg_roof", (bx, by, 3.3), (16.6, 7.1, 0.22), M["roof"], 0.03)
for k in range(6):
    box("ACV_bldg_win", (bx - 6.5 + k * 2.6, by + 3.26, 1.7), (1.1, 0.04, 1.2), M["hole"], 0.01)
box("ACV_bldg_door", (bx + 7.2, by + 3.26, 1.1), (1.2, 0.04, 2.2), M["hole"], 0.01)
# far village houses with a lit window or two
for (hx, hy, rot) in ((150.0, 70.0, 0.3), (175.0, 82.0, -0.2), (210.0, -95.0, 0.1), (260.0, 60.0, 0.5)):
    h_ = box("ACV_far_house", (hx, hy, 1.5), (7.0, 5.0, 3.0), M["house"])
    r_ = box("ACV_far_roof", (hx, hy, 3.1), (7.6, 5.6, 0.25), M["tile"])
    w_ = box("ACV_far_window", (hx - 1.5, hy - 2.53, 1.5), (0.9, 0.04, 0.9), M["warm"], 0.005)
    for o_ in (h_, r_, w_):
        o_.rotation_euler.z = rot; o_.location = Vector((hx, hy, 0)) + (o_.location - Vector((hx, hy, 0)))
# electric poles every ~40 m along the right edge, two wires sagging between them
PY_ = -(RW + SH + 1.2); px_ = list(np.arange(-122.0, 420.0, 40.0))
for x in px_:
    box("ACV_pole", (x, PY_, 4.5), (0.2, 0.26, 9.0), M["pole"], 0.01)
    box("ACV_pole_arm", (x, PY_, 8.6), (0.12, 1.6, 0.12), M["iron"], 0.005)
cu = bpy.data.curves.new("ACV_wires", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.008; cu.bevel_resolution = 0
for dy in (-0.7, 0.7):
    for a, b in zip(px_[:-1], px_[1:]):
        sp = cu.splines.new("POLY"); n_ = 9; sp.points.add(n_ - 1)
        for i in range(n_):
            t = i / (n_ - 1); sp.points[i].co = (a + (b - a) * t, PY_ + dy, 8.65 - 0.9 * 4 * t * (1 - t), 1)
cu.materials.append(M["iron"]); new_obj("ACV_wires", cu)
# street lamps (user, 2026-12-19 23:55: "Add some street lamps as well"): TN village roads in 2004 = a fluorescent tube in
# an open steel fitting on a GI pipe bracket from the electric pole (cool white, reads teal), the odd orange sodium lamp.
# Not every pole is lit, and the stretch where the lorry waits stays dark (the trap sits in the gap between two lamps).
tube_m = AV.emit("ACV_tube_light", "#8affe8", 5.0); sod_m = AV.emit("ACV_sodium_lamp", "#ffb062", 12.0)
LAMPS = {-122.0: "tube", -82.0: None, -42.0: "tube", -2.0: "tube", 38.0: None, 78.0: "sodium", 118.0: "tube", 158.0: None,
         198.0: "tube", 238.0: "tube", 278.0: "sodium", 318.0: None, 358.0: "tube", 398.0: "tube"}   # -2: over the van; 38: dead (the lorry's gap)
for x, kind in LAMPS.items():
    zb, reach = 7.2, 1.7
    pipe = box("ACV_lamp_bracket", (x, PY_ + reach / 2, zb + 0.18), (0.08, reach, 0.08), M["galv"], 0.012)
    box("ACV_lamp_strut", (x, PY_ + 0.35, zb - 0.05), (0.05, 0.05, 0.55), M["galv"], 0.008)
    hx, hy, hz = x, PY_ + reach, zb + 0.06
    if kind == "sodium":
        box("ACV_lamp_hood", (hx, hy, hz + 0.05), (0.32, 0.62, 0.14), M["iron"], 0.04)
        box("ACV_lamp_bowl", (hx, hy, hz - 0.06), (0.26, 0.48, 0.08), sod_m, 0.03)
        ld = bpy.data.lights.new("ACV_sodium", "POINT"); ld.energy = 160.0; ld.color = (1.0, 0.56, 0.20); ld.shadow_soft_size = 0.12
        lo = new_obj("ACV_sodium", ld); lo.location = (hx, hy, hz - 0.16)
    else:
        box("ACV_lamp_fitting", (hx, hy, hz), (0.13, 1.22, 0.07), M["pole"], 0.012)        # white enamel channel
        if kind == "tube":
            box("ACV_lamp_tube", (hx, hy, hz - 0.05), (0.04, 1.16, 0.04), tube_m, 0.018)
            ld = bpy.data.lights.new("ACV_tube", "AREA"); ld.shape = "RECTANGLE"; ld.size = 0.06; ld.size_y = 1.16
            ld.energy = 70.0; ld.color = (0.42, 1.0, 0.90)      # 90s teal-cyan (Frame Rules 23:58)
            lo = new_obj("ACV_tube", ld); lo.location = (hx, hy, hz - 0.08)                 # area lights face -Z: down
        else:
            box("ACV_lamp_tube_dead", (hx, hy, hz - 0.05), (0.04, 1.16, 0.04), M["hole"], 0.018)
# low hills far off (Dharmapuri is ringed by rocky hills)
for (hx, hy, sx, sy, sz) in ((1500, 900, 700, 300, 110), (1900, -300, 900, 380, 150), (1300, -1100, 600, 260, 90),
                             (2300, 400, 1100, 420, 190)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=1.0)
    for v in bm.verts: v.co = Vector((hx + v.co.x * sx, hy + v.co.y * sy, max(v.co.z, -0.05) * sz))
    me = bpy.data.meshes.new("ACV_hill"); me.materials.append(M["hill"]); bm.to_mesh(me); bm.free(); new_obj("ACV_hill", me)
log("set")

# ---------------------------------------------------------------- night light: faint teal skylight, the van's beams, haze
sun_d = bpy.data.lights.new("ACV_key", "SUN"); sun_d.energy = 1.25; sun_d.color = (0.80, 0.93, 0.92)
sun_d.angle = math.radians(12)          # crisper, so clods and ruts show
so = new_obj("ACV_key", sun_d); so.rotation_euler = (math.radians(67), 0, math.radians(150))   # grazing (23 deg high): the mud reads; so.visible_glossy = False
world = bpy.data.worlds.new("world"); scn.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.040, 0.070, 0.064, 1); bg.inputs["Strength"].default_value = 0.18
# haze along the beams (dry night dust), forward scattering so the cones read from behind the van
hz = bpy.data.materials.new("ACV_beam_haze"); hz.use_nodes = True; N, L = hz.node_tree.nodes, hz.node_tree.links
N.remove(N["Principled BSDF"]); pv = N.new("ShaderNodeVolumePrincipled")
pv.inputs["Density"].default_value = 0.024; pv.inputs["Anisotropy"].default_value = 0.3
pv.inputs["Color"].default_value = (0.9, 0.9, 0.9, 1)
L.new(pv.outputs[0], N["Material Output"].inputs["Volume"])
hb = box("ACV_beam_haze", (22.0, 0.8, 1.7), (44.0, 13.0, 3.4), hz, 0.0)      # a low slab along the beams: the headlights glow, the lamps above stay clean
hb.visible_shadow = False
# headlight shadows only from the vehicles: leaf cards overhead threw sticker-like leaf shadows on the tarpaulin
for lo_ in [o_ for o_ in bpy.data.objects if o_.name.startswith("ACV_ambulance_beam")]:
    lo_.light_linking.blocker_collection = vc
log("light")


# ---------------------------------------------------------------- cameras (slow push over 60 frames), render settings
def make_cam(name, loc, look, lens):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36; cd.clip_start = 0.1; cd.clip_end = 4000
    ob = new_obj(name, cd); ob.location = loc
    ob.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    d_ = (Vector(look) - Vector(loc)).length
    cd.dof.use_dof = True; cd.dof.focus_distance = (Vector((VAN[0], VAN[1], 1.2)) - Vector(loc)).length
    cd.dof.aperture_fstop = 5.6
    fwd = (Vector(look) - Vector(loc)).normalized()
    ob.keyframe_insert("location", frame=1); ob.location = Vector(loc) + fwd * 0.9; ob.keyframe_insert("location", frame=60)
    for fc in (ob.animation_data.action.fcurves if hasattr(ob.animation_data.action, "fcurves") else []):
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    ob.location = loc
    return ob


for k_, c_ in CAMS.items(): make_cam(k_, **c_)
scn.camera = bpy.data.objects["camA"]; scn.frame_start, scn.frame_end = 1, 60; scn.render.fps = 24
scn.render.engine = "CYCLES"; c = scn.cycles
c.samples = 64; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
c.max_bounces = 8; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transparent_max_bounces = 32; c.volume_bounces = 0
c.caustics_reflective = False; c.caustics_refractive = False; c.device = "CPU"
c.volume_step_rate = 4.0
scn.render.resolution_x, scn.render.resolution_y = 1920, 1080
vs_ = scn.view_settings; vs_.view_transform = "AgX"; vs_.look = "AgX - Medium High Contrast"; vs_.exposure = 1.0
scn.render.image_settings.file_format = "PNG"; scn.render.image_settings.color_depth = "16"
scn.render.use_persistent_data = True
vl.use_pass_mist = True
world.mist_settings.start = 15.0; world.mist_settings.depth = 450.0; world.mist_settings.falloff = "LINEAR"
os.makedirs(os.path.dirname(OUTB), exist_ok=True)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=OUTB, compress=True)
log("SAVED", OUTB)
