"""realify_rain.py: a rainy night (RF_RAIN=1), run at the end of realify_plus.py.

Everything is wet, so the lights (lamps, signs, windows, head and tail lights) reflect in the ray-traced scene:
- roads and flyover decks: darker asphalt, wet all over (roughness .3) with mirror puddles (.02), rain rings on top
  that break the reflections up; the ground between houses the same; roofs wet with puddles; walls darker with a sheen
- trees: wet leaves with glints
- the sky: overcast at night, dark blue-grey above, a warm glow of city light under the clouds at the horizon;
  by day (mood "rain"): a flat light-grey overcast, brighter overhead, darker rain clouds drifting, no sun
- the air: realify_plus already thickened the haze and the lamp cones (RF_RAIN sets its defaults)
The falling rain itself is drawn afterwards by post_finish.py --rain, lit by the lights behind each streak.
Uses names defined in realify.py: bpy, M, N, L, lin, scn, os, math.
"""


def _R(nt, op, a, b=None):
    n_ = N(nt, "ShaderNodeMath", operation=op)
    for i, s_ in enumerate((a, b)):
        if s_ is None: continue
        if isinstance(s_, (int, float)): n_.inputs[i].default_value = float(s_)
        else: L(nt, s_, n_.inputs[i])
    return n_.outputs[0]


def _bsdfs(m):
    return [n for n in m.node_tree.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled"] if m and m.node_tree else []


def _darken(m, f):
    nt = m.node_tree
    for bs in _bsdfs(m):
        inp = bs.inputs["Base Color"]
        if inp.links:
            src = inp.links[0].from_socket
            mx = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); mx.inputs[0].default_value = 1.0
            L(nt, src, mx.inputs[6]); mx.inputs[7].default_value = (f, f, f, 1); L(nt, mx.outputs[2], inp)
        else:
            c = inp.default_value; inp.default_value = (c[0] * f, c[1] * f, c[2] * f, c[3])


def _wet_rough(m, dry_to, wet_to):
    """the dry -> wet roughness ranges that realify and realify_plus made (dry end .8 to .95, wet end under .4)"""
    k = 0
    for n in m.node_tree.nodes:
        if n.bl_idname == "ShaderNodeMapRange" and not n.inputs["To Min"].links:
            a, b = n.inputs["To Min"].default_value, n.inputs["To Max"].default_value
            if 0.8 < a < 0.95 and b < 0.4:
                n.inputs["To Min"].default_value = dry_to; n.inputs["To Max"].default_value = wet_to; k += 1
    return k


def _rough_const(m, old, new):
    """a fixed wall roughness fed through a float Mix (the house materials): old -> new"""
    for n in m.node_tree.nodes:
        if n.bl_idname == "ShaderNodeMix" and n.data_type == "FLOAT" and not n.inputs[2].links and abs(n.inputs[2].default_value - old) < 1e-3:
            n.inputs[2].default_value = new


def _ripples(m, strength=0.45, scale=4.0):
    """rain rings: around each random drop point a ring that fades out, two layers, as a bump on the wet surface"""
    nt = m.node_tree
    for bs in _bsdfs(m):
        tc = nt.nodes.new("ShaderNodeTexCoord"); h = None
        for sc, ph in ((scale, 0.0), (scale * 0.61, 2.1)):
            mp = N(nt, "ShaderNodeMapping"); mp.inputs["Location"].default_value = (ph, ph * 0.7, 0.0)
            L(nt, tc.outputs["Object"], mp.inputs["Vector"])
            vo = N(nt, "ShaderNodeTexVoronoi", voronoi_dimensions="2D"); vo.inputs["Scale"].default_value = sc
            L(nt, mp.outputs[0], vo.inputs["Vector"])
            rs = N(nt, "ShaderNodeSeparateColor"); L(nt, vo.outputs["Color"], rs.inputs[0])
            ring = _R(nt, "SINE", _R(nt, "SUBTRACT", _R(nt, "MULTIPLY", vo.outputs["Distance"], 25.0), _R(nt, "MULTIPLY", rs.outputs[0], 6.283)))
            fade = _R(nt, "MAXIMUM", _R(nt, "SUBTRACT", 1.0, _R(nt, "MULTIPLY", vo.outputs["Distance"], 1.6)), 0.0)
            r_ = _R(nt, "MULTIPLY", ring, _R(nt, "MULTIPLY", fade, fade))
            h = r_ if h is None else _R(nt, "ADD", h, _R(nt, "MULTIPLY", r_, 0.7))
        bump = N(nt, "ShaderNodeBump"); bump.inputs["Strength"].default_value = strength; bump.inputs["Distance"].default_value = 0.004
        L(nt, h, bump.inputs["Height"])
        if bs.inputs["Normal"].links: L(nt, bs.inputs["Normal"].links[0].from_socket, bump.inputs["Normal"])
        L(nt, bump.outputs[0], bs.inputs["Normal"])


