"""A far lamp's glow without a rim (Mac, 27 Dec 2026). The old glow, (1 - r) ** p, looks like a ball: seen on screen it falls evenly and then stops.
soft(material, peak, a, e): peak / (1 + (r / a) ** 2) ** e * (1 - r) ** 2, so bright only at the flame, then a long weak tail. r = 0 to 1 over the card. For any material with a MAP_RANGE (1 - r), a POWER and a MULTIPLY"""
def soft(m, peak, a=.05, e=.8):
    N, L = m.node_tree.nodes, m.node_tree.links; mr = next(n for n in N if n.type == "MAP_RANGE"); mu = next(n for n in N if n.type == "MATH" and n.operation == "MULTIPLY"); r = mr.inputs[0].links[0].from_socket
    def M(op, x, y):
        q = N.new("ShaderNodeMath"); q.operation = op
        for i, v in enumerate((x, y)):
            if hasattr(v, "links"): L.new(v, q.inputs[i])
            else: q.inputs[i].default_value = v
        return q.outputs[0]
    core = M("POWER", M("ADD", M("POWER", M("DIVIDE", r, a), 2.0), 1.0), -e); tail = M("POWER", mr.outputs[0], 2.0)
    for l in list(mu.inputs[0].links): L.remove(l)
    L.new(M("MULTIPLY", core, tail), mu.inputs[0]); mu.inputs[1].default_value = peak
