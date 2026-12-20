"""ACVIO kit: neon glow for route lines in Blender (EEVEE or Cycles), 2026-12-20.

User (2026-12-20): "When you are showing the metro lines, or any routes, they need some glow, like a neon glow so that
it is clearly visible." Every route line (metro, rail, pipeline, ring roads, traced roads, escape routes) gets it.

How: each route material also writes its colour into a shader AOV "glow" and its coverage into "glowa" (only where the
line is visible: hills in front hide it, a draw-on that has not reached a point hides it). The compositor blurs both
twice, a tight blur for the neon edge and a wide one for the halo, and lays the line's own colour (a little hotter) over
the frame with those blurred coverages as the amount: so on a pale map the line gets a coloured halo instead of washing
out (adding light only made terracotta peach, test 2026-12-20). The line itself is painted hotter too.
Lakes, lamps and anything else that emits are not touched.

    import acv_glow
    acv_glow.mark(material, "#C8613A")                 # for every route material (before or after other node edits)
    acv_glow.mark(material, "#C8613A", vis=socket)    # optional: a float socket 0..1 (1 = line shown) for draw-ons
                                                       #   in BLEND/HASHED modes where hidden fragments still write
    acv_glow.setup(scene)                              # once, after all materials; keeps an existing compositor tree
                                                       #   (its output is taken as the image the glow is added to)

Sizes are in 1920x1080 pixels and follow the render size and resolution percentage. Tunables (setup kwargs or env):
core_px (ACV_GLOW_CORE_PX, 4), halo_px (ACV_GLOW_HALO_PX, 18), core (ACV_GLOW_CORE, 1.3: tight edge amount),
halo (ACV_GLOW_HALO, 2.6: halo amount), hot (ACV_GLOW_HOT, 1.45: colour gain of the glow), lift (ACV_GLOW_LIFT, 0.55: how
much of the hot colour goes on the line itself). ACV_GLOW=0 turns it off.
"""
import os

AOV = "glow"
_MARKED = []


def _rgb(hexc):
    if not isinstance(hexc, str): return tuple(hexc)[:3]
    h = hexc.lstrip("#"); c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


def mark(mat, hexc, vis=None, gain=1.0):
    """make a material write its colour (times gain, times vis if given) into the "glow" AOV"""
    if os.environ.get("ACV_GLOW", "1") == "0" or mat is None: return
    mat.use_nodes = True; nt = mat.node_tree
    if any(n.bl_idname == "ShaderNodeOutputAOV" and n.aov_name == AOV for n in nt.nodes): return
    c = _rgb(hexc)
    rgb = nt.nodes.new("ShaderNodeRGB"); rgb.outputs[0].default_value = (c[0] * gain, c[1] * gain, c[2] * gain, 1.0)
    out = nt.nodes.new("ShaderNodeOutputAOV"); out.aov_name = AOV
    oa = nt.nodes.new("ShaderNodeOutputAOV"); oa.aov_name = AOV + "a"
    if vis is not None:
        mu = nt.nodes.new("ShaderNodeMix"); mu.data_type = "RGBA"; mu.blend_type = "MULTIPLY"; mu.inputs[0].default_value = 1.0
        nt.links.new(rgb.outputs[0], mu.inputs[6]); nt.links.new(vis, mu.inputs[7]); nt.links.new(mu.outputs[2], out.inputs["Color"])
        nt.links.new(vis, oa.inputs["Value"])
    else:
        nt.links.new(rgb.outputs[0], out.inputs["Color"]); oa.inputs["Value"].default_value = 1.0
    _MARKED.append(mat.name)


def _blur(T, L, src, px):
    b = T.new("CompositorNodeBlur")
    try: b.filter_type = "GAUSS"
    except Exception: pass
    for nm in ("Size",):
        try: b.inputs[nm].default_value = (px, px); break
        except Exception:
            try: b.size_x = b.size_y = int(px)
            except Exception: pass
    L.new(src, b.inputs[0] if b.inputs[0].name != "Size" else b.inputs["Image"])
    return b.outputs[0]


