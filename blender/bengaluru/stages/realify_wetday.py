"""realify_wetday.py: the sky of a day just after the rain (mood "wet"; user, 2 Jan 2027: "Maybe lets show these IT parks
in daylight?"). Broken cumulus over the build's sky texture, seen by the camera AND by reflections (glass, puddles), so
the IT glass gives back blue sky and white cloud, the way real glass towers do. Exec'd by realify.py (scn, os, math).

A cloud layer on a plane: every view direction d meets it at d / d.z, so the cells shrink toward the horizon like
real clouds. Cloud brightness follows the sky's own brightness there (brighter near the sun: a silver lining).
Env: RF_CLOUD_SCALE (0.55), RF_CLOUD_LO / RF_CLOUD_HI (0.52 / 0.64: the coverage edge), RF_CLOUD_K (2.1), RF_CLOUD_SEED.
"""
_wt = scn.world.node_tree; _nw = _wt.nodes.new; _lk = _wt.links.new
_sky = [n for n in _wt.nodes if n.bl_idname == "ShaderNodeTexSky"][0]
_bgc = [n for n in _wt.nodes if n.bl_idname == "ShaderNodeBackground" and n.inputs["Color"].links][0]


def _m(op, a, b=None, clamp=False):
    n = _nw("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: _lk(v, n.inputs[i])
    return n.outputs[0]


def _mr(x, a, b, c=0.0, d=1.0):
    n = _nw("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"; _lk(x, n.inputs["Value"])
    n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = a, b
    n.inputs["To Min"].default_value, n.inputs["To Max"].default_value = c, d
    return n.outputs[0]


_tc = _nw("ShaderNodeTexCoord"); _sp = _nw("ShaderNodeSeparateXYZ"); _lk(_tc.outputs["Generated"], _sp.inputs[0])
_inv = _m("DIVIDE", 1.0, _m("MAXIMUM", _sp.outputs["Z"], 0.035))
_pl = _nw("ShaderNodeVectorMath"); _pl.operation = "SCALE"; _lk(_tc.outputs["Generated"], _pl.inputs[0]); _lk(_inv, _pl.inputs["Scale"])
_off = _nw("ShaderNodeVectorMath"); _off.operation = "ADD"; _lk(_pl.outputs[0], _off.inputs[0])
_sd = float(os.environ.get("RF_CLOUD_SEED", "3.1")); _off.inputs[1].default_value = (_sd * 7.3, _sd * 3.9, 0.0)
_n1 = _nw("ShaderNodeTexNoise"); _n1.inputs["Scale"].default_value = float(os.environ.get("RF_CLOUD_SCALE", "0.55"))
_n1.inputs["Detail"].default_value = 9.0; _n1.inputs["Roughness"].default_value = 0.58; _n1.inputs["Distortion"].default_value = 0.35
_lk(_off.outputs[0], _n1.inputs["Vector"])
_n2 = _nw("ShaderNodeTexNoise"); _n2.inputs["Scale"].default_value = 2.2; _n2.inputs["Detail"].default_value = 5.0
_lk(_off.outputs[0], _n2.inputs["Vector"])
_cov = _mr(_n1.outputs["Fac"], float(os.environ.get("RF_CLOUD_LO", "0.52")), float(os.environ.get("RF_CLOUD_HI", "0.64")))
_cov = _m("MULTIPLY", _cov, _mr(_sp.outputs["Z"], 0.015, 0.2))                   # thinning into the haze at the horizon
_shade = _mr(_n2.outputs["Fac"], 0.3, 0.7, 0.62, 1.0)                              # grey cores, bright edges
_shade = _m("MULTIPLY", _shade, _mr(_n1.outputs["Fac"], 0.56, 0.8, 1.0, 0.72))     # the thick middles darker still
_bw = _nw("ShaderNodeRGBToBW"); _lk(_sky.outputs["Color"], _bw.inputs[0])
_v = _m("MULTIPLY", _m("MULTIPLY", _bw.outputs[0], float(os.environ.get("RF_CLOUD_K", "2.1"))), _shade)
_cg = _nw("ShaderNodeCombineColor"); [_lk(_v, _cg.inputs[i]) for i in range(3)]
_mx = _nw("ShaderNodeMix"); _mx.data_type = "RGBA"; _lk(_cov, _mx.inputs[0]); _lk(_sky.outputs["Color"], _mx.inputs[6]); _lk(_cg.outputs[0], _mx.inputs[7])
_lk(_mx.outputs[2], _bgc.inputs["Color"])
for _x in [x for x in _wt.nodes if x.bl_idname == "ShaderNodeMixShader"]:          # glass and puddles see this sky too
    _fl = _x.inputs["Fac"].links
    if _fl and _fl[0].from_node.bl_idname == "ShaderNodeLightPath":
        _lp = _fl[0].from_node; _mm = _nw("ShaderNodeMath"); _mm.operation = "MAXIMUM"
        _lk(_lp.outputs["Is Camera Ray"], _mm.inputs[0]); _lk(_lp.outputs["Is Glossy Ray"], _mm.inputs[1]); _lk(_mm.outputs[0], _x.inputs["Fac"])
print("realify_wetday: broken cloud over the day sky, reflections see it", flush=True)