_done = []
_RIPK = 0.0 if globals().get("WETDAY") else 1.0      # after the rain: still puddles, no rings
for m in list(M):
    nm = m.name
    if not m.node_tree: continue
    if nm.startswith("ACV_road_") or nm == "ACV_junction_roads":
        _wet_rough(m, 0.3, 0.02); _darken(m, 0.72); _ripples(m, _RIPK * 0.3); _done.append(nm)
    elif nm == "ACV_flyovers":
        _wet_rough(m, 0.3, 0.02); _darken(m, 0.82); _ripples(m, _RIPK * 0.25); _done.append(nm)
    elif nm == "ACV_terrain":
        _tw = [float(v) for v in os.environ.get("RF_TERRAIN_WET", "0.82,0.38").split(",")]   # damp soil, no mirror: open ground as a mirror read as a flood (user, 2 Jan)
        _wet_rough(m, _tw[0], _tw[1]); _darken(m, 0.72); _ripples(m, _RIPK * 0.15); _done.append(nm)
    elif nm in ("ACV_lakes", "ACV_drains"):                 # open water: rain rings break the mirror up a little
        for bs in _bsdfs(m): bs.inputs["Roughness"].default_value = 0.04
        _ripples(m, _RIPK * 0.3, 3.0); _done.append(nm)
    elif nm == "ACV_fill_houses":
        _wet_rough(m, 0.4, 0.03); _rough_const(m, 0.85, 0.5); _darken(m, 0.82); _done.append(nm)
    elif nm == "ACV_bld":
        _rough_const(m, 0.85, 0.5); _darken(m, 0.85); _done.append(nm)
    elif nm.startswith("ACV_tree") or nm.startswith("ACV_trunk") or nm == "ACV_fill_trees":
        for bs in _bsdfs(m):
            if not bs.inputs["Roughness"].links: bs.inputs["Roughness"].default_value = 0.4
            try: bs.inputs["Specular IOR Level"].default_value = 0.55
            except Exception: pass
        _done.append(nm)
print("realify_rain: wet", len(_done), "materials", flush=True)

