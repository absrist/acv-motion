"""Majestic v3: small helpers for building Geometry Nodes and shader graphs from Python."""
import bpy
from mathutils import Vector

CENTRE = Vector((100, 184, 0))      # Kempegowda Bus Station


def lin(h):
    """sRGB hex -> linear RGBA (Base Color is linear)."""
    h = h.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1.0)


def sock(socks, name, i=0):
    """i-th enabled socket called name (many nodes have several sockets with the same name)."""
    hits = [s for s in socks if s.name == name and s.enabled]
    return hits[i]


class Graph:
    """Thin wrapper over a node tree: node(), put(), math helpers. Works for GN and shaders."""

    def __init__(self, nt):
        self.nt, self.N, self.L = nt, nt.nodes, nt.links

    def node(self, t, **kw):
        n = self.N.new(t)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def put(self, s, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.L.new(v, s)
        elif v is not None:
            s.default_value = v

    def inp(self, node, name, v, i=0):
        self.put(sock(node.inputs, name, i), v)
        return node

    def out(self, node, name, i=0):
        return sock(node.outputs, name, i)

    def math(self, op, a, b=0.0, c=None, clamp=False):
        m = self.node("ShaderNodeMath", operation=op, use_clamp=clamp)
        self.put(m.inputs[0], a)
        self.put(m.inputs[1], b)
        if c is not None:
            self.put(m.inputs[2], c)
        return m.outputs[0]

    def vmath(self, op, a, b=None, scale=None):
        m = self.node("ShaderNodeVectorMath", operation=op)
        self.put(m.inputs[0], a)
        if b is not None:
            self.put(m.inputs[1], b)
        if scale is not None:
            self.put(m.inputs["Scale"], scale)
        return m.outputs[1] if op in ("DOT_PRODUCT", "LENGTH", "DISTANCE") else m.outputs[0]

    def xyz(self, x=0.0, y=0.0, z=0.0):
        c = self.node("ShaderNodeCombineXYZ")
        for i, v in enumerate((x, y, z)):
            self.put(c.inputs[i], v)
        return c.outputs[0]

    def sep(self, v):
        s = self.node("ShaderNodeSeparateXYZ")
        self.put(s.inputs[0], v)
        return s.outputs[0], s.outputs[1], s.outputs[2]

    def mix_f(self, fac, a, b):
        m = self.node("ShaderNodeMix", data_type="FLOAT")
        self.put(sock(m.inputs, "Factor"), fac)
        self.put(sock(m.inputs, "A"), a)
        self.put(sock(m.inputs, "B"), b)
        return sock(m.outputs, "Result")

    def mix_c(self, fac, a, b, blend="MIX", clamp=False):
        m = self.node("ShaderNodeMix", data_type="RGBA", blend_type=blend, clamp_result=clamp)
        self.put(sock(m.inputs, "Factor"), fac)
        self.put(sock(m.inputs, "A"), a)
        self.put(sock(m.inputs, "B"), b)
        return sock(m.outputs, "Result")

    def maprange(self, v, a, b, c, d, clamp=True):
        m = self.node("ShaderNodeMapRange", clamp=clamp)
        self.put(m.inputs["Value"], v)
        for k, x in zip(("From Min", "From Max", "To Min", "To Max"), (a, b, c, d)):
            m.inputs[k].default_value = x
        return m.outputs["Result"]


class GN(Graph):
    """A Geometry Nodes group with one geometry in and one out."""

    def __init__(self, name):
        ng = bpy.data.node_groups.get(name) or bpy.data.node_groups.new(name, "GeometryNodeTree")
        ng.nodes.clear()
        names = {(i.in_out, i.name) for i in ng.interface.items_tree if i.item_type == "SOCKET"}
        if ("INPUT", "Geometry") not in names:
            ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        if ("OUTPUT", "Geometry") not in names:
            ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        super().__init__(ng)
        self.ng = ng
        self.gin = self.node("NodeGroupInput")
        self.gout = self.node("NodeGroupOutput")

    # geometry sources
    def obj(self, name):
        o = self.node("GeometryNodeObjectInfo", transform_space="RELATIVE")
        o.inputs["Object"].default_value = bpy.data.objects[name]
        return self.out(o, "Geometry")

    def join(self, geos):
        j = self.node("GeometryNodeJoinGeometry")
        for g in geos:
            self.L.new(g, j.inputs[0])
        return j.outputs[0]

    def cube(self, size, loc=(0, 0, 0), mat=None):
        c = self.node("GeometryNodeMeshCube")
        c.inputs["Size"].default_value = size
        g = c.outputs["Mesh"]
        if any(loc):
            t = self.node("GeometryNodeTransform")
            self.put(t.inputs["Geometry"], g)
            t.inputs["Translation"].default_value = loc
            g = t.outputs["Geometry"]
        return self.setmat(g, mat) if mat else g

    def cylinder(self, r, depth, loc=(0, 0, 0), mat=None, verts=12):
        c = self.node("GeometryNodeMeshCylinder")
        c.inputs["Vertices"].default_value = verts
        c.inputs["Radius"].default_value = r
        c.inputs["Depth"].default_value = depth
        g = c.outputs["Mesh"]
        t = self.node("GeometryNodeTransform")
        self.put(t.inputs["Geometry"], g)
        t.inputs["Translation"].default_value = loc
        g = t.outputs["Geometry"]
        return self.setmat(g, mat) if mat else g

    def setmat(self, g, mat):
        s = self.node("GeometryNodeSetMaterial")
        self.put(s.inputs["Geometry"], g)
        s.inputs["Material"].default_value = mat
        return s.outputs[0]

    # fields
    def position(self):
        return self.node("GeometryNodeInputPosition").outputs[0]

    def index(self):
        return self.node("GeometryNodeInputIndex").outputs[0]

    def named(self, name, typ="FLOAT"):
        a = self.node("GeometryNodeInputNamedAttribute", data_type=typ)
        a.inputs["Name"].default_value = name
        return self.out(a, "Attribute")

    def store(self, g, name, value, typ="FLOAT", domain="POINT"):
        s = self.node("GeometryNodeStoreNamedAttribute", data_type=typ, domain=domain)
        self.put(s.inputs["Geometry"], g)
        s.inputs["Name"].default_value = name
        self.put(sock(s.inputs, "Value"), value)
        return s.outputs[0]

    def rand_f(self, lo, hi, seed, id_=None):
        r = self.node("FunctionNodeRandomValue", data_type="FLOAT")
        self.put(sock(r.inputs, "Min"), lo)
        self.put(sock(r.inputs, "Max"), hi)
        self.put(r.inputs["Seed"], seed)
        if id_ is not None:
            self.put(r.inputs["ID"], id_)
        return sock(r.outputs, "Value")

    def rand_b(self, prob, seed):
        r = self.node("FunctionNodeRandomValue", data_type="BOOLEAN")
        self.put(sock(r.inputs, "Probability"), prob)
        self.put(r.inputs["Seed"], seed)
        return sock(r.outputs, "Value")

    def cmp(self, op, a, b):
        c = self.node("FunctionNodeCompare", data_type="FLOAT", operation=op)
        self.put(sock(c.inputs, "A"), a)
        self.put(sock(c.inputs, "B"), b)
        return c.outputs[0]

    def bool_(self, op, a, b=None):
        n = self.node("FunctionNodeBooleanMath", operation=op)
        self.put(n.inputs[0], a)
        if b is not None:
            self.put(n.inputs[1], b)
        return n.outputs[0]

    def any_(self, items):
        v = items[0]
        for x in items[1:]:
            v = self.bool_("OR", v, x)
        return v

    def proximity(self, target, pos, element="FACES"):
        p = self.node("GeometryNodeProximity", target_element=element)
        self.put(p.inputs[0], target)
        self.put(sock(p.inputs, "Sample Position"), pos)
        return self.out(p, "Distance")

    def setpos(self, g, offset=None, position=None, sel=None):
        s = self.node("GeometryNodeSetPosition")
        self.put(s.inputs["Geometry"], g)
        if offset is not None:
            self.put(s.inputs["Offset"], offset)
        if position is not None:
            self.put(s.inputs["Position"], position)
        if sel is not None:
            self.put(s.inputs["Selection"], sel)
        return s.outputs[0]

    def delete(self, g, sel, domain="POINT"):
        d = self.node("GeometryNodeDeleteGeometry", domain=domain)
        self.put(d.inputs["Geometry"], g)
        self.put(d.inputs["Selection"], sel)
        return d.outputs[0]

    def align_x(self, vec):
        flat = self.vmath("MULTIPLY", vec, (1, 1, 0))
        a = self.node("FunctionNodeAlignRotationToVector", axis="X")
        self.put(a.inputs["Vector"], flat)
        return a.outputs[0]

    def instance(self, pts, inst, rot=None, sel=None, scale=None, pick=None, index=None):
        i = self.node("GeometryNodeInstanceOnPoints")
        self.put(i.inputs["Points"], pts)
        self.put(i.inputs["Instance"], inst)
        if rot is not None:
            self.put(i.inputs["Rotation"], rot)
        if sel is not None:
            self.put(i.inputs["Selection"], sel)
        if scale is not None:
            self.put(i.inputs["Scale"], scale)
        if pick:
            i.inputs["Pick Instance"].default_value = True
            self.put(i.inputs["Instance Index"], index)
        return i.outputs[0]

    def curve_to_points(self, curve, length=None, mode="LENGTH"):
        c = self.node("GeometryNodeCurveToPoints", mode=mode)
        self.put(c.inputs["Curve"], curve)
        if length is not None:
            c.inputs["Length"].default_value = length
        return c.outputs["Points"], c.outputs["Tangent"]

    def finish(self, g):
        self.L.new(g, self.gout.inputs[0])


def simple_mat(name, hexcol, rough=0.7, metal=0.0, noise=0.08, noise_scale=1.5):
    """Matte material with a little noise so nothing is flat."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    g = Graph(nt)
    out = g.node("ShaderNodeOutputMaterial")
    b = g.node("ShaderNodeBsdfPrincipled")
    g.L.new(b.outputs[0], out.inputs[0])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if noise <= 0:
        b.inputs["Base Color"].default_value = lin(hexcol)
        return m
    tc = g.node("ShaderNodeTexCoord")
    nz = g.node("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = noise_scale
    nz.inputs["Detail"].default_value = 6
    g.L.new(tc.outputs["Object"], nz.inputs["Vector"])
    f = g.maprange(nz.outputs["Fac"], 0.3, 0.7, 1 - noise, 1.0)
    g.L.new(g.mix_c(1.0, lin(hexcol), f, "MULTIPLY"), b.inputs["Base Color"])
    return m
