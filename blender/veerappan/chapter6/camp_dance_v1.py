"""Chapter VI S13, version 2 (PC, 27 Dec 2026). User, 27 Dec, 19:22: "consider how I might ask you to change things. So you do them early." Version 1 (camp_v1.py, SHOT=PLAYER) shows an empty player and a fire.
  103.6  "1 evening, he puts on a cassette."     close on the player on its stone: a cassette lies in it, the key goes down, the wheels start to turn; the legs of a shadow behind it stand still until then
  106.5  "And he dances. For 15 minutes."        the focus leaves the player and goes to a cloth between 2 poles: on it, in the firelight, the shadow of a man who dances
He himself is never in the picture, only his shadow (our own model, no face, no likeness). The fire stands outside the picture on the right. 252 frames, 1 second spare at both ends.
  FB1_RES=1920x1080 blender -b --factory-startup -y --python camp_dance_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
os.environ.setdefault("FB1_FRAMES", "252"); HERE_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE_, os.path.join(os.path.dirname(HERE_), "figures"), os.path.join(os.path.dirname(HERE_), "chapter7")]
from wood6 import *
import ch07_cam as MV
ARGS = K.args(); log = lambda *a: print("[dance]", *a, flush=True); random.seed(27); P.R.seed(27); C.reset(); M = P.materials(); rs = random.Random(9); CR = 6.4; V3 = Vector
# ---------------------------------------------------------------- land
RAD = lambda X, Y_: np.sqrt((np.asarray(X, float) / 1.15) ** 2 + (np.asarray(Y_, float) - 1.6) ** 2)
def H(X, Y_): r = RAD(X, Y_); return .08 * Q.fbm(X, Y_, 5, 3, 4) * SS((r - 2) / 4) + .018 * Q.fbm(X, Y_, .9, 3, 8) + .5 * Q.fbm(X, Y_, 19, 2, 6) * SS((r - 7) / 9) + np.clip((r - 14) / 60, 0, 1) ** 1.2 * 13
_, FL = C.terrain("ACV_forest_floor", -60, 60, -40, 80, (640, 640), H, leaf_floor()); b = CR + 4.6; _, FN = patch("ACV_camp_ground", (-b * 1.2, b * 1.2, -b + 1.6, b + 1.6), (420, 360), H, earth_mat(), lambda X, Y_: 1 - SS((RAD(X, Y_) + .75 * Q.fbm(X, Y_, 2.4, 3, 21) - CR) / 1.9))
gf, gn = gz_of(FL), gz_of(FN); gz = lambda x, y: gn(x, y) if RAD(x, y) < CR + .3 else gf(x, y); cp = Camp(gz, M, 9)
# ---------------------------------------------------------------- the player on its stone, with a cassette in it
cp.round_stone("ACV_flatstone", 0, 0, gz(0, 0) + E("STZ", ".06"), .42, 73, .56, (1.30, 1.0, 1.0)); zt = min(drop(a, c)[0] for a in (-.11, 0, .11) for c in (-.06, 0, .06)); rec, kids = player((0, 0, zt + .056), E("PROT", ".66")); src = os.path.join(VEER, "chapter1", "s10_play_v1.blend")
with bpy.data.libraries.load(src) as (a, c): c.objects = [n for n in a.objects if n == "Cassette" or n.startswith(("Cas_", "Hub_", "Spin_", "Spindle_"))]
cas = next(o for o in c.objects if o.name.startswith("Cassette")); more = [o for o in c.objects if o]
for o in more: C.col().objects.link(o); o.animation_data_clear()
cas.parent = rec; cas.rotation_mode = "XYZ"; cas.location = (0, 0, -.0072); cas.rotation_euler = (0, 0, 0); cas.scale = (1, 1, 1); names = {sl.material for o in list(kids) + more for sl in o.material_slots if sl.material}
for q in names: q.name = "ACV_player_" + q.name.replace("ACV_", "")
KEYF = int(E("KEYF", "46")); key = bpy.data.objects["Key_1"]; kz = key.location.z
for f, dz in ((1, 0), (KEYF, 0), (KEYF + 4, -.0040), (KEYF + 7, -.0036)): key.location.z = kz + dz; key.keyframe_insert("location", index=2, frame=f)
for o in more:
    if o.name.startswith("Spin_"):
        o.rotation_mode = "XYZ"; a0 = o.rotation_euler.z; sp = 7.5 if "-1" in o.name else 9.5; a = 0
        for f in range(1, FRAMES + 1): a += math.radians(sp) * float(SS((f - KEYF - 4) / 14)); o.rotation_euler.z = a0 - a; o.keyframe_insert("rotation_euler", index=2, frame=f)
P.tumbler(0, .62, .30, M, gz(.62, .30)); P.pot("ACV_camp_pot", -1.55, 1.35, M, 1.0, gz(-1.55, 1.35)); cp.folded("ACV_blanket_0", 1.05, 1.0, .25, 0); log("player")
# ---------------------------------------------------------------- the fire (outside the picture), the cloth, the man between them
F = V3((E("FX", "4.6"), E("FY", ".6"), gz(4.6, .6) + E("FZ", ".90"))); CC = V3((E("CLX", "-.85"), E("CLY", "3.9"), 0)); nl = (F - CC).to_2d().normalized(); nc = (V3((-.1, -1.05, 0)) - CC).to_2d().normalized(); no = (nl + nc).normalized(); ax = V3((-no.y, no.x, 0)); no = V3((no.x, no.y, 0)); W_, TOPZ, BOT = E("CW", "4.7"), E("CT", "3.0"), .22; nu, nv = 150, 90; Vs = []; g0 = gz(CC.x, CC.y)
cloth = grain(solid("ACV_tarp_cloth", "#8b8f88", .90), 420, .35, .0012); N, L = cloth.node_tree.nodes, cloth.node_tree.links; B = next(x for x in N if x.type == "BSDF_PRINCIPLED"); uv = N.new("ShaderNodeUVMap"); uv.uv_map = "cloth"; sx = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs[0], sx.inputs[0])
def nod(t, **kw): n_ = N.new(t); [setattr(n_, k, v) for k, v in kw.items()]; return n_
def mth(op, a, b=0.0, c=None): n_ = nod("ShaderNodeMath", operation=op); [L.new(v, q) if hasattr(v, "links") else setattr(q, "default_value", v) for q, v in zip(n_.inputs, (a, b) if c is None else (a, b, c))]; return n_.outputs[0]
def rng(v, a, b, c, d): n_ = nod("ShaderNodeMapRange"); n_.interpolation_type = "SMOOTHSTEP"; L.new(v, n_.inputs[0]); [setattr(n_.inputs[i + 1], "default_value", x) for i, x in enumerate((a, b, c, d))]; return n_.outputs[0]
def noi(sc, scale=(1, 1, 1), det=4, dist=0): m_ = nod("ShaderNodeMapping"); m_.inputs["Scale"].default_value = scale; L.new(uv.outputs[0], m_.inputs[0]); n_ = nod("ShaderNodeTexNoise"); n_.inputs["Scale"].default_value = sc; n_.inputs["Detail"].default_value = det; n_.inputs["Distortion"].default_value = dist; L.new(m_.outputs[0], n_.inputs["Vector"]); return n_.outputs[0]
stain = mth("MULTIPLY", rng(noi(.8, det=5, dist=.6), .36, .62, .70, 1.0), rng(noi(2.6, (1, .35, 1), 5), .34, .60, .86, 1.0)); seam = mth("ABSOLUTE", mth("SUBTRACT", mth("FRACT", mth("DIVIDE", sx.outputs[0], 1.24)), .5)); line = rng(seam, .0, .006, .62, 1.0); hem = rng(mth("ABSOLUTE", mth("SUBTRACT", sx.outputs[1], .045)), .0, .006, .70, 1.0); allm = mth("MULTIPLY", mth("MULTIPLY", stain, line), hem); mu = nod("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); mu.inputs[0].default_value = 1; bc = B.inputs["Base Color"]
if bc.links: L.new(bc.links[0].from_socket, mu.inputs[6])
else: mu.inputs[6].default_value = bc.default_value
L.new(allm, mu.inputs[7]); L.new(mu.outputs[2], bc); wr = mth("ADD", mth("MULTIPLY", noi(2.4, (1, .42, 1), 3.5, .9), 1.0), mth("MULTIPLY", noi(9, (1, .5, 1), 4), .25)); bu = nod("ShaderNodeBump"); bu.inputs["Strength"].default_value = E("WRINK", ".55"); bu.inputs["Distance"].default_value = .11; L.new(wr, bu.inputs["Height"])
if B.inputs["Normal"].links: L.new(B.inputs["Normal"].links[0].from_socket, bu.inputs["Normal"])
L.new(bu.outputs[0], B.inputs["Normal"])
for j in range(nv + 1):
    for i in range(nu + 1):
        u, v = i / nu, j / nv; tie = abs(math.sin(math.pi * 4 * u)); sag = .10 * math.sin(math.pi * u) * v + .045 * tie * v ** 3; fold = .050 * math.sin(2 * math.pi * 4 * u + .8 * math.sin(3 * u)) * v ** 2 * .5 + .035 * float(Q.fbm(np.array([u * 4.2]), np.array([v * 1.1 + 3]), 1.0, 3, 5)[0]) + .012 * math.sin(31 * u + 5 * v) * (1 - v) * .6; Vs.append(CC + ax * ((u - .5) * W_ * (1 - .02 * math.sin(math.pi * v))) + no * fold + V3((0, 0, g0 + BOT + (TOPZ - BOT) * v - sag)))
tarp = K.mesh("ACV_tarp", Vs, [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)], cloth); ul = tarp.data.uv_layers.new(name="cloth"); li = np.empty(len(tarp.data.loops), np.int32); tarp.data.loops.foreach_get("vertex_index", li); uvs = np.stack([np.tile(np.linspace(0, W_, nu + 1), nv + 1), np.repeat(np.linspace(0, TOPZ - BOT, nv + 1), nu + 1)], 1)[li]; ul.data.foreach_set("uv", uvs.astype(np.float32).ravel()); tarp.shape_key_add(name="Basis"); k1 = tarp.shape_key_add(name="wind"); n = len(Vs); co = np.array([tuple(p) for p in Vs]); uu = np.tile(np.linspace(0, 1, nu + 1), nv + 1); vv = np.repeat(np.linspace(0, 1, nv + 1), nu + 1); co += np.array(no)[None] * (.035 * (1 - vv) * np.sin(5.2 * uu + 1.1) + .02 * (1 - vv) ** 2 * np.sin(13 * uu))[:, None]; k1.data.foreach_set("co", co.astype(np.float32).ravel())
for f in range(1, FRAMES + 1, 6): k1.value = .5 + .5 * math.sin(f / 24 * 1.15); k1.keyframe_insert("value", frame=f)
for i, e in enumerate((-1, 1)): p = CC + ax * (e * (W_ / 2 + .10)); z0 = gz(p.x, p.y); C.cyl(f"ACV_tentpole_{i}", (p.x, p.y, z0 - .1), (p.x + .04 * e, p.y, g0 + TOPZ + .22), .042, M["pole"], seg=10, r2=.032); q = p + ax * (e * 1.3); K.tube(f"ACV_tentrope_{i}", [(p.x, p.y, g0 + TOPZ + .05), tuple((V3((p.x, p.y, g0 + TOPZ)) + V3((q.x, q.y, gz(q.x, q.y)))) / 2 + V3((0, 0, -.05))), (q.x, q.y, gz(q.x, q.y))], .008, M["jute"], 2)
for i in range(5): u = i / 4; p = CC + ax * ((u - .5) * W_); t_ = p + ax * (.02 * (1 if i % 2 else -1)); K.tube(f"ACV_tentrope_t{i}", [(p.x, p.y, g0 + TOPZ - .10 * math.sin(math.pi * u) - .01), (t_.x, t_.y, g0 + TOPZ + .05)], .006, M["jute"], 2)
K.tube("ACV_tentrope_top", [tuple(CC + ax * ((u - .5) * (W_ + .2)) + V3((0, 0, g0 + TOPZ + .06 - .05 * math.sin(math.pi * u)))) for u in np.linspace(0, 1, 9)], .009, M["jute"], 2)
import people3d as PP, pose3d as PO
from mathutils.kdtree import KDTree
KIND, HM, CYC, NC = "leader-olive", 1.78, int(E("CYC", "28")), 4; LOOP = CYC * NC; NK = LOOP // 2
def step(u):
    """1 round of the dance = 4 times left-right. x = right, y = before him, z = up, in shares of his height"""
    a = 2 * math.pi * NC * u; s, c_ = math.sin(a), math.cos(a); w = .5 - .5 * math.cos(2 * math.pi * u); sl = math.sin(2 * math.pi * u); s2 = math.sin(a + .55); pl, pr = max(0, s) ** 1.3, max(0, -s) ** 1.3; mixv = lambda p, q: tuple(x * (1 - w) + y * w for x, y in zip(p, q))
    return dict(drop=(.034 * s, 0, -.034 + .016 * math.cos(2 * a)), lean=4 + 2 * c_, twist=9 * s + 13 * sl, head=(6 * s, -8 * s, 3), Lfoot=(-.088, .015 + .060 * pl, .064 + .095 * pl), Rfoot=(.088, .015 + .060 * pr, .064 + .095 * pr), Lknee=(-.55, 1, .1), Rknee=(.55, 1, .1), Ltoe=(-.03, .072, -.052), Rtoe=(.03, .072, -.052),
                Rhand=mixv((.225 + .035 * c_, .05, .905 + .100 * s2), (.330, .02, .845 + .055 * s2)), Lhand=mixv((-.225 - .035 * c_, .05, .905 - .100 * s2), (-.330, .02, .845 - .055 * s2)), Relbow=(1, 0, -.55), Lelbow=(-1, 0, -.55), Rgrip=(.42 * s2 + .10, .10, 1), Lgrip=(.42 * s2 - .10, .10, 1))
# ---- the man is only ever a shadow, so he is put together from clean parts: legs and trousers of the film's figure, the hair of its Veerappan model, and a slim shirt, arms and open hands made here
def pts_(m_): q = np.empty(len(m_.vertices) * 3, np.float32); m_.vertices.foreach_get("co", q); return q.reshape(-1, 3).astype(np.float64)
def small(m_, ratio=.16): t = bpy.data.objects.new("t", m_.copy()); bpy.context.scene.collection.objects.link(t); d = t.modifiers.new("d", "DECIMATE"); d.ratio = ratio; o_ = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t); return o_
def part(m_, keep): a = pts_(m_); idx = np.cumsum(keep) - 1; return a[keep], [tuple(int(idx[v]) for v in q.vertices) for q in m_.polygons if all(keep[v] for v in q.vertices)]
def loft(cen, U, W_ax, ru, rw, seg=18):
    """rings with half axes ru (along U) and rw (along W_ax) round the points cen, closed at both ends"""
    n = len(cen); th = np.linspace(0, 2 * math.pi, seg, endpoint=False); V = np.concatenate([cen[k] + np.outer(np.cos(th) * ru[k], U) + np.outer(np.sin(th) * rw[k], W_ax) for k in range(n)]); return V, [(k * seg + q, k * seg + (q + 1) % seg, (k + 1) * seg + (q + 1) % seg, (k + 1) * seg + q) for k in range(n - 1) for q in range(seg)] + [tuple(range(seg))[::-1], tuple((n - 1) * seg + q for q in range(seg))]
def limb(a, b, r, seg=14):
    """a rounded arm from a to b; r = [(share of the way, radius), ...]"""
    a, b = np.array(a, float), np.array(b, float); L_ = np.linalg.norm(b - a); d = (b - a) / L_; u = np.cross(d, (0, 1, 0)); u /= np.linalg.norm(u); w = np.cross(d, u); r0_, r1_ = r[0][1], r[-1][1]; ts = [(-r0_ * math.cos(q) / L_, r0_ * math.sin(q)) for q in (.25, .7, 1.1)] + list(r) + [(1 + r1_ * math.cos(q) / L_, r1_ * math.sin(q)) for q in (1.1, .7, .25)]; return loft([a + d * L_ * t for t, _ in ts], u, w, [q for _, q in ts], [q for _, q in ts], seg)
full = PP.load(KIND); J = PO.REST[KIND]; G_ = PO.weights(KIND, full); nm_ = [b_[0] for b_ in PO.BONES]; me0 = small(full); kd = KDTree(len(full.vertices)); [kd.insert(v.co, v.index) for v in full.vertices]; kd.balance(); near0 = np.array([kd.find(v.co)[1] for v in me0.vertices]); a0 = pts_(me0); arm = G_[near0][:, [nm_.index(k) for k in ("Lup", "Lfo", "Lha", "Rup", "Rfo", "Rha")]].sum(1); kl = (a0[:, 2] < .555) & (arm < .25) & ~((a0[:, 2] > .49) & ((np.abs(a0[:, 0]) > .080) | (np.abs(a0[:, 1] - .020) > .070))); LV, LF_ = part(me0, kl); near = near0[kl]
hm = small(PP.load("leader-tall")); a1 = pts_(hm); HV, HF = part(hm, (a1[:, 2] > .852) & (np.hypot(a1[:, 0], a1[:, 1] - .030) < .094)); HV = HV + (0, .015, 0); k_ = (1 - .42 * np.clip((HV[:, 2] - .945) / .055, 0, 1) ** 2) * .97; HV[:, 0] *= k_; HV[:, 1] = .045 + (HV[:, 1] - .045) * k_      # tried: the moustache too. As a shadow it reads as the brim of a hat
parts = [("head", HV, HF)]; X_, Y1 = np.array([1.0, 0, 0]), np.array([0, 1.0, 0])
TOR = [(.462, .083, .064), (.470, .096, .072), (.500, .094, .070), (.545, .086, .064), (.590, .082, .061), (.640, .085, .063), (.700, .092, .066), (.745, .098, .066), (.780, .101, .060), (.803, .094, .054), (.820, .072, .047), (.834, .046, .041), (.850, .036, .037), (.880, .034, .036), (.90, .030, .034)]; TV, TF = loft([(0, .022 - .010 * float(SS((z - .5) / .2)) + .022 * float(SS((z - .78) / .08)), z) for z, _, _ in TOR], X_, Y1, [r * E("TORSO", ".94") for _, r, _ in TOR], [r for _, _, r in TOR], 26); rn_ = np.random.default_rng(5); TV[:, 0] += .0028 * np.sin(TV[:, 2] * 95 + 2.0 * np.sign(TV[:, 0])) * (TV[:, 2] < .80); parts += [("torso", TV, TF)]
for s_ in "LR":
    S_, E_, W3, F_ = (np.array(J[s_ + k], float) for k in "SEWF"); parts += [(s_ + "up", *limb(S_, E_, [(0, .0335), (.30, .0315), (.55, .0310), (.70, .0305), (.725, .0220), (1, .0190)])), (s_ + "fo", *limb(E_, W3, [(0, .0190), (.28, .0205), (.65, .0165), (1, .0118)]))]; d = (F_ - W3) / np.linalg.norm(F_ - W3); u = np.cross(d, Y1); u /= np.linalg.norm(u); w = np.cross(d, u); pc = W3 + d * .024; pv_, pf = loft([W3 + d * t for t in (-.004, .004, .016, .030, .040, .046)], u, w, [.010, .0125, .0175, .0190, .0180, .013], [.008, .009, .0095, .009, .008, .006], 14); parts += [(s_ + "ha", pv_, pf)]; sg = 1 if s_ == "R" else -1
    for q_, (off, an, le, ra) in enumerate(((-.0135, -15, .036, .0052), (-.0045, -5, .042, .0055), (.0045, 5, .041, .0054), (.0130, 16, .032, .0048))): di = d * math.cos(math.radians(an)) + u * math.sin(math.radians(an)); b0 = W3 + d * .040 + u * off; parts += [(s_ + "ha", *limb(b0, b0 + di * le, [(0, ra), (.6, ra * .95), (1, ra * .72)], 8))]
    di = d * math.cos(math.radians(52)) - sg * u * math.sin(math.radians(52)); b0 = W3 + d * .014 - sg * u * .012; parts += [(s_ + "ha", *limb(b0, b0 + di * .036, [(0, .0068), (1, .0048)], 8))]
V_, F__, own = [LV], list(LF_), []; nv = len(LV)
for bn, v_, f_ in parts: own.append((bn, np.column_stack([v_, np.ones(len(v_))]))); V_.append(v_); F__ += [tuple(int(q) + nv for q in fa) for fa in f_]; nv += len(v_)
me = bpy.data.meshes.new("ACV_dance_shadow"); me.from_pydata(np.concatenate(V_).tolist(), [], F__); man = bpy.data.objects.new("ACV_dance_shadow", me); C.col().objects.link(man)
def whole(t_):
    q, M_, _ = PO.pose(KIND, t_); out_ = [q[near].astype(np.float64)]; mt = lambda b: np.array(M_[b])[:3].T
    for bn, h4 in own:
        if bn == "torso": w = np.asarray(SS((h4[:, 2:3] - .50) / .14)); out_.append(h4 @ mt("chest") * w + h4 @ mt("pelvis") * (1 - w))
        else: out_.append(h4 @ mt(bn))
    return np.concatenate(out_).astype(np.float32).ravel()
STAND = dict(drop=(.010, 0, -.006), lean=1, twist=-6, head=(4, 0, 6), Lfoot=(-.070, .010, .064), Rfoot=(.074, -.004, .064), Lknee=(-.3, 1, .1), Rknee=(.3, 1, .1), Ltoe=(-.03, .072, -.052), Rtoe=(.03, .072, -.052), Rhand=(.150, .030, .475), Lhand=(-.150, .030, .475), Relbow=(.7, -.7, 0), Lelbow=(-.7, -.7, 0)); NS = 14; ROUND = [PO.mix(STAND, step(0), float(SS(k / NS))) for k in range(NS)] + [step((k % NK) / NK) for k in range(NK + 1)]
for i, t_ in enumerate(ROUND): man.shape_key_add(name=f"p{i:02d}", from_mix=False).data.foreach_set("co", whole(t_))
ks_ = me.shape_keys; ks_.use_relative = False; kt = [k.frame for k in ks_.key_blocks]; [setattr(k, "interpolation", "KEY_LINEAR") for k in ks_.key_blocks]; GO = KEYF + int(E("WAIT", "12"))      # the music has to be there first
for f in range(1, FRAMES + 1):
    q = 0 if f <= GO else (f - GO) / 2 if f - GO <= 2 * NS else NS + ((f - GO - 2 * NS) % LOOP) / 2
    i = min(int(q), len(kt) - 2); ks_.eval_time = kt[i] + (kt[i + 1] - kt[i]) * (q - i); ks_.keyframe_insert("eval_time", frame=f)
live = lambda f: float(SS((f - GO) / 40))
mp = F.lerp(CC, E("MAN", ".52")); man.scale = (HM * E("SLIM", ".90"), HM * .94, HM); way = (CC - F).to_2d(); man.rotation_mode = "XYZ"
for f in range(1, FRAMES + 1, 3): t = f / 24; o_ = V3((.16 * math.sin(t * .62), .10 * math.sin(t * .47 + 1), 0)) * live(f); man.location = (mp.x + o_.x, mp.y + o_.y, gz(mp.x, mp.y)); man.rotation_euler = (0, 0, math.atan2(-way.x, way.y) + math.pi + math.radians(E("TURN", "8") + 24 * math.sin((f - GO) / 24 * .62) * live(f) + 1.2 * math.sin(t * 1.3))); man.keyframe_insert("location", frame=f); man.keyframe_insert("rotation_euler", frame=f)
man.visible_camera = man.visible_glossy = man.visible_diffuse = man.visible_transmission = man.visible_volume_scatter = False; log("man", [round(v, 2) for v in mp], "cloth", [round(v, 2) for v in CC], "faces", len(me.polygons))
# ---------------------------------------------------------------- trees, grass (camp_v1's)
RING = [(-7.6, -2.6, 0, 11.5), (-7.4, 6.2, 1, 11.0), (-4.2, 8.6, 2, 10.5), (.2, 9.6, 0, 11.5), (3.4, 8.4, 1, 12.0), (5.9, 7.9, 2, 12.5), (8.2, 4.4, 0, 11.0), (8.6, .4, 1, 11.5), (-9.6, 2.0, 2, 12.0), (-8.8, 10.0, 0, 12.0), (8.9, 11.2, 1, 12.0), (-1.4, 13.0, 1, 11.0), (-6.0, 13.9, 2, 11.5)]; BU = [(-6.2, 7.6, 2.0), (-1.6, 9.2, 1.7), (1.8, 9.8, 1.8), (6.6, 6.6, 2.0), (-7.6, .9, 1.9), (-8.2, 4.6, 2.2), (6.8, 9.0, 2.2), (-4.0, 10.4, 2.3)]
TP, LF = woods(.56); T.plant("ACV_wood_ring", LF, RING, gf, .15, .10, seed=8); T.plant("ACV_wood_bush", LF, [(x, y, 5, s) for x, y, s in BU], gf, .20, .05, .85, seed=3, feet=False); far_woods(TP, gf, 700, (-52, 52, 4, 70), lambda x, y: math.hypot(x, y) > 15); GP = tuft_protos(("#4d5449", "#5a5a4c"), 1, (.10, .30)); xy = []
for i in range(24000):
    x, y = rs.uniform(-13, 13), rs.uniform(-6, 16); r = float(RAD(x, y)) + .8 * float(Q.fbm(x, y, 2.2, 2, 5))
    if rs.random() < float(SS((r - CR + .6) / 2.2)) * (.55 + .45 * float(Q.fbm(x, y, 1.3, 2, 8))): xy.append((x, y))
tufts("ACV_grass", GP, xy, gz, 12, (.55, 1.35)); log("woods", len(xy))
calm = lambda f: 1 + E("FLICK", ".5") * (flick(f) - 1)
# ---------------------------------------------------------------- light: 1 fire. It flickers and its heart moves a little, so the shadow breathes
m = mood("dawn", low=(.105, .140, .142), top=(.040, .064, .071), sky=E("SKY", ".60"), sun=E("SUN", ".6"), a0=8, a1=44, exp=E("EXP", ".85")); hi = P.point("ACV_lantern_fire", tuple(F), 1, E("SOFT", ".042")); hi.data.color = (1.0, .50, .17); hi.visible_glossy = False
for f in range(1, FRAMES + 1): hi.data.energy = E("FIRE", "760") * calm(f); hi.data.keyframe_insert("energy", frame=f); hi.location = F + V3((.022 * math.sin(f * .61), .020 * math.sin(f * .47 + 2), .028 * math.sin(f * .83 + 1))); hi.keyframe_insert("location", frame=f)
pl = P.point("ACV_lantern_player", (1.55, .15, zt + .62), 1, .05); pl.data.color = (1.0, .52, .19); pl.visible_glossy = False; only = bpy.data.collections.new("ACV_only_player"); [only.objects.link(o) for o in list(kids) + more + [q for q in bpy.data.objects if q.name.startswith("ACV_flatstone")] if o.name not in only.objects]; pl.light_linking.receiver_collection = only
for f in range(1, FRAMES + 1): pl.data.energy = E("PLAY", "26") * calm(f); pl.data.keyframe_insert("energy", frame=f)
# ---------------------------------------------------------------- camera: the player, then up to the cloth
P0 = V3((0, 0, zt + .045)); cl = lambda z, k=0: CC + ax * k + V3((0, 0, g0 + z)); raw = np.interp(np.arange(-60, FRAMES + 80), [1, 52, 138, FRAMES], [0, .13, .76, 1]); g_ = np.exp(-np.linspace(-2.2, 2.2, 47) ** 2); g_ /= g_.sum(); sm = np.convolve(raw, g_, "same"); LZ = E("LZ", "1.30")
to = lambda z, k=0: CC + ax * k + V3((0, 0, z)); on = P0 + V3((-.01, -.03, .01))      # the look only ever goes up along the cloth, so nothing swings
keys = [(0, P0 + V3((.13, -.66, .240)), to(-.26), on, 0, 38), (.16, P0 + V3((.11, -.68, .225)), to(-.20), on, 0, 38), (.45, P0 + V3((.05, -.86, .150)), to(.40), on, 0, 36), (.74, P0 + V3((-.02, -1.06, .080)), to(g0 + LZ), cl(1.3), 0, 34), (1, P0 + V3((-.12, -1.12, .070)), to(g0 + LZ + .04), cl(1.3), 0, 34)]
MV.path(FRAMES, keys, fstop=E("FST", "3.2"), at=lambda f: float(sm[int(f) + 60]))
done(m, ["ACV_player"], ["ACV_lantern", "ACV_ember"], [], ARGS, log, sat=.16, ssat=.6, warm_emit=["ACV_ember"], coat=.25)
