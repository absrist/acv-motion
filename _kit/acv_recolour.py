"""Recolour a finished Blender scene into the film's ambulance road colours, changing ONLY the colours.

User, 2026-12-20 (Veerappan): "make the sandalwood logs color and everything else like how we did with Ambulance road
scene" / "That goes for every scene. even the cassette, only glow, glossy look on the main characters than on supporting
elements" / "Keep the light, physics, elements, detailing, textures, and so on. Only the colors."  (Frame Rules 2026-12-20 19:00)

What it does (call it after the scene is built, before saving or rendering):
- every material keeps its textures, bumps and roughness maps; its colour goes through a Hue/Saturation node that pulls it
  into the whites and greys (saturation `sat`, 0.08 by default; the subject keeps a touch more, `subject_sat`);
- glow and gloss only on the subject: materials named in `subjects` keep (or get) a clear coat; every other material loses
  its coat and gets a little rougher, so it stays matte and a step darker (`support_dim`);
- lights keep their strength and size; only their colour changes: lights named in `warm` become the subject's own warm lamp
  (sodium orange 1.0, 0.56, 0.20 unless given), every other light goes to the ambulance road's moon teal (0.80, 0.93, 0.92);
  emission shaders follow the light they belong to (warm if their material is in `warm_emit`, else teal-white);
- the world keeps its strength and its brightness; its colour goes to the ambulance road's teal-green (0.57, 1.0, 0.91 ratio).

Usage:
    import acv_recolour as RC
    RC.recolour(subjects=["ACV_sandal_side", "ACV_sandal_end"], warm=["ACV_lantern_light"], warm_emit=["ACV_lantern_flame"])
Names match by prefix, so "ACV_sandal" catches ACV_sandal_side and ACV_sandal_end.
"""
import bpy

SODIUM = (1.0, 0.56, 0.20)        # 90s orange sodium (Frame Rules 2026-12-19 23:58)
CYAN = (0.42, 1.0, 0.90)          # 90s teal-cyan tube
MOON = (0.80, 0.93, 0.92)         # the ambulance road's key
WORLD = (0.57, 1.0, 0.91)         # the ambulance road's world colour, as a ratio (0.040, 0.070, 0.064)


def _hit(name, prefixes):
    return any(name.startswith(p) for p in prefixes or [])


