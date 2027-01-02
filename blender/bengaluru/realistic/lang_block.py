# Shot 5.7, 107 languages (run inside render_still.py with UL_BLOCK=lang_block.py, look "night", the Ulsoor scene). Mac, 2 Jan 2027.
# 25 language names, each in its own script, stand as lit signs on real roofs round Ulsoor Lake and mirror in the water. 22 are the scheduled languages of the
# 2011 census, the other 3 are Tulu, Kodava and English. Kannada is the largest and the only terracotta one. The roofs are the map's; the signs are ours.
# Letters come from lang_words.json (lang_glyphs.swift: shaped by macOS, so the Indian scripts join correctly).
# Env: LG_EYE "x,y,h" (from where the roofs must be seen), LG_HEAD heading, LG_N how many are on, LG_K light, LG_SIZE, LG_LIST=1 only prints the places.
import json as _j
from mathutils import Vector as _V
_ex, _ey, _eh = [float(v) for v in E("LG_EYE", "60,-60,3").split(",")]; _hd = float(E("LG_HEAD", "62")); _on = int(E("LG_N", "25")); _k = float(E("LG_K", "5")); _sz = float(E("LG_SIZE", "1"))
WORDS = _j.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lang_words.json"))); assert len(WORDS) == 25
LCOL = ["#FFD9A0", "#FFC46B", "#BFE3E6", "#FFF1DC", "#F2B8A8", "#9CCFD8", "#FFE08A", "#D9E4FF"]; TERRA = "#FF5A24"
_D = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "stages", "lpcity", "lake_ulsoor.npz")); _n = _D["bn"].astype(int); _o = np.r_[0, np.cumsum(_n)]; _bp = _D["bpts"].astype(float); _c = np.add.reduceat(_bp, _o[:-1], 0) / _n[:, None]
bpy.context.view_layer.update(); _dg = bpy.context.evaluated_depsgraph_get(); _eye = _V((_ex, _ey, LVL + _eh)); _roof = bpy.data.objects["UL_roofs"]
_dx, _dy = _c[:, 0] - _ex, _c[:, 1] - _ey; _dist = np.hypot(_dx, _dy); _rel = (np.degrees(np.arctan2(_dx, _dy)) - _hd + 180) % 360 - 180; _fov = float(E("LG_FOV", "31")); CANDS = []
for i in np.where((np.abs(_rel) < _fov) & (_dist > 90) & (_dist < float(E("LG_FAR", "900"))))[0]:
    p = _bp[_o[i]:_o[i + 1]]; u = np.array([_dx[i], _dy[i]]) / _dist[i]; s = np.array([u[1], -u[0]]); w = np.ptp(p @ s)
    if w < 9: continue
    ok, loc, *_r = _roof.ray_cast(_V((_c[i, 0], _c[i, 1], 2000)), _V((0, 0, -1)))
    if not ok: continue
    CANDS.append((i, float(_rel[i]), float(_dist[i]), float(w), float(loc.z), s, u))
print("lang: roofs in the view", len(CANDS), flush=True)
def seen(P, ids=None):
    d = P - _eye; L_ = d.length; ok, loc, *_r = sc.ray_cast(_dg, _eye, d.normalized(), distance=L_ - .5); return not ok
ORDER = ["Kannada", "Tamil", "Telugu", "Urdu", "Hindi", "Malayalam"] + [x["key"] for x in WORDS if x["key"] not in ("Kannada", "Tamil", "Telugu", "Urdu", "Hindi", "Malayalam")]; WD = {x["key"]: x for x in WORDS}; taken, PLACED = [], []
def try_place(word, front):                   # the nearest roof in view with room for the word, no two words over each other in the picture
    a = WD[word]; P = np.array([q for l in a["loops"] for q in l]); lo, hi = P.min(0), P.max(0); asp = (hi[0] - lo[0]) / (hi[1] - lo[1]); best = None
    for c in CANDS:
        i, rel, dist_, w, zr, s, u = c
        if any(i == q["roof"] for q in PLACED): continue
        want = (.060 if word == "Kannada" else .034 if front else .024) * dist_ * _sz; H_ = min(want, 9.5 if word == "Kannada" else 6.5, w * 1.1 / asp)      # height in metres; the word stays on its roof
        if H_ < (4.2 if word == "Kannada" else 2.2): continue
        half = math.degrees(math.atan(H_ * asp / 2 / dist_)) + .35; zc = zr + 1.6 + H_ / 2; el = math.degrees(math.atan((zc - LVL - _eh) / dist_)); eh_ = math.degrees(math.atan(H_ / 2 / dist_)) + .25
        if any(abs(rel - t[0]) < half + t[1] and abs(el - t[2]) < eh_ + t[3] for t in taken): continue
        base = _V((_c[i, 0] - u[0] * 1.5, _c[i, 1] - u[1] * 1.5, zc)); pts = [base + _V((s[0], s[1], 0)) * (f * H_ * asp / 2) + _V((0, 0, g_ * H_ / 2)) for f in (-.9, -.45, 0, .45, .9) for g_ in (-.8, .8)]; vis = np.mean([seen(q) for q in pts])
        if vis < .9: continue
        px = H_ / dist_; score = px * (2.2 if word == "Kannada" and abs(rel) < 12 else 1) - (.004 * abs(rel) / 10)
        if best is None or score > best[0]: best = (score, c, H_, asp, zc, half, el, eh_, lo, hi, vis)
    if best is None: return False
    _, c, H_, asp, zc, half, el, eh_, lo, hi, vis = best; taken.append((c[1], half, el, eh_)); PLACED.append(dict(word=word, roof=int(c[0]), rel=c[1], dist=c[2], zr=c[4], H=H_, W=H_ * asp, s=c[5], u=c[6], zc=zc, lo=lo, hi=hi)); return True
