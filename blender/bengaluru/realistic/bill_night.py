"""Shot 6.4, the growth bill: the whole of Bengaluru from the air at night, and 4 projects drawn over it as light. Stands alone. Mac, 2 Jan 2027.

  blender -b --factory-startup --python bill_night.py -- <out.png> [samples] [scale%] "<name:x,y,height,heading,pitch,lens;...>"

Real: roads, drains, lakes, relief, where the houses stand, the line to the airport, the Kaveri pipe (OpenStreetMap), metro phase 3 (traced along its roads,
stages/prep_metro_phase3.py). Ours: the lights themselves and the colours of the 4 lines. Lines are drawn far wider than they are, so that they can be seen.
BN_PLACES="fuel,bus,metro,milk,water" (shot 6.5) lights up those kinds of real places instead (places_clean.json); "fuel:0.5" = half of them. BN_CLOUD=0 no clouds. Env: BN_P3, BN_AIR, BN_DRAIN, BN_KAV = how much of each line is drawn (0 to 1), BN_CPU=4 processor cores instead of the graphics card, BN_EXP, BN_CITY, BN_LINE, BN_FOG, BN_SAVE=1.
"""
import bpy, json, math, os, sys
import numpy as np
from mathutils.geometry import tessellate_polygon
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; OUT = os.path.abspath(a[0]); SPP = int(a[1]) if len(a) > 1 else 48; PCT = int(a[2]) if len(a) > 2 else 50; VIEWS = a[3] if len(a) > 3 else "a:-3000,-30000,11000,6,24,30"; E = os.environ.get
H = os.path.dirname(os.path.abspath(__file__)); LC = H + "/../stages/lpcity/"; D = np.load(LC + "city_wide.npz"); M = json.loads(str(D["meta"])); AX, AY = M["at_m"]; BX = M["box"]; rng = np.random.default_rng(64); G = json.load(open(H + "/../terrain/data/blr_vectors.json"))["grid"]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; CITY, LINE = float(E("BN_CITY", "1")), float(E("BN_LINE", "1")); xy = lambda P: np.c_[(np.asarray(P)[:, 1] - G["clon"]) * G["mx"] - AX, (np.asarray(P)[:, 0] - G["clat"]) * G["my"] - AY]
def lin(h): h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [1.0]
# ---- relief ----
GH = D["GH"].astype(float); n = GH.shape[0]; st = M["step"]; ix = lambda x: np.clip((np.asarray(x, float) - BX[0]) / st, 0, n - 1.001); iy = lambda y: np.clip((np.asarray(y, float) - BX[1]) / st, 0, n - 1.001); H0 = M["at_h"]
def bil(A, x, y): u, v = ix(x), iy(y); i, j = u.astype(int), v.astype(int); u, v = u - i, v - j; return A[j, i] * (1 - u) * (1 - v) + A[j, i + 1] * u * (1 - v) + A[j + 1, i] * (1 - u) * v + A[j + 1, i + 1] * u * v
err = [abs(float(bil(A, np.array([0.]), np.array([0.]))[0]) - H0) for A in (GH, GH[::-1], GH.T)]; GH = (GH, GH[::-1], GH.T)[int(np.argmin(err))]; print("bill: relief, height at the centre off by", [round(e_, 1) for e_ in err], flush=True); dem = lambda x, y: bil(GH, x, y) - H0
# ---- materials: every one gets the same night haze, by distance from the camera ----
FOG = float(E("BN_FOG", "1")); HZ = lin("#2A3147")
def mat(name, base="#101214", rough=.9, emit=None, k=0., attr=None, flick=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N, L = t.nodes.new, t.links.new; p = N("ShaderNodeBsdfPrincipled"); p.inputs["Base Color"].default_value = lin(base); p.inputs["Roughness"].default_value = rough; s = p.outputs[0]
    if emit:
        e_ = N("ShaderNodeEmission"); e_.inputs[0].default_value = lin(emit); e_.inputs[1].default_value = k
        if attr: at = N("ShaderNodeAttribute"); at.attribute_name = attr; mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = k; L(at.outputs["Fac"], mu.inputs[0]); L(mu.outputs[0], e_.inputs[1])
        if flick: nz, g_, rr = N("ShaderNodeTexNoise"), N("ShaderNodeNewGeometry"), N("ShaderNodeMapRange"); nz.inputs["Scale"].default_value = flick; L(g_.outputs["Position"], nz.inputs[0]); L(nz.outputs[0], rr.inputs[0]); [setattr(rr.inputs[i], "default_value", v) for i, v in ((1, .42), (2, .66), (3, .12 * k), (4, 1.9 * k))]; L(rr.outputs[0], e_.inputs[1])
        if flick and attr: m2 = N("ShaderNodeMath"); m2.operation = "MULTIPLY"; L(rr.outputs[0], m2.inputs[0]); L(at.outputs["Fac"], m2.inputs[1]); L(m2.outputs[0], e_.inputs[1])
        ad = N("ShaderNodeAddShader"); L(s, ad.inputs[0]); L(e_.outputs[0], ad.inputs[1]); s = ad.outputs[0]
    cd, lp, f1, f2, f3, hz, mx, o = N("ShaderNodeCameraData"), N("ShaderNodeLightPath"), N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeEmission"), N("ShaderNodeMixShader"), N("ShaderNodeOutputMaterial"); f1.operation = "MULTIPLY"; f1.inputs[1].default_value = -FOG / 62000; L(cd.outputs["View Distance"], f1.inputs[0]); f2.operation = "EXPONENT"; L(f1.outputs[0], f2.inputs[0]); f3.operation = "SUBTRACT"; f3.inputs[0].default_value = 1; L(f2.outputs[0], f3.inputs[1]); f4 = N("ShaderNodeMath"); f4.operation = "MULTIPLY"; L(f3.outputs[0], f4.inputs[0]); L(lp.outputs["Is Camera Ray"], f4.inputs[1])
    hz.inputs[0].default_value = HZ; hz.inputs[1].default_value = .55; L(f4.outputs[0], mx.inputs[0]); L(s, mx.inputs[1]); L(hz.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); m.cycles.emission_sampling = "NONE"; return m
def mesh(name, V, F, m, at=None, mi=None):
    V, F = np.asarray(V, np.float32), np.asarray(F, np.int32); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, F.shape[1], dtype=np.int32)); [me.materials.append(x) for x in (m if isinstance(m, list) else [m])]
    if mi is not None: me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
    me.update(calc_edges=True)
    if at is not None: k, v = at; x = me.attributes.new(k, "FLOAT", "POINT"); x.data.foreach_set("value", np.asarray(v, np.float32))
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def split(key): P, k = D[key + "_pts"].astype(float), np.r_[0, np.cumsum(D[key + "_n"].astype(int))]; return [P[k[i]:k[i + 1]] for i in range(len(k) - 1)]
def dens(P, step):                                                # a point every step metres at most, so that a line follows the relief
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    if L[-1] < 1: return P
    q = np.unique(np.r_[L, np.arange(0, L[-1], step)]); return np.c_[np.interp(q, L, P[:, 0]), np.interp(q, L, P[:, 1])]
