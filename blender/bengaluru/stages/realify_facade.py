"""realify_facade.py: real facades on the buildings near the camera (PC, 2 Jan 2027). Run from realify.py when RF_FAC=1.

The user, 2 Jan: "you were working on the vehicle textures and building textures (I didn't get a final image of it)", and the Mac's
rent towers as the look to reach: up close a wall is not a picture of windows. Within RF_FAC_R metres (default 90) of the camera
(every camera of RF_MOVE / RF_TS too), every building of ACV_buildings and ACV_fill_houses gets, on all its walls, a plaster skin
0.22 m proud of the old wall with real openings: reveals, aluminium or painted frames, a mullion, MS grills on many, glass with a
room behind (curtains, a ceiling light, lit at night), concrete sunshades (chajjas) and sills, floor bands, balconies with railings
and washing, AC units on brackets, drain pipes, and on the ground floor by a road rolling shutters, open shops and blank sign boards.
No text, no brands. Env: RF_FAC_R, RF_FAC_LIT (share of lit rooms at night, 0.55), RF_FAC_E (room light, 3.0).
"""
import bpy, math, os
import numpy as np
from mathutils import Vector

_FR = float(os.environ.get("RF_FAC_R", "90")); _FLIT = float(os.environ.get("RF_FAC_LIT", "0.55")); _FE = float(os.environ.get("RF_FAC_E", "3.0"))
_NIGHT = bool(globals().get("NIGHT")); _WETF = bool(globals().get("RAINDAY") or _NIGHT or globals().get("WETDAY"))
_TEXD = globals().get("TEX") or "S:/ACViO/Assets/_Channel Assets/Library/03 Textures/Poly Haven (CC0)/"
_rg = np.random.default_rng(2701)

# ---- where the cameras will be ----
_cams = []
if os.environ.get("RF_MOVE"):
    _smf = {"__name__": "silk_moves"}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "silk_moves.py"), encoding="utf-8").read(), _smf)
    for _mv in os.environ["RF_MOVE"].split(","):
        for _t in [float(x) for x in os.environ.get("RF_TS", "0,0.5,1").split(",")]:
            _cams.append(np.array(c0 + _smf["pose"](_mv, _t)[0]))
else:
    _cams.append(np.array(bpy.context.scene.camera.matrix_world.translation))
_cams = np.array(_cams)


def _hex(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)


class _Bag:
    """quads of one material, with a face colour, a face value and a 0..1 UV per quad"""
    def __init__(s): s.V, s.C, s.F = [], [], []
    def q(s, a, b, c, d, col=(1, 1, 1), val=0.0):
        s.V += [a, b, c, d]; s.C.append(col); s.F.append(val)
    def box(s, P, s0, s1, d0, d1, z0, z1, col=(1, 1, 1), val=0.0, back=False):
        c = [P(x, d, z) for z in (z0, z1) for x, d in ((s0, d0), (s1, d0), (s1, d1), (s0, d1))]
        fs = ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (0, 3, 2, 1)) if back else ((4, 5, 6, 7), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (0, 3, 2, 1))
        for f in fs: s.q(*(c[i] for i in f), col=col, val=val)
    def make(s, name, mat):
        if not s.V: return None
        n = len(s.V) // 4; me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(v) for v in s.V], [], [tuple(range(4 * i, 4 * i + 4)) for i in range(n)])
        me.materials.append(mat)
        a = me.attributes.new("fc", "FLOAT_COLOR", "FACE"); a.data.foreach_set("color", np.c_[np.array(s.C, np.float32), np.ones(n, np.float32)].ravel())
        b = me.attributes.new("fv", "FLOAT", "FACE"); b.data.foreach_set("value", np.array(s.F, np.float32))
        uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", np.tile(np.array([0, 0, 1, 0, 1, 1, 0, 1], np.float32), n))
        me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


# ---- materials ----
def _mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    return m, nt, nt.nodes["Principled BSDF"]