def _scale(T, L, src, k):
    m = T.new("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = "MULTIPLY"; m.inputs[0].default_value = 1.0
    m.inputs[7].default_value = (k, k, k, 1.0); L.new(src, m.inputs[6]); return m.outputs[2]


def _add(T, L, a, b):
    m = T.new("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = "ADD"; m.inputs[0].default_value = 1.0
    L.new(a, m.inputs[6]); L.new(b, m.inputs[7]); return m.outputs[2]


def _mix(T, L, a, b, fac):
    m = T.new("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = "MIX"; m.clamp_factor = True
    L.new(fac, m.inputs[0]); L.new(a, m.inputs[6]); L.new(b, m.inputs[7]); return m.outputs[2]


def _math(T, L, op, a, b=None, k=None, clamp=False):
    m = T.new("ShaderNodeMath"); m.operation = op; m.use_clamp = clamp
    L.new(a, m.inputs[0])
    if b is not None: L.new(b, m.inputs[1])
    if k is not None: m.inputs[1].default_value = k
    return m.outputs[0]


def _unpremul(T, L, c, a, hot):
    """blurred colour / blurred coverage = the line's own colour (times hot)"""
    d = T.new("ShaderNodeMix"); d.data_type = "RGBA"; d.blend_type = "DIVIDE"; d.inputs[0].default_value = 1.0
    L.new(c, d.inputs[6]); L.new(_math(T, L, "MAXIMUM", a, k=1e-4), d.inputs[7])
    return _scale(T, L, d.outputs[2], hot)


def setup(scn, core_px=None, halo_px=None, core=None, halo=None, hot=None, lift=None, log=print):
    if os.environ.get("ACV_GLOW", "1") == "0" or not _MARKED: return False
    import bpy
    E = os.environ.get
    core_px = float(core_px or E("ACV_GLOW_CORE_PX", 4)); halo_px = float(halo_px or E("ACV_GLOW_HALO_PX", 18))
    core = float(core if core is not None else E("ACV_GLOW_CORE", 1.3)); halo = float(halo if halo is not None else E("ACV_GLOW_HALO", 2.6))
    hot = float(hot if hot is not None else E("ACV_GLOW_HOT", 1.45)); lift = float(lift if lift is not None else E("ACV_GLOW_LIFT", 0.55))
    k = scn.render.resolution_x / 1920.0 * scn.render.resolution_percentage / 100.0
    vl = scn.view_layers[0]
    for nm, ty in ((AOV, "COLOR"), (AOV + "a", "VALUE")):
        if not any(a.name == nm for a in vl.aovs): av = vl.aovs.add(); av.name = nm; av.type = ty
    tree = getattr(scn, "compositing_node_group", None)
    if tree is None:
        tree = bpy.data.node_groups.new("ACV_comp", "CompositorNodeTree")
        tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        T, L = tree.nodes, tree.links
        rl = T.new("CompositorNodeRLayers"); go = T.new("NodeGroupOutput"); img = rl.outputs["Image"]
    else:
        T, L = tree.nodes, tree.links
        rl = next((n for n in T if n.bl_idname == "CompositorNodeRLayers"), None) or T.new("CompositorNodeRLayers")
        go = next(n for n in T if n.bl_idname == "NodeGroupOutput")
        lk = go.inputs[0].links; img = lk[0].from_socket if lk else rl.outputs["Image"]
    try: g, ga = rl.outputs[AOV], rl.outputs[AOV + "a"]
    except Exception as e:
        log("acv_glow: no AOV socket on the render layer, glow off:", repr(e)); return False
    out = img
    for px, amt in ((halo_px, halo), (core_px, core)):          # wide halo first, then the tight neon edge
        bc, ba = _blur(T, L, g, max(1.0, px * k)), _blur(T, L, ga, max(1.0, px * k))
        out = _mix(T, L, out, _unpremul(T, L, bc, ba, hot), _math(T, L, "MULTIPLY", ba, k=amt, clamp=True))
    out = _mix(T, L, out, _unpremul(T, L, g, ga, hot), _math(T, L, "MULTIPLY", ga, k=lift, clamp=True))   # the hot core on the line
    L.new(out, go.inputs[0])
    scn.compositing_node_group = tree; scn.render.use_compositing = True
    log("acv_glow: neon glow on", len(_MARKED), "materials; halo %.1f px x%.2f, edge %.1f px x%.2f, hot %.2f, core %.2f" % (halo_px * k, halo, core_px * k, core, hot, lift))
    return True