def ribbons(name, LS, w, up, m, step=250, lit=None):
    V, F, c, A_ = [], [], 0, []
    for P in LS:
        P = dens(P, step); keep = np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > .5]; P = P[keep]
        if len(P) < 2: continue
        t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; s = np.c_[-t[:, 1], t[:, 0]] * w / 2; z = dem(P[:, 0], P[:, 1]) + up; k = len(P); V += [np.c_[P + s, z], np.c_[P - s, z]]; A_.append(np.tile(lit(P), 2) if lit else np.zeros(2 * k)); i = np.arange(k - 1); F.append(np.c_[c + i, c + k + i, c + k + i + 1, c + i + 1]); c += 2 * k
    return mesh(name, np.concatenate(V), np.concatenate(F), m, ("lit", np.concatenate(A_))) if V else None
# ---- ground, with the glow of the houses on it ----
CL, FY = D["cls"], D["fyr"].astype(float); DW = np.where((CL == 0) & (FY <= 2026), np.interp(FY, [1975, 1990, 2000, 2010, 2020, 2026], [1, .85, .62, .42, .26, .16]), 0.); DW = DW if int(np.argmin(err)) == 0 else DW[::-1]      # built-up land and the year it was built (satellite): older = denser
hist = np.zeros((n, n)); hist[:-1, :-1] = DW; ker = np.exp(-np.linspace(-2, 2, 9) ** 2); ker /= ker.sum()
for ax in (0, 1): hist = np.apply_along_axis(lambda r: np.convolve(r, ker, "same"), ax, hist)
glow = np.clip(hist / .8, 0, 1.25); gx, gy = np.meshgrid(BX[0] + np.arange(n) * st, BX[1] + np.arange(n) * st); i = np.arange(n * n).reshape(n, n); mesh("BN_ground", np.c_[gx.ravel(), gy.ravel(), (GH - H0).ravel()], np.c_[i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel()], mat("BN_land", "#2A3129", .95, "#C98A4E", .050 * CITY, "glow"), ("glow", glow.ravel()))
far = 260000.; mesh("BN_far", [(-far, -far, -260), (far, -far, -260), (far, far, -260), (-far, far, -260)], [(0, 1, 2, 3)], mat("BN_farland", "#2A3129"))
# ---- roads as strings of lamps ----
for k, w, e_, hexs in (("major", 42, 2.3, "#FFE0B4"), ("primary", 34, 1.9, "#FFD7A0"), ("secondary", 26, 1.35, "#FFE2BE"), ("tertiary", 18, .8, "#FFE6C8"), ("minor", 14, .6, "#F4E8D6")): ribbons("BN_road_" + k, split("road_" + k), w, 5, mat("BN_r_" + k, "#0C0D0F", .6, hexs, e_ * CITY, attr="lit", flick=1 / 55), lit=lambda P, lo=dict(major=.2, primary=.12).get(k, .1): lo + (1 - lo) * np.clip(bil(glow, P[:, 0], P[:, 1]) * 1.3, 0, 1))      # lamps follow the built-up land; country roads stay almost dark
# ---- the lights of houses: small squares near real houses, more where the city is dense ----
NL = int(E("BN_LIGHTS", "620000")); cw = (DW ** 1.25).ravel(); k_ = rng.choice(len(cw), NL, p=cw / cw.sum()); q = np.c_[BX[0] + (k_ % (n - 1) + rng.random(NL)) * st, BX[1] + (k_ // (n - 1) + rng.random(NL)) * st]; r = rng.uniform(2.2, 5.2, len(q)) * np.where(rng.random(len(q)) < .03, 2.2, 1); z = dem(q[:, 0], q[:, 1]) + rng.uniform(5, 16, len(q)); V = np.stack([np.c_[q[:, 0] + sx * r, q[:, 1] + sy * r, z + sy * r * .5] for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1).reshape(-1, 3)
mesh("BN_lights", V, np.arange(len(V)).reshape(-1, 4), [mat(f"BN_l{j}", "#000000", 1, h, k_ * CITY) for j, (h, k_) in enumerate((("#FFC27A", 2.6), ("#FFE2BC", 2.4), ("#DDE8FF", 2.0), ("#FF9E4A", 2.6)))], mi=rng.choice(4, len(q), p=[.42, .28, .16, .14])); print("bill: lights", len(q), flush=True)
# ---- lakes: dark mirrors ----
gba = xy(json.load(open(LC + "data/gba_outer.json"))["lines"][0])
def inside(p, P):
    a_, b_ = P, np.roll(P, -1, 0); dy = np.where(b_[:, 1] == a_[:, 1], 1e-9, b_[:, 1] - a_[:, 1]); cross = a_[:, 0] + (b_[:, 0] - a_[:, 0]) * (p[1] - a_[:, 1]) / dy
    return np.count_nonzero(((a_[:, 1] > p[1]) != (b_[:, 1] > p[1])) & (p[0] < cross)) % 2 == 1
LK = split("lake"); inn = [inside(P.mean(0), gba) for P in LK]; V, F, c = [], [], 0
for P in LK:
    zl = float(np.median(dem(P[:, 0], P[:, 1]))) + 7; tri = tessellate_polygon([[Vector((*p, 0)) for p in P]])
    if tri: F.append(np.array(tri) + c); V.append(np.c_[P, np.full(len(P), zl)]); c += len(P)
mesh("BN_lakes", np.concatenate(V), np.concatenate(F), mat("BN_water", "#0A1420", .08))
# ---- the 4 projects ----
def part(LS, f):                                                   # the first share f of a chain of lines, by length
    tot = sum(np.linalg.norm(np.diff(P, axis=0), axis=1).sum() for P in LS) * f; out = []
    for P in LS:
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        if tot <= 0: break
        if L[-1] <= tot: out.append(P); tot -= L[-1]; continue
        k = np.searchsorted(L, tot); out.append(np.r_[P[:k], [[np.interp(tot, L, P[:, 0]), np.interp(tot, L, P[:, 1])]]]); break
    return out
def chain(LS, start, gap=1500):                                    # loose pieces in the order a traveller meets them
    LS = list(LS); pos = np.asarray(start, float); out = []
    while LS:
        k, e_ = min(((i, j) for i in range(len(LS)) for j in (0, -1)), key=lambda ij: np.hypot(*(LS[ij[0]][ij[1]] - pos))); 
        if out and np.hypot(*(LS[k][e_] - pos)) > gap: break
        P = LS.pop(k); P = P if e_ == 0 else P[::-1]; out.append(P); pos = P[-1]
    return out
js = lambda f: [xy(l) for l in json.load(open(LC + "data/" + f))["lines"]]; km = lambda LS: round(sum(np.linalg.norm(np.diff(P, axis=0), axis=1).sum() for P in LS) / 1000, 1)
P3 = js("metro_phase3.json"); AIR = chain(js("metro_blue_one.json"), xy([(12.917, 77.623)])[0]); KAV = chain(js("water_pipelines.json"), xy([(12.2968, 77.1496)])[0], 900); KAV = [P for P in KAV]; DR = [P for P in split("drain") if inside(P.mean(0), gba)]; DR.sort(key=lambda P: P[:, 1].mean())
print("bill: km drawn, metro phase 3", km(P3), "| airport line", km(AIR), "| Kaveri pipe", km(KAV), "| drains inside the city", km(DR), "| lakes inside", sum(inn), flush=True)
W, fr = float(E("BN_W", "1")), (lambda k: float(E(k, "0" if E("BN_PLACES") else "1"))); LM = {k: mat("BN_" + k, "#000000", 1, h, v * LINE) for k, h, v in (("p3", "#FF3600", 3.5), ("air", "#9A35FF", 4.2), ("kav", "#0A7BFF", 4.0), ("dr", "#00C088", 1.25))}
def line(LS, px, m, up, cam):                                      # a ribbon as wide as px pixels (of 1920) at 20 km, a little wider nearer by, so that depth stays
    V, F, c = [], [], 0
    for P in LS:
        P = dens(P, 120); P = P[np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > .5]]
        if len(P) < 2: continue
        if len(P) > 12: k_ = np.ones(5) / 5; P = np.c_[np.convolve(np.pad(P[:, 0], 2, "edge"), k_, "valid"), np.convolve(np.pad(P[:, 1], 2, "edge"), k_, "valid")]
        z = dem(P[:, 0], P[:, 1]) + up; d = np.sqrt((P[:, 0] - cam[0]) ** 2 + (P[:, 1] - cam[1]) ** 2 + (z - cam[2]) ** 2); w = px * 12.5 * W * (d / 20000) ** .72 * 30 / cam[3]; t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; s_ = np.c_[-t[:, 1], t[:, 0]] * w[:, None] / 2; k = len(P); V += [np.c_[P + s_, z], np.c_[P - s_, z]]; i = np.arange(k - 1); F.append(np.c_[c + i, c + k + i, c + k + i + 1, c + i + 1]); c += 2 * k
    if V: DRAWN.append(mesh("BN_line", np.concatenate(V), np.concatenate(F), m))
DRAWN = []; L2 = [P for P, k in zip(LK, inn) if k]; L2.sort(key=lambda P: P[:, 1].mean())
def draw_all(cam):
    for o in DRAWN: bpy.data.objects.remove(o)
    DRAWN.clear()
    if (f := fr("BN_DRAIN")) > 0: line(part(DR, f), 1.5, LM["dr"], 30, cam); line([np.r_[P, P[:1]] for P in L2[:max(1, round(len(L2) * f))]], 1.3, LM["dr"], 32, cam)
    for LS, k, m, up, px in (([P3[0]], "BN_P3", "p3", 60, 5.6), ([P3[1]], "BN_P3", "p3", 60, 5.6), (AIR, "BN_AIR", "air", 64, 5), (KAV, "BN_KAV", "kav", 68, 6)):
        if fr(k) > 0: line(part(LS, fr(k)), px, LM[m], up, cam)
    if E("BN_PLACES"): places(cam)
# ---- shot 6.5: real places of 5 kinds, each a soft lamp with a short beam of light, as large on screen near as far ----
PK = {"fuel": ("#FF2A08", 2.6, 1.0, 620), "bus": ("#1560FF", 1.5, .55, 0), "metro": ("#9A20FF", 3.4, 1.9, 1300), "milk": ("#EAF1FF", 1.9, 1.15, 620), "water": ("#00C8A0", 2.4, 1.15, 620)}; PL = json.load(open(LC + "data/places_clean.json")) if E("BN_PLACES") else {}      # colour, strength, size, height of the beam in m
def add_mat(name, h, k):                                            # light only: adds to what is behind it
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N, L = t.nodes.new, t.links.new; at, mu, em, tr, ad, o = (N("ShaderNode" + q) for q in ("Attribute", "Math", "Emission", "BsdfTransparent", "AddShader", "OutputMaterial")); at.attribute_name = "lit"; mu.operation = "MULTIPLY"; mu.inputs[1].default_value = k; L(at.outputs["Fac"], mu.inputs[0]); L(mu.outputs[0], em.inputs[1]); em.inputs[0].default_value = lin(h); L(em.outputs[0], ad.inputs[0]); L(tr.outputs[0], ad.inputs[1]); L(ad.outputs[0], o.inputs[0]); m.cycles.emission_sampling = "NONE"; return m
PM = {k: add_mat("BN_pl_" + k, v[0], v[1] * LINE) for k, v in PK.items()} if PL else {}; PX = {k: xy([q[:2] for q in PL[k]]) for k in PL}
def places(cam):
    for it in E("BN_PLACES", "").split(","):
        if not it: continue
        k, f = (it.split(":") + ["1"])[:2]; Q = PX[k]; Q = Q[np.argsort(np.hypot(*(Q - Q.mean(0)).T))][:max(1, round(len(Q) * float(f)))]      # from the middle of the city outwards
        _, _, sz, hb = PK[k]; z = dem(Q[:, 0], Q[:, 1]) + 40; C = np.c_[Q, z]; d_ = np.array(cam[:3]) - C; d = np.linalg.norm(d_, axis=1); f_ = d_ / d[:, None]; side = np.c_[-f_[:, 1], f_[:, 0], np.zeros(len(Q))]; side /= np.linalg.norm(side, axis=1)[:, None] + 1e-9; up_ = np.cross(f_, side); up_ *= np.sign(up_[:, 2:3] + 1e-9); fade = np.exp(-FOG * d / 62000); px = 12.5 * (d / 20000) ** .8 * 30 / cam[3]
        r = (px * 5.2 * sz)[:, None]; an = np.linspace(0, 2 * np.pi, 11)[:-1]; n_ = len(Q); V = [C] + [C + r * (np.cos(a_) * side + np.sin(a_) * up_) for a_ in an]; A_ = [fade] + [fade * 0] * 10; i = np.arange(n_); F = np.concatenate([np.c_[i, i + n_ * (1 + j), i + n_ * (1 + (j + 1) % 10)] for j in range(10)]); DRAWN.append(mesh("BN_place", np.concatenate(V), F, PM[k], ("lit", np.concatenate(A_))))
        r2 = (px * 1.5 * sz)[:, None]; DRAWN.append(mesh("BN_core", np.concatenate([C + f_ * 12 + r2 * (np.cos(a_) * side + np.sin(a_) * up_) for a_ in an]), np.stack([i + n_ * j for j in range(10)], 1), PM[k], ("lit", np.tile(fade * 1.5, 10))))
        if hb <= 0: continue
        w = (px * .6 * sz)[:, None]; T = np.c_[np.zeros((n_, 2)), np.full(n_, hb)]; V = np.concatenate([C - side * w, C + side * w, C + side * w * .5 + T, C - side * w * .5 + T]); DRAWN.append(mesh("BN_beam", V, np.c_[i, i + n_, i + 2 * n_, i + 3 * n_], PM[k], ("lit", np.r_[fade * .6, fade * .6, fade * 0, fade * 0])))
if PL: print("places:", {k: len(v) for k, v in PX.items()}, flush=True)
# ---- sky: last blue light, a warm band over the city ----
w_ = bpy.data.worlds.new("W"); sc.world = w_; w_.use_nodes = True; t = w_.node_tree; t.nodes.clear(); tc, sp, cr, bg, wo = (t.nodes.new("ShaderNode" + k) for k in ("TexCoord", "SeparateXYZ", "ValToRGB", "Background", "OutputWorld")); t.links.new(tc.outputs["Generated"], sp.inputs[0]); t.links.new(sp.outputs[2], cr.inputs[0]); cr.color_ramp.elements[0].position = 0; cr.color_ramp.elements[0].color = [v * .55 for v in HZ]; cr.color_ramp.elements[1].position = .5; cr.color_ramp.elements[1].color = lin("#101C38"); e1 = cr.color_ramp.elements.new(.035); e1.color = lin("#33374F"); e2 = cr.color_ramp.elements.new(.16); e2.color = lin("#1B2745"); t.links.new(cr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = float(E("BN_SKY", "1")); t.links.new(bg.outputs[0], wo.inputs[0])
if float(E("BN_CLOUD", "1")) > 0:
    m = bpy.data.materials.new("BN_cloud"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N, L = t.nodes.new, t.links.new; g_, mp, nz, rr, at, mu, tr, em, mx, lp, o = (N("ShaderNode" + k) for k in ("NewGeometry", "Mapping", "TexNoise", "MapRange", "Attribute", "Math", "BsdfTransparent", "Emission", "MixShader", "LightPath", "OutputMaterial")); mp.inputs["Scale"].default_value = (1 / 9000, 1 / 5200, 1 / 3000); nz.inputs["Scale"].default_value = 1; nz.inputs["Detail"].default_value = 9; nz.inputs["Roughness"].default_value = .58; L(g_.outputs["Position"], mp.inputs[0]); L(mp.outputs[0], nz.inputs[0]); L(nz.outputs[0], rr.inputs[0]); [setattr(rr.inputs[i], "default_value", v) for i, v in ((1, .53), (2, .80), (3, 0), (4, .30 * float(E("BN_CLOUD", "1"))))]
    at.attribute_name = "glow"; mu.operation = "MULTIPLY"; L(rr.outputs[0], mu.inputs[0]); L(lp.outputs["Is Camera Ray"], mu.inputs[1]); cm = N("ShaderNodeMix"); cm.data_type = "RGBA"; cm.inputs[6].default_value = lin("#3A4560"); cm.inputs[7].default_value = lin("#A97B58"); L(at.outputs["Fac"], cm.inputs[0]); L(cm.outputs[2], em.inputs[0]); em.inputs[1].default_value = .62; L(mu.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); m.cycles.emission_sampling = "NONE"
    for zc in (1900., 2250., 2600.): u = np.linspace(-70000, 70000, 141); X, Y = np.meshgrid(u, u); i = np.arange(141 * 141).reshape(141, 141); gl = np.where((np.abs(X) < 30000) & (Y > BX[1]) & (Y < BX[3]), bil(glow, X.ravel(), Y.ravel()).reshape(X.shape), 0); mesh("BN_cloud", np.c_[X.ravel(), Y.ravel(), np.full(X.size, zc)], np.c_[i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel()], m, ("glow", np.clip(gl, 0, 1).ravel()))
# ---- camera and render ----
r_ = sc.render; r_.engine = "CYCLES"; c = sc.cycles; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = False; c.max_bounces = 3; c.transparent_max_bounces = 96 if PL else 12; c.sample_clamp_indirect = 3; c.filter_width = 1.3; r_.resolution_x, r_.resolution_y, r_.resolution_percentage = 1920, 1080, PCT; r_.image_settings.file_format = "PNG"; r_.image_settings.color_depth = "16" if PCT == 100 else "8"; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = float(E("BN_EXP", "0.6"))
if E("BN_CPU"): c.device = "CPU"; r_.threads_mode = "FIXED"; r_.threads = int(E("BN_CPU"))
else: pf = bpy.context.preferences.addons["cycles"].preferences; DEV_ = os.environ.get("UL_DEVICE", "METAL"); pf.compute_device_type = DEV_; pf.get_devices(); [setattr(d, "use", d.type == DEV_) for d in pf.devices]; c.device = "GPU"
cd = bpy.data.cameras.new("C"); cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_start, cd.clip_end = 50, 600000
for v in VIEWS.split(";"):
    nm, v = v.split(":"); x, y, h, hd, pt, ln = [float(k) for k in v.split(",")]; cam.location = (x, y, h); draw_all((x, y, h, ln)); cam.rotation_euler = (math.radians(90 - pt), 0, -math.radians(hd)); cd.lens = ln; r_.filepath = OUT[:-4] + "_" + nm + ".png"; bpy.ops.render.render(write_still=True)
if E("BN_SAVE") == "1": bpy.ops.wm.save_as_mainfile(filepath=OUT[:-4] + ".blend", compress=True)