miss = [w_ for k_, w_ in enumerate(ORDER) if not try_place(w_, k_ < 6)]
for q in PLACED: print(f"lang: {q['word']:10s} roof {q['roof']:6d} {q['dist']:5.0f} m  side {q['rel']:6.1f}  {q['W']:.1f} x {q['H']:.1f} m  height in the picture {q['H'] / q['dist'] * 1920 * LENS / 36:.0f} px", flush=True)
print("lang: placed", len(PLACED), "no roof for", miss, flush=True)
if E("LG_LIST") == "1": sys.exit(0)
steel = bpy.data.materials.new("LG_steel"); _p = next(n for n in steel.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); _p.inputs["Base Color"].default_value = nlin("#2B2E31"); _p.inputs["Metallic"].default_value = .8; _p.inputs["Roughness"].default_value = .45
for n_, q in enumerate(PLACED):
    a = WD[q["word"]]; lit = n_ < _on; col = TERRA if q["word"] == "Kannada" else LCOL[n_ % len(LCOL)]; m = emat(f"LG_{q['word']}", col, (_k * (1.15 if q["word"] == "Kannada" else 1)) if lit else .03, True); k_ = q["H"] / (q["hi"][1] - q["lo"][1]); mx = (q["lo"][0] + q["hi"][0]) / 2; my = (q["lo"][1] + q["hi"][1]) / 2
    face = math.atan2(q["s"][1], q["s"][0]); org = _V((_c[q["roof"], 0] - q["u"][0] * 1.5, _c[q["roof"], 1] - q["u"][1] * 1.5, q["zc"]))
    for gid in sorted(set(a["gi"])):            # one curve for each letter shape: where joined letters overlap they must not cut holes in each other
        cu = bpy.data.curves.new(f"LG_{q['word']}_{gid}", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = .12; cu.materials.append(m)
        for l, g_ in zip(a["loops"], a["gi"]):
            if g_ != gid: continue
            l = l[:-1] if l[0] == l[-1] else l; sp_ = cu.splines.new("POLY"); sp_.points.add(len(l) - 1); sp_.use_cyclic_u = True
            for t_, (x_, y_) in zip(sp_.points, l): t_.co = ((x_ - mx) * k_, (y_ - my) * k_, 0, 1)
        ob = bpy.data.objects.new(cu.name, cu); ob.location = org; ob.rotation_euler = (math.pi / 2, 0, face); sc.collection.objects.link(ob)
    bars, W_, H_ = [], q["W"], q["H"]; zb = -H_ / 2 - 1.5      # the frame behind: rails, posts down to the roof, slanted stays
    def bar(x0, z0, x1, z1, y0=.35, y1=.35, t=.06):
        A, B_ = np.array([x0, y0, z0]), np.array([x1, y1, z1]); d_ = (B_ - A) / np.linalg.norm(B_ - A); h_ = np.cross(d_, [0, 1, 0]); h_ = h_ / (np.linalg.norm(h_) or 1) * t; v_ = np.cross(d_, h_); v_ = v_ / np.linalg.norm(v_) * t; bars.append([A - h_ - v_, A + h_ - v_, A + h_ + v_, A - h_ + v_, B_ - h_ - v_, B_ + h_ - v_, B_ + h_ + v_, B_ - h_ + v_])
    for z_ in (-.36, 0, .36): bar(-W_ / 2, z_ * H_, W_ / 2, z_ * H_)
    for x_ in np.linspace(-W_ / 2 + .2, W_ / 2 - .2, max(3, int(W_ / 2.6))): bar(x_, zb, x_, H_ * .44, t=.08); bar(x_, zb, x_, H_ * .2, y0=2.2, y1=.35)
    V_ = np.array(bars).reshape(-1, 3); ob = qmesh(f"LG_frame_{q['word']}", V_, (cf_[None] + 8 * np.arange(len(bars))[:, None, None]).reshape(-1, 4), [steel]); ob.location = org; ob.rotation_euler = (0, 0, face)
print("lang: lit", min(_on, len(PLACED)), "of", len(PLACED), flush=True)