# ---- the sky: overcast night, a warm city glow under the clouds near the horizon ----
import numpy as np, math
if not globals().get("WETDAY"):                  # a wet day keeps its own sky (realify_wetday)
    _W = scn.world; _wt = _W.node_tree
    _bgs = [n for n in _wt.nodes if n.bl_idname == "ShaderNodeBackground"]
    for n in _bgs:
        if n.inputs["Color"].links:                      # the one the camera sees (fed by the sky texture)
            tc = _wt.nodes.new("ShaderNodeTexCoord"); sp = _wt.nodes.new("ShaderNodeSeparateXYZ"); _wt.links.new(tc.outputs["Generated"], sp.inputs[0])
            mr = _wt.nodes.new("ShaderNodeMapRange"); _wt.links.new(sp.outputs["Z"], mr.inputs[0])
            mr.inputs["From Min"].default_value = -0.03; mr.inputs["From Max"].default_value = 0.5
            rp = _wt.nodes.new("ShaderNodeValToRGB"); el = rp.color_ramp.elements
            if NIGHT:
                el[0].position, el[0].color = 0.0, lin("#4C453F"); el[1].position, el[1].color = 1.0, lin("#10151E")
                e = el.new(0.06); e.color = lin("#2E2F36"); e = el.new(0.3); e.color = lin("#1C2230")
            else:                                        # a rainy day: overcast, a little brighter overhead (CIE overcast sky)
                el[0].position, el[0].color = 0.0, lin("#9EA6AE"); el[1].position, el[1].color = 1.0, lin("#C7CCD1")
                e = el.new(0.08); e.color = lin("#ADB4BB"); e = el.new(0.4); e.color = lin("#BCC2C8")
            _wt.links.new(mr.outputs[0], rp.inputs[0])
            cl = _wt.nodes.new("ShaderNodeTexNoise"); cl.inputs["Scale"].default_value = 2.5; cl.inputs["Detail"].default_value = 6.0
            _wt.links.new(tc.outputs["Generated"], cl.inputs["Vector"])
            ov = _wt.nodes.new("ShaderNodeMix"); ov.data_type = "RGBA"; ov.blend_type = "OVERLAY"; ov.inputs[0].default_value = 0.22
            _wt.links.new(rp.outputs[0], ov.inputs[6]); _wt.links.new(cl.outputs["Color"], ov.inputs[7])
            _wt.links.new(ov.outputs[2], n.inputs["Color"]); n.inputs["Strength"].default_value = float(os.environ.get("RF_RAIN_SKY", "1.5" if NIGHT else "1.0"))
            _hd = os.environ.get("RF_HDRI", "")
            if _hd:   # a photographed overcast sky instead of the drawn one (the Mac's look, user 2 Jan 23:10): real cloud shapes
                if _hd == "1": _hd = "S:/ACViO/Assets/_Channel Assets/Library/06 3D/HDRI skies (Poly Haven, CC0)/overcast_soil_puresky_4k.hdr"
                if not os.path.exists(_hd):
                    _hd = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "blender-assets", "hdri", os.path.basename(_hd))
                if os.path.exists(_hd):
                    _im = bpy.data.images.load(_hd, check_existing=True); _w, _h = _im.size
                    _px = np.empty(_w * _h * 4, np.float32); _im.pixels.foreach_get(_px); _px = _px.reshape(_h, _w, 4)[_h // 2 + _h // 40: _h * 3 // 4, :, :3]
                    _mean = float(_px.mean()) or 1.0                   # the sky band just above the horizon, to set its brightness
                    _tgt = float(os.environ.get("RF_HDRI_LUM", "0.010" if NIGHT else "0.40")); _k = _tgt / _mean
                    _tint = (0.42, 0.52, 0.85) if NIGHT else (0.96, 0.99, 1.04)
                    mp_ = _wt.nodes.new("ShaderNodeMapping"); mp_.inputs["Rotation"].default_value = (0, 0, math.radians(float(os.environ.get("RF_HDRI_ROT", "0"))))
                    _wt.links.new(tc.outputs["Generated"], mp_.inputs[0])
                    ev_ = _wt.nodes.new("ShaderNodeTexEnvironment"); ev_.image = _im; _wt.links.new(mp_.outputs[0], ev_.inputs[0])
                    mt_ = _wt.nodes.new("ShaderNodeMix"); mt_.data_type = "RGBA"; mt_.blend_type = "MULTIPLY"; mt_.inputs[0].default_value = 1.0
                    _wt.links.new(ev_.outputs[0], mt_.inputs[6]); mt_.inputs[7].default_value = tuple(c * _k for c in _tint) + (1,)
                    gl_ = _wt.nodes.new("ShaderNodeMix"); gl_.data_type = "RGBA"; gl_.blend_type = "ADD"
                    gl_.inputs[0].default_value = float(os.environ.get("RF_HDRI_GLOW", "0.5" if NIGHT else "0.0"))   # the city's glow under the clouds
                    _wt.links.new(mt_.outputs[2], gl_.inputs[6]); _wt.links.new(rp.outputs[0], gl_.inputs[7])
                    _wt.links.new(gl_.outputs[2], n.inputs["Color"]); n.inputs["Strength"].default_value = 1.0
                    print("realify_rain: sky from", os.path.basename(_hd), "scale", round(_k, 4), flush=True)
        else:                                            # the light the scene gets from the sky: darker, cooler under rain clouds
            n.inputs["Color"].default_value = lin("#243040" if NIGHT else "#B3BAC2"); n.inputs["Strength"].default_value = float(os.environ.get("RF_RAIN_FILL", "2.2" if NIGHT else "1.0"))
    # the wet mirrors see the rainy sky too (they saw the flat fill light): glossy rays join the camera's
    for mx in [x for x in _wt.nodes if x.bl_idname == "ShaderNodeMixShader"]:
        fl = mx.inputs["Fac"].links
        if fl and fl[0].from_node.bl_idname == "ShaderNodeLightPath":
            lp_ = fl[0].from_node; mm_ = _wt.nodes.new("ShaderNodeMath"); mm_.operation = "MAXIMUM"
            _wt.links.new(lp_.outputs["Is Camera Ray"], mm_.inputs[0]); _wt.links.new(lp_.outputs["Is Glossy Ray"], mm_.inputs[1])
            _wt.links.new(mm_.outputs[0], mx.inputs["Fac"])
    _mo = bpy.data.objects.get("moon")
    if _mo and _mo.type == "LIGHT": _mo.data.energy = 0.0          # no moon under rain clouds
    print("realify_rain: overcast sky, reflections see it", flush=True)