def _nn(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        if k in n.inputs: n.inputs[k].default_value = v
        else: setattr(n, k, v)
    return n


def _att(nt, name, col=True):
    a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = name; a.attribute_type = "GEOMETRY"
    return a.outputs["Color" if col else "Fac"]


def _tex(nt, fname, scale, data=False):
    p = os.path.join(_TEXD, fname)
    if not os.path.exists(p): return None
    im = bpy.data.images.load(p, check_existing=True)
    if data: im.colorspace_settings.name = "Non-Color"
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = im; t.projection = "BOX"; t.projection_blend = 0.2
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = _nn(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0]); return t


def _mul(nt, a, b, fac=1.0):
    m = _nn(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); m.inputs[0].default_value = fac
    (nt.links.new(a, m.inputs[6]) if not isinstance(a, tuple) else setattr(m.inputs[6], "default_value", a + (1,)))
    (nt.links.new(b, m.inputs[7]) if not isinstance(b, tuple) else setattr(m.inputs[7], "default_value", b + (1,)))
    return m.outputs[2]


def _plaster(name, fname, scale, rough_dry, streaks=True):
    """a painted wall: the face colour x the plaster photo x rain streaks running down; glossier where wet"""
    m, nt, bs = _mat(name); L = nt.links.new
    col = _att(nt, "fc"); t = _tex(nt, fname + "_diff_2k.jpg", scale)
    c = col
    if t is not None:
        hs = _nn(nt, "ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.0; hs.inputs["Value"].default_value = 1.25; L(t.outputs["Color"], hs.inputs["Color"])
        c = _mul(nt, col, hs.outputs[0], 0.85)
    if streaks:   # rain streaks: noise stretched down the wall, darker and wetter
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = _nn(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.55, 0.55, 0.07)
        L(tc.outputs["Object"], mp.inputs[0]); nz = _nn(nt, "ShaderNodeTexNoise", Scale=2.2, Detail=3.0, Roughness=0.5); L(mp.outputs[0], nz.inputs["Vector"])
        rp = _nn(nt, "ShaderNodeMapRange", **{"From Min": 0.52, "From Max": 0.78, "To Max": 0.55}); L(nz.outputs["Fac"], rp.inputs[0])
        dk = _nn(nt, "ShaderNodeMix", data_type="RGBA"); L(rp.outputs[0], dk.inputs[0]); L(c, dk.inputs[6]); L(_mul(nt, c, (0.66, 0.64, 0.6)), dk.inputs[7]); c = dk.outputs[2]
        rr = _nn(nt, "ShaderNodeMapRange", **{"From Min": 0.5, "From Max": 0.7, "To Min": rough_dry, "To Max": (0.32 if _WETF else rough_dry - 0.1)}); L(nz.outputs["Fac"], rr.inputs[0]); L(rr.outputs[0], bs.inputs["Roughness"])
    else:
        bs.inputs["Roughness"].default_value = rough_dry
    ao = _nn(nt, "ShaderNodeAmbientOcclusion", samples=8); ao.inputs["Distance"].default_value = 0.6; L(c, ao.inputs["Color"])
    aom = _nn(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); aom.inputs[0].default_value = 0.55; L(c, aom.inputs[6]); L(ao.outputs["AO"], aom.inputs[7])
    L(aom.outputs[2], bs.inputs["Base Color"])
    n = _tex(nt, fname + "_nor_gl_2k.jpg", scale, data=True)
    if n is not None:
        nm = _nn(nt, "ShaderNodeNormalMap", Strength=0.5); L(n.outputs["Color"], nm.inputs["Color"]); L(nm.outputs[0], bs.inputs["Normal"])
    return m


def _flat(name, rough=0.5, metal=0.0, spec=0.5):
    m, nt, bs = _mat(name); L = nt.links.new
    L(_att(nt, "fc"), bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = rough * (0.6 if _WETF else 1.0); bs.inputs["Metallic"].default_value = metal
    return m


def _glass():
    """the window: glass over a room. UV 0..1 across the opening: curtains at the sides, a ceiling light, lit rooms at night"""
    m, nt, bs = _mat("FAC_glass"); L = nt.links.new
    uv = nt.nodes.new("ShaderNodeUVMap"); sp = _nn(nt, "ShaderNodeSeparateXYZ"); L(uv.outputs[0], sp.inputs[0])
    col = _att(nt, "fc"); val = _att(nt, "fv", col=False)
    def M(op, a, b=0.0):
        x = _nn(nt, "ShaderNodeMath", operation=op)
        for i, v in enumerate((a, b)):
            (L(v, x.inputs[i]) if hasattr(v, "node") else setattr(x.inputs[i], "default_value", v))
        return x.outputs[0]
    # curtain: fv's fraction picks how far each side is drawn
    cw = M("MULTIPLY", M("FRACT", M("MULTIPLY", val, 7.0)), 0.42)
    curt = M("MAXIMUM", M("LESS_THAN", sp.outputs[0], cw), M("GREATER_THAN", sp.outputs[0], M("SUBTRACT", 1.0, cw)))
    lit = M("GREATER_THAN", val, 1.0 - _FLIT) if _NIGHT else M("MULTIPLY", val, 0.0)
    # room light: brighter at the top (the tube or bulb), curtains glow in their own colour
    grad = M("ADD", 0.45, M("MULTIPLY", sp.outputs[1], 0.75))
    warm = _nn(nt, "ShaderNodeMix", data_type="RGBA"); L(M("GREATER_THAN", M("FRACT", M("MULTIPLY", val, 13.0)), 0.35), warm.inputs[0])
    warm.inputs[6].default_value = _hex("#EAF1FF") + (1,); warm.inputs[7].default_value = _hex("#FFC27A") + (1,)
    ec = _nn(nt, "ShaderNodeMix", data_type="RGBA"); L(curt, ec.inputs[0]); L(warm.outputs[2], ec.inputs[6]); L(_mul(nt, col, warm.outputs[2]), ec.inputs[7])
    L(ec.outputs[2], bs.inputs["Emission Color"])
    es = M("MULTIPLY", M("MULTIPLY", lit, grad), M("MULTIPLY", M("ADD", 1.0, M("MULTIPLY", curt, -0.55)), _FE))
    L(es, bs.inputs["Emission Strength"])
    # by day: dark glass that mirrors the sky, curtains seen faintly behind it
    bc = _nn(nt, "ShaderNodeMix", data_type="RGBA"); L(curt, bc.inputs[0]); bc.inputs[6].default_value = _hex("#0E1114") + (1,); L(_mul(nt, col, (0.35, 0.35, 0.35)), bc.inputs[7])
    L(bc.outputs[2], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.04
    for k, v in (("Specular IOR Level", 0.9), ("IOR", 1.52)):
        if k in bs.inputs: bs.inputs[k].default_value = v
    return m


def _shutter():
    m, nt, bs = _mat("FAC_shutter"); L = nt.links.new
    L(_att(nt, "fc"), bs.inputs["Base Color"]); bs.inputs["Metallic"].default_value = 0.6; bs.inputs["Roughness"].default_value = 0.42
    tc = nt.nodes.new("ShaderNodeTexCoord"); w = _nn(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z", Scale=9.0)
    mp = _nn(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 1); L(tc.outputs["Object"], mp.inputs[0]); L(mp.outputs[0], w.inputs["Vector"])
    bp = _nn(nt, "ShaderNodeBump", Strength=0.35, Distance=0.02); L(w.outputs["Fac"], bp.inputs["Height"]); L(bp.outputs[0], bs.inputs["Normal"])
    return m


def _glow(name, k_day=0.0, k_night=4.0):
    m, nt, bs = _mat(name); L = nt.links.new
    c = _att(nt, "fc"); L(c, bs.inputs["Base Color"]); L(c, bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = k_night if _NIGHT else k_day
    bs.inputs["Roughness"].default_value = 0.5; return m


_M = {"wall": _plaster("FAC_wall", "painted_plaster_wall", 0.45, 0.82), "trim": _plaster("FAC_trim", "concrete_wall_006", 0.5, 0.86),
      "frame": _flat("FAC_frame", 0.35, 0.55), "grill": _flat("FAC_grill", 0.45, 0.35), "glass": _glass(), "ac": _flat("FAC_ac", 0.55),
      "dark": _flat("FAC_dark", 0.7), "pipe": _flat("FAC_pipe", 0.4), "cloth": _flat("FAC_cloth", 0.9), "shutter": _shutter(),
      "shop": _glow("FAC_shopin", 5.0, 9.0), "sign": _glow("FAC_sign", 0.0, 1.3), "goods": _flat("FAC_goods", 0.6)}
_B = {k: _Bag() for k in _M}

WALLC = [_hex(h) for h in ("#EFE6D2", "#F3F1EC", "#E6D08A", "#A9D3B0", "#93BEDF", "#E8A47E", "#F0DDA6", "#C9B6DE", "#DDA98F", "#BFD98E", "#D7D5CF", "#C8795A", "#7FB9B0", "#EDC860")]
FRAMEC = [_hex(h) for h in ("#8E9499", "#B8BDC1", "#2F4A3A", "#34506A", "#E9E6DF", "#5A4636")]
GRILLC = [_hex(h) for h in ("#2A2B2C", "#2E3B33", "#3A3F46", "#E6E3DA")]
CURTC = [_hex(h) for h in ("#E9DCC0", "#D9A441", "#E3C7B0", "#B5573A", "#EAD9A8", "#C98A4A", "#8FA7C4", "#E9DCC0")]
CLOTHC = [_hex(h) for h in ("#B83A32", "#2F5D8A", "#E0B23C", "#EDE7DA", "#3F7F5A", "#7A3F6B", "#D9D2C4")]
SHOPIN = [_hex(h) for h in ("#E8E2D4", "#CFE3E8", "#D8EBD2", "#F0D9C8", "#E6E0F0", "#F2EBD9")]
GOODC = [_hex(h) for h in ("#C8322E", "#1F5FA8", "#E8B321", "#1E7F4E", "#F2F0EA", "#E26A1C", "#6B3FA0", "#2A2A2A", "#D8C9A8", "#4FA3C7")]
# no orange-white-green side by side (it reads as the flag): reds, blues, yellow, cream, maroon, teal, purple only
SIGNC = [_hex(h) for h in ("#C8322E", "#1F5FA8", "#E8B321", "#F2E6C8", "#7A1F2B", "#1D7A86", "#5B3A8C", "#24408E")]
_ROADS = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("ACV_road")]
_dgf = bpy.context.evaluated_depsgraph_get()


def _near_road(p, n):
    """is there a road within 14 m in front of this wall's foot (a shop front) or behind the camera side"""
    for o in _ROADS:
        mi = o.matrix_world.inverted()
        for d_ in (3.0, 7.0, 11.0, 14.0):
            q = p + n * d_
            ok, loc, nor, idx = o.ray_cast(mi @ Vector((q[0], q[1], q[2] + 60)), (mi.to_3x3() @ Vector((0, 0, -1))).normalized(), depsgraph=_dgf)
            if ok: return True
    return False


_TER = bpy.data.objects.get("ACV_terrain"); _FSKIN = 0.5


def _ground(x, y, z):
    if _TER is None: return z
    mi = _TER.matrix_world.inverted()
    ok, loc, nor, idx = _TER.ray_cast(mi @ Vector((x, y, z + 80)), (mi.to_3x3() @ Vector((0, 0, -1))).normalized(), depsgraph=_dgf)
    return (_TER.matrix_world @ loc).z if ok else z


def _facade(p0, p1, z0, z1, n, bcol, bi, shopok, atground):
    """one wall from p0 to p1 (its foot), z0..z1, outward normal n (horizontal); s runs left to right seen from outside"""
    u = (p1 - p0); w = float(np.linalg.norm(u[:2]))
    if w < 2.4 or z1 - z0 < 2.6: return 0
    u = u / w; SK = 0.22
    def P(s, d, z): return (p0[0] + u[0] * s + n[0] * d, p0[1] + u[1] * s + n[1] * d, z)
    r = np.random.default_rng(bi * 7919 + int(w * 10) + int(z0 * 3))
    B = _B; Wq = B["wall"]; T = B["trim"]; H = z1 - z0
    gh = min(3.3, H - 0.2); fh = 3.05
    upper = max(0, int((H - gh) / fh))
    shop = shopok and atground and r.random() < 0.85
    bw = float(r.choice((2.9, 3.2, 3.5))); m = max(1, int(w / bw)); mg = (w - m * bw) / 2
    ww = min(bw - 0.9, float(r.choice((1.2, 1.5, 1.8)))); wh = 1.35; sill = 0.9
    fcol = FRAMEC[r.integers(len(FRAMEC))]; gcol = GRILLC[r.integers(len(GRILLC))]; grills = r.random() < 0.65
    chajja = r.random() < 0.7; bands = r.random() < 0.5; balc_p = 0.22 if r.random() < 0.7 else 0.0
    lite = tuple(min(1, c * 1.05) for c in bcol)
    def rect(s0, s1, za, zb, d=SK):
        if s1 - s0 < 0.01 or zb - za < 0.01: return
        Wq.q(P(s0, d, za), P(s1, d, za), P(s1, d, zb), P(s0, d, zb), col=bcol)
    def bay(k): return (0.0 if k == 0 else mg + k * bw), (w if k == m - 1 else mg + (k + 1) * bw)
    # corners of the skin and the parapet
    Wq.q(P(0, SK, z0 - _FSKIN), P(0, 0, z0 - _FSKIN), P(0, 0, z1 + 0.75), P(0, SK, z1 + 0.75), col=bcol)
    Wq.q(P(w, 0, z0 - _FSKIN), P(w, SK, z0 - _FSKIN), P(w, SK, z1 + 0.75), P(w, 0, z1 + 0.75), col=bcol)
    T.box(P, -0.02, w + 0.02, -0.05, SK + 0.06, z1 + 0.75, z1 + 0.85, col=lite)
    rect(0, w, z0 + gh + upper * fh, z1 + 0.75)
    def windows(zf, top_band=True, balcs=True):
        """one floor of windows (or balcony doors) from zf to zf + fh"""
        if top_band: rect(0, w, zf + sill + wh, zf + fh)
        if bands: T.box(P, -0.02, w + 0.02, SK, SK + 0.05, zf - 0.08, zf + 0.08, col=lite)
        for k in range(m):
            bs0, bs1 = bay(k); cx = mg + (k + 0.5) * bw; balc = balcs and r.random() < balc_p
            a_, b_ = (cx - 0.65, cx + 0.65) if balc else (cx - ww / 2, cx + ww / 2)
            zlo = zf + (0.05 if balc else sill); zhi = zf + (2.2 if balc else sill + wh)
            rect(bs0, a_, zf, zf + sill + wh); rect(b_, bs1, zf, zf + sill + wh)          # piers, down to the floor
            rect(a_, b_, zf, zlo)                                                          # under the window
            if balc: rect(a_, b_, zhi, zf + sill + wh)
            for q_ in ((P(a_, SK, zlo), P(a_, 0.04, zlo), P(a_, 0.04, zhi), P(a_, SK, zhi)), (P(b_, 0.04, zlo), P(b_, SK, zlo), P(b_, SK, zhi), P(b_, 0.04, zhi)),
                       (P(a_, 0.04, zlo), P(a_, SK, zlo), P(b_, SK, zlo), P(b_, 0.04, zlo)), (P(a_, SK, zhi), P(a_, 0.04, zhi), P(b_, 0.04, zhi), P(b_, SK, zhi))):
                Wq.q(*q_, col=tuple(c * 0.9 for c in bcol))
            B["glass"].q(P(a_, 0.05, zlo), P(b_, 0.05, zlo), P(b_, 0.05, zhi), P(a_, 0.05, zhi), col=CURTC[r.integers(len(CURTC))], val=float(r.random()))
            fw_ = 0.05
            for s0, s1, za, zb in ((a_, a_ + fw_, zlo, zhi), (b_ - fw_, b_, zlo, zhi), (a_, b_, zlo, zlo + fw_), (a_, b_, zhi - fw_, zhi), (cx - 0.025, cx + 0.025, zlo, zhi)):
                B["frame"].box(P, s0, s1, 0.05, 0.1, za, zb, col=fcol)
            if not balc:
                T.box(P, a_ - 0.08, b_ + 0.08, SK, SK + 0.07, zlo - 0.06, zlo, col=lite)                          # sill
                if chajja: T.box(P, a_ - 0.2, b_ + 0.2, SK, SK + 0.55, zhi + 0.12, zhi + 0.2, col=lite)           # sunshade
                if grills:
                    nb = max(3, int((b_ - a_) / 0.13))
                    for i in range(1, nb):
                        s_ = a_ + (b_ - a_) * i / nb; B["grill"].box(P, s_ - 0.008, s_ + 0.008, 0.13, 0.15, zlo, zhi, col=gcol)
                    for zz in (zlo + 0.03, zhi - 0.03, (zlo + zhi) / 2):
                        B["grill"].box(P, a_, b_, 0.13, 0.155, zz - 0.012, zz + 0.012, col=gcol)
                if r.random() < 0.14:   # an AC unit on a bracket under the window
                    s0 = cx + float(r.choice((-0.5, 0.1))) * ww; B["ac"].box(P, s0, s0 + 0.78, SK, SK + 0.3, zlo - 0.72, zlo - 0.18, col=_hex("#ECEBE6"))
                    B["dark"].q(P(s0 + 0.06, SK + 0.305, zlo - 0.66), P(s0 + 0.5, SK + 0.305, zlo - 0.66), P(s0 + 0.5, SK + 0.305, zlo - 0.24), P(s0 + 0.06, SK + 0.305, zlo - 0.24), col=_hex("#3A3C3E"))
            else:      # a balcony: slab, railing, washing
                T.box(P, a_ - 0.5, b_ + 0.5, SK, SK + 1.05, zf - 0.02, zf + 0.12, col=lite)
                rl = SK + 1.0; nb = int((b_ - a_ + 1.0) / 0.11)
                for i in range(nb + 1):
                    s_ = a_ - 0.5 + (b_ - a_ + 1.0) * i / nb; B["grill"].box(P, s_ - 0.01, s_ + 0.01, rl - 0.02, rl, zf + 0.12, zf + 1.05, col=gcol)
                for s_ in (a_ - 0.5, b_ + 0.5):
                    for i in range(8):
                        d_ = SK + 1.0 * i / 7; B["grill"].box(P, s_ - 0.01, s_ + 0.01, d_ - 0.01, d_ + 0.01, zf + 0.12, zf + 1.05, col=gcol)
                B["grill"].box(P, a_ - 0.5, b_ + 0.5, rl - 0.03, rl + 0.01, zf + 1.02, zf + 1.07, col=gcol)
                for i in range(int(r.integers(0, 4))):   # washing on the rail
                    s_ = a_ - 0.3 + r.random() * (b_ - a_ + 0.6); cw = r.uniform(0.25, 0.6); ch = r.uniform(0.35, 0.8)
                    B["cloth"].q(P(s_, rl + 0.03, zf + 1.05 - ch), P(s_ + cw, rl + 0.03, zf + 1.05 - ch), P(s_ + cw, rl + 0.03, zf + 1.05), P(s_, rl + 0.03, zf + 1.05), col=CLOTHC[r.integers(len(CLOTHC))])
    # ground floor: shops by a road, else a plinth and windows
    if shop:   # the shops come forward under the first floor's slab, as most do here: a real box with depth, shelves, a tube light
        D = float(r.choice((1.8, 2.2, 2.6))); zs = z0 + 0.2; zt = z0 + gh - 0.2
        rect(0, w, z0 - _FSKIN, z0 + gh)                                                            # the old wall: the shops' back wall
        T.box(P, -0.05, w + 0.05, SK, D + 0.1, zt, zt + 0.22, col=lite)                          # the slab over the shops
        T.box(P, 0.0, w, SK, D, z0 - _FSKIN + 0.1, zs, col=_hex("#A29D94"))                               # the raised floor
        T.box(P, 0.0, w, D, D + 0.32, z0 - _FSKIN + 0.1, z0 + 0.02, col=_hex("#8E8A82"))                  # one step down to the road
        cuts = [0.0] + [mg + k * bw for k in range(1, m)] + [w]
        for c_ in cuts:                                                                           # piers between the shops
            a0, a1 = max(-0.02, c_ - 0.14), min(w + 0.02, c_ + 0.14); Wq.box(P, a0, a1, SK, D, zs, zt, col=bcol)
        for k in range(m):
            s0, s1 = cuts[k] + 0.14, cuts[k + 1] - 0.14
            if s1 - s0 < 1.2: continue
            ic = SHOPIN[r.integers(len(SHOPIN))]
            Wq.q(P(s0, SK + 0.01, zs), P(s1, SK + 0.01, zs), P(s1, SK + 0.01, zt), P(s0, SK + 0.01, zt), col=ic)        # inside, painted
            for sa, sb in ((s0, s0 + 0.01), (s1 - 0.01, s1)):
                pass
            Wq.q(P(s0 + 0.005, D, zs), P(s0 + 0.005, SK, zs), P(s0 + 0.005, SK, zt), P(s0 + 0.005, D, zt), col=ic)        # side walls inside
            Wq.q(P(s1 - 0.005, SK, zs), P(s1 - 0.005, D, zs), P(s1 - 0.005, D, zt), P(s1 - 0.005, SK, zt), col=ic)
            B["shop"].box(P, s0 + 0.3, s1 - 0.3, SK + 0.5, SK + 0.56, zt - 0.06, zt - 0.02, col=(1.0, 0.97, 0.9) if r.random() < 0.5 else (0.9, 0.96, 1.0))   # the tube
            if r.random() < 0.8:                                                                  # shelves of goods on the back wall
                for lv in range(4):
                    zz = zs + 0.35 + lv * 0.55; B["frame"].box(P, s0 + 0.1, s1 - 0.1, SK, SK + 0.45, zz - 0.03, zz, col=_hex("#B8B2A6"))
                    x_ = s0 + 0.15
                    while x_ < s1 - 0.3:
                        gw = float(r.uniform(0.12, 0.4)); gh_ = float(r.uniform(0.15, 0.42))
                        if r.random() < 0.85: B["goods"].box(P, x_, min(x_ + gw, s1 - 0.15), SK + 0.05, SK + float(r.uniform(0.25, 0.42)), zz, zz + gh_, col=GOODC[r.integers(len(GOODC))])
                        x_ += gw + 0.03
            if r.random() < 0.6:                                                                  # open: the shutter rolled up into its box
                B["shutter"].box(P, s0, s1, D - 0.34, D - 0.04, zt - 0.34, zt, col=(0.55, 0.56, 0.57))
                if r.random() < 0.6:                                                              # a counter or crates at the front
                    B["goods"].box(P, s0 + 0.2, s0 + 0.2 + float(r.uniform(0.8, 1.6)), D - 0.9, D - 0.3, zs, zs + 0.85, col=GOODC[r.integers(len(GOODC))])
            else:
                B["shutter"].q(P(s0, D - 0.05, zs), P(s1, D - 0.05, zs), P(s1, D - 0.05, zt), P(s0, D - 0.05, zt), col=(0.5, 0.52, 0.53) if r.random() < 0.6 else _hex("#7D8A6E"))
            if r.random() < 0.8:                                                                  # a blank sign board on the slab's edge (no text, no brand)
                B["sign"].box(P, s0 - 0.1, s1 + 0.1, D + 0.1, D + 0.2, zt + 0.05, zt + 0.85, col=SIGNC[r.integers(len(SIGNC))])
        f0 = 0
    else:
        rect(0, w, z0 - _FSKIN, z0 + (0.6 if atground else 0.0))
        if atground: T.box(P, -0.02, w + 0.02, SK, SK + 0.06, z0 + 0.5, z0 + 0.6, col=lite)    # plinth
        gz0 = z0 + (0.6 if atground else 0.0)
        windows(z0 + (0.3 if atground else 0.0), top_band=False, balcs=False); rect(0, w, z0 + (0.3 if atground else 0.0) + sill + wh, z0 + gh)
        f0 = 0
    for f in range(upper):
        windows(z0 + gh + f * fh)
    pipe_s = [mg * 0.5 + 0.1] if w > 6 else []
    if w > 14: pipe_s.append(w - mg * 0.5 - 0.1)
    for s_ in pipe_s:   # drain pipes, top to bottom
        B["pipe"].box(P, s_ - 0.055, s_ + 0.055, SK, SK + 0.11, z0 - 0.3, z1 + 0.7, col=_hex("#5E6266") if r.random() < 0.6 else _hex("#D8D6D0"))
    return 1


# ---- the buildings near the camera: every wall of each ----
_nw = 0; _nb = 0
for _on in ("ACV_buildings", "ACV_fill_houses"):
    _o = bpy.data.objects.get(_on)
    if _o is None: continue
    _me = _o.data; _mw = np.array(_o.matrix_world); _nv = len(_me.vertices)
    _co = np.empty(_nv * 3, np.float32); _me.vertices.foreach_get("co", _co); _co = (np.c_[_co.reshape(-1, 3), np.ones(_nv)] @ _mw.T)[:, :3]
    _np_ = len(_me.polygons); _ls = np.empty(_np_, np.int32); _me.polygons.foreach_get("loop_start", _ls); _lt = np.empty(_np_, np.int32); _me.polygons.foreach_get("loop_total", _lt)
    _lv = np.empty(len(_me.loops), np.int32); _me.loops.foreach_get("vertex_index", _lv)
    _ctr = np.empty(_np_ * 3, np.float32); _me.polygons.foreach_get("center", _ctr); _ctr = (np.c_[_ctr.reshape(-1, 3), np.ones(_np_)] @ _mw.T)[:, :3]
    _dmin = np.min(np.linalg.norm(_ctr[None, :, :2] - _cams[:, None, :2], axis=2), axis=0)
    _near = np.nonzero(_dmin < _FR + 40)[0]
    if not len(_near): continue
    # buildings = groups of faces that share vertices (union-find over the near faces)
    _par = {}
    def _find(a):
        while _par.get(a, a) != a:
            _par[a] = _par.get(_par[a], _par[a]); a = _par[a]
        return a
    for pi in _near:
        vs = _lv[_ls[pi]:_ls[pi] + _lt[pi]]; r0 = _find(int(vs[0]))
        for v in vs[1:]:
            rv = _find(int(v))
            if rv != r0: _par[rv] = r0
    _groups = {}
    for pi in _near:
        _groups.setdefault(_find(int(_lv[_ls[pi]])), []).append(pi)
    for gk, faces in _groups.items():
        if np.min(_dmin[faces]) > _FR: continue
        bi = (int(gk) * 2654435761 + len(_on) * 97) % 4294967296; bcol = WALLC[bi % len(WALLC)]; bi %= 100000; done = 0
        for pi in faces:
            if _lt[pi] != 4: continue
            V4 = _co[_lv[_ls[pi]:_ls[pi] + 4]]
            zs = V4[:, 2]
            if zs.max() - zs.min() < 2.6: continue
            e = V4.max(0)[:2] - V4.min(0)[:2]
            lo = np.argsort(zs)[:2]; pa, pb = V4[lo[0]].copy(), V4[lo[1]].copy()
            hz = np.hypot(*(pb - pa)[:2])
            if hz < 2.4: continue
            # outward normal (horizontal), from the mesh normal
            nrm = np.array(_o.matrix_world.to_3x3() @ _me.polygons[int(pi)].normal); nrm[2] = 0; ln = np.linalg.norm(nrm)
            if ln < 0.9: continue
            nrm /= ln
            t_ = np.array([pb[0] - pa[0], pb[1] - pa[1], 0]); cr = t_[0] * nrm[1] - t_[1] * nrm[0]
            if cr > 0: pa, pb = pb, pa                             # walk the wall left to right as seen from outside
            z0, z1 = float(zs.min()), float(zs.max())
            foot = np.array([(pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2, z0])
            # the ground along the wall (user, 3 Jan: "Fix every issue you find"): the map's walls start 2 to 4 m under the ground, or
            # over it; a wall at the ground starts its ground floor at the ground's mean height along it, its skin reaching the lowest
            gs = [_ground(q[0], q[1], z0) for q in (pa, foot, pb)]; zg = float(np.mean(gs))
            atg = z0 - zg < 1.5
            if atg: z0 = zg
            _FSKIN = max(0.5, z0 - min(gs) + 0.35) if atg else 0.5
            globals()["_FSKIN"] = _FSKIN
            if z1 - z0 < 2.6: continue
            done += _facade(np.array([pa[0], pa[1], z0]), np.array([pb[0], pb[1], z0]), z0, z1, nrm, bcol, bi, atg and _near_road(foot, nrm), atg)
        _nw += done; _nb += 1 if done else 0

for k, b in _B.items():
    b.make("FAC_" + k, _M[k])
print("realify_facade: %d walls on %d buildings within %.0f m of %d camera(s); quads %s" % (_nw, _nb, _FR, len(_cams), {k: len(b.V) // 4 for k, b in _B.items()}), flush=True)