def _lum(c):
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def _principled(m):
    return [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"] if m.use_nodes and m.node_tree else []


def _desat_input(m, sock, sat, val):
    N, L = m.node_tree.nodes, m.node_tree.links
    if sock.links:
        src = sock.links[0].from_socket
        if src.node.type == "HUE_SAT" and src.node.label == "ACV_recolour":
            src.node.inputs["Saturation"].default_value = sat; src.node.inputs["Value"].default_value = val; return
        hs = N.new("ShaderNodeHueSaturation"); hs.label = "ACV_recolour"
        hs.inputs["Saturation"].default_value = sat; hs.inputs["Value"].default_value = val
        L.new(src, hs.inputs["Color"]); L.new(hs.outputs["Color"], sock)
    else:
        c = sock.default_value; y = _lum(c)
        sock.default_value = (y + (c[0] - y) * sat, y + (c[1] - y) * sat, y + (c[2] - y) * sat, c[3])
        if val != 1.0:
            sock.default_value = tuple(min(1.0, x * val) for x in sock.default_value[:3]) + (sock.default_value[3],)


def recolour(subjects=(), warm=(), warm_colour=SODIUM, warm_emit=(), sat=0.08, subject_sat=0.16, subject_coat=0.3,
             support_dim=0.8, keep=(), gloss=0.0, gloss_rough=0.32):
    """see the module notes; `keep` = material/light name prefixes left untouched (e.g. water that already has its colour).
    `gloss` (user, 2026-12-21: "Add the glossy look, so they shine when the light hits the surfaces. Do it subtly"):
    supporting materials get a faint clear coat of this weight (rough `gloss_rough`, so the sheen is soft) instead of none,
    and the subject's coat rises by the same amount; 0 = the old matte supports."""
    done = {"materials": 0, "subjects": 0, "lights": 0}
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree or _hit(m.name, keep):
            continue
        is_sub = _hit(m.name, subjects)
        for B in _principled(m):
            _desat_input(m, B.inputs["Base Color"], subject_sat if is_sub else sat, 1.0 if is_sub else support_dim)
            if is_sub:
                B.inputs["Coat Weight"].default_value = max(B.inputs["Coat Weight"].default_value, subject_coat + gloss)
                B.inputs["Coat Roughness"].default_value = min(B.inputs["Coat Roughness"].default_value, 0.12)
            else:
                B.inputs["Coat Weight"].default_value = gloss
                B.inputs["Coat Roughness"].default_value = gloss_rough
                if not B.inputs["Roughness"].links:
                    B.inputs["Roughness"].default_value = max(B.inputs["Roughness"].default_value, 0.6)
        for n in m.node_tree.nodes:
            if n.type == "EMISSION":
                col = warm_colour if _hit(m.name, warm_emit) else MOON
                if not n.inputs["Color"].links:
                    n.inputs["Color"].default_value = (*col, 1)
            elif n.type == "PRINCIPLED_VOLUME":
                c = n.inputs["Color"].default_value; y = _lum(c)
                n.inputs["Color"].default_value = (y * 0.92, y, y * 0.98, 1)        # haze: neutral, a hair teal
        done["materials"] += 1; done["subjects"] += is_sub
    for li in bpy.data.lights:
        if _hit(li.name, keep):
            continue
        li.color = warm_colour if _hit(li.name, warm) else MOON
        done["lights"] += 1
    w = bpy.context.scene.world
    if w and w.use_nodes:
        for n in w.node_tree.nodes:
            if n.type == "BACKGROUND" and not n.inputs["Color"].links:
                y = _lum(n.inputs["Color"].default_value); k = y / _lum(WORLD)
                n.inputs["Color"].default_value = (WORLD[0] * k, WORLD[1] * k, WORLD[2] * k, 1)
    return done


def green_leaves(amount=0.7, prefixes=("ACV_leaf",), green=(0.66, 1.12, 0.42), olive=(0.95, 1.06, 0.40), spread=0.35):
    """User, 2026-12-23 (Veerappan): "You can add some green to the trees. hope it looks good on grey."  Call it after recolour() (and grey_leaves()).
    The leaves keep their grey light and shade; a muted green is laid over it. amount 0 = grey, 1 = full. Every tree gets its own mix of green and olive
    and its own brightness (+-`spread`/2), so a forest isn't one flat colour. Trunks, grass and ground stay grey."""
    lum = lambda c: 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]; n_ = 0
    for m in bpy.data.materials:
        if not _hit(m.name, prefixes) or not m.use_nodes: continue
        N, L = m.node_tree.nodes, m.node_tree.links
        if any(n.label == "ACV_green" for n in N): continue
        oi = N.new("ShaderNodeObjectInfo"); mg = N.new("ShaderNodeMix"); mg.data_type = "RGBA"; mg.label = "ACV_green"; L.new(oi.outputs["Random"], mg.inputs[0])
        mg.inputs[6].default_value = (*[x / lum(green) for x in green], 1); mg.inputs[7].default_value = (*[x / lum(olive) for x in olive], 1)
        vr = N.new("ShaderNodeMapRange"); vr.inputs["To Min"].default_value = 1 - spread / 2; vr.inputs["To Max"].default_value = 1 + spread / 2; fr = N.new("ShaderNodeMath"); fr.operation = "MULTIPLY"; fr.inputs[1].default_value = 7.31; f2 = N.new("ShaderNodeMath"); f2.operation = "FRACT"
        L.new(oi.outputs["Random"], fr.inputs[0]); L.new(fr.outputs[0], f2.inputs[0]); L.new(f2.outputs[0], vr.inputs["Value"])
        for sock in [n.inputs["Base Color"] for n in _principled(m)] + [n.inputs["Color"] for n in N if n.type == "BSDF_TRANSLUCENT"]:
            tint = N.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"; tint.clamp_result = False; tint.inputs[0].default_value = amount
            if sock.links: L.new(sock.links[0].from_socket, tint.inputs[6])
            else: tint.inputs[6].default_value = tuple(sock.default_value)
            L.new(mg.outputs[2], tint.inputs[7]); sc = N.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; L.new(tint.outputs[2], sc.inputs[0]); L.new(vr.outputs[0], sc.inputs["Scale"]); L.new(sc.outputs[0], sock); n_ += 1
    return n_
