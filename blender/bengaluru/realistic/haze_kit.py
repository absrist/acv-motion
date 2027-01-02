# haze_kit.py: the haze of the Mac's stills, for any scene (Mac, 2 Jan 2027). It is a node group in front of every material's output, so it has no noise and costs almost nothing
# (measured: 52 s against 456 s with a volume, same view). The height haze is worked out exactly along each ray; it shows in mirrors too. Needs Cycles. exec() it, then:
#   hz = haze_group(level=LVL, thick=.35, color=(.030, .040, .070))   colour = the sky just above the horizon, in linear light, already times the sky's strength
#   haze_all(hz)                                                      last of all, after every material exists. skip=("mist",) leaves materials whose name holds such a word alone
# level = height of the ground haze lies on; thick .35 = a rainy night, .5 = a normal day, 1 = a hazy morning. In render_still.py the colour comes from the sky picture by direction; here it is one colour.
import bpy
def haze_group(level=0., thick=.35, color=(.03, .04, .07), strength=1., fall=26., name="ACV_haze"):
    rho, rho2 = .0016 * thick, .000115 * thick; g = bpy.data.node_groups.new(name, "ShaderNodeTree"); [g.interface.new_socket("S", in_out=d, socket_type="NodeSocketShader") for d in ("INPUT", "OUTPUT")]; N, L = g.nodes.new, g.links.new
    def m(op, a, b=0.):
        x = N("ShaderNodeMath"); x.operation = op
        for i, v in enumerate((a, b)): L(v, x.inputs[i]) if hasattr(v, "node") else setattr(x.inputs[i], "default_value", v)
        return x.outputs[0]
    gi, go, lp, ge, inc = [N(k) for k in ("NodeGroupInput", "NodeGroupOutput", "ShaderNodeLightPath", "ShaderNodeNewGeometry", "ShaderNodeVectorMath")]; inc.operation = "SCALE"; inc.inputs["Scale"].default_value = -1; L(ge.outputs["Incoming"], inc.inputs[0]); sp, sd = N("ShaderNodeSeparateXYZ"), N("ShaderNodeSeparateXYZ"); L(ge.outputs["Position"], sp.inputs[0]); L(inc.outputs[0], sd.inputs[0])
    R = lp.outputs["Ray Length"]; zp = m("SUBTRACT", sp.outputs[2], level); dz = m("MULTIPLY", sd.outputs[2], R); zc = m("SUBTRACT", zp, dz); ex = lambda z: m("EXPONENT", m("DIVIDE", m("MULTIPLY", m("MAXIMUM", z, -5.), -1.), fall)); adz = m("MAXIMUM", m("ABSOLUTE", dz), .5)
    dens = m("DIVIDE", m("MULTIPLY", m("ABSOLUTE", m("SUBTRACT", ex(zp), ex(zc))), fall), adz); flat = m("LESS_THAN", m("ABSOLUTE", dz), .6); dens = m("ADD", m("MULTIPLY", dens, m("SUBTRACT", 1., flat)), m("MULTIPLY", ex(zp), flat))
    tau = m("MULTIPLY", R, m("ADD", m("MULTIPLY", dens, rho), rho2)); fac = m("SUBTRACT", 1., m("EXPONENT", m("MULTIPLY", tau, -1.))); fac = m("MULTIPLY", fac, m("MAXIMUM", lp.outputs["Is Camera Ray"], lp.outputs["Is Glossy Ray"]))
    em, mx = N("ShaderNodeEmission"), N("ShaderNodeMixShader"); em.inputs[0].default_value = (*color, 1.); em.inputs[1].default_value = strength; L(fac, mx.inputs[0]); L(gi.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], go.inputs[0]); return g
def haze_all(g, skip=()):
    n = 0
    for mt in bpy.data.materials:
        if not mt.users or not mt.node_tree or any(k in mt.name for k in skip): continue
        t = mt.node_tree
        for o in [q for q in t.nodes if q.bl_idname == "ShaderNodeOutputMaterial"]:
            if o.inputs[0].links: s = o.inputs[0].links[0].from_socket; x = t.nodes.new("ShaderNodeGroup"); x.node_tree = g; t.links.new(s, x.inputs[0]); t.links.new(x.outputs[0], o.inputs[0]); n += 1
    print("haze on", n, "materials", flush=True)
