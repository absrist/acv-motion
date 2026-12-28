# makes chapter9/build_ch09_s05c_letter_v1.py out of the notebook's own script: same rock, light, forest and book, and in front of it a folded letter
D = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/chapter9/"; s = open(D + "build_ch09_s05_notebook_v3.py", encoding="utf8").read()
def s1(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:70]); s = s.replace(a, b)
i = s.index('"""', 3) + 3
s = '''"""CH09 S05c: the letter to his wife, closed (PC, 29 Dec 2026). "There was a letter to his wife, too. We'll leave that one closed."
Same rock, morning light, forest and notebook as S05 (made out of build_ch09_s05_notebook_v3.py). In front of the open book lies 1 sheet of the same ruled paper, folded twice. The wind lifts the fold a little, the light shines through, and it falls shut again on "closed".
The camera stands still and keeps its distance: it doesn't go closer to look. Our own prop; nothing on it can be read, the outside is empty.
  FB1_RES=1920x1080 blender -b --factory-startup -y --python build_ch09_s05c_letter_v1.py -- <out.blend> <still.png> <samples> <frames>
  env LX LY LYAW (place of the letter), F_UP F_TOP F_DOWN F_SHUT (the wind), CAMR CAMH CAMA LENS FST, EXP"""''' + s[i:]
s1('{"S05": "984", "S08": "528"}[SHOT]', '"240"'); s1('paper("ACV_nb_paper_l", BL, IM[0])', 'paper("ACV_nb_paper_l", IM[0], IM[0])'); s1('TURNS = [(70, 150), (205, 300), (330, 412), (470, 570), (640, 730), (800, 900)] if not LAST else []', 'TURNS = []')
a = s.index("biro(.200, -.075"); b = s.index("\n", a)
s = s[:a] + '''LX, LY, LYAW = E("LX", ".020"), E("LY", "-.228"), math.radians(E("LYAW", "9"))
gh = lambda x, y: float(H(np.array([[x]]), np.array([[y]]))[0, 0])
LW, LH, NU, NL = .081, .103, 46, 26      # a quarter of a page: folded once across, once along
def profile(s_, v, r):
    """the folded strip from the free edge of the lower half to the fold (left, x = 0), round it, and out along the upper half; s_ = how far the wind has lifted it, v = place along the fold, r = radius of the fold"""
    u = (np.arange(NU) + .5) / NU; lo = np.radians(180 - 1.0 * (1 - u)) ; m = 7; bend = np.linspace(180, 0, m + 1)[1:] - 90 / m; q = s_ * (1 + .30 * v)      # the corner near us goes first
    up = np.radians((3.4 - 2.6 * u) * (1 - q) + q * (15 + 26 * u ** 1.4)); a = np.concatenate([lo, np.radians(bend), up]); d = np.concatenate([np.full(NU, LW / NU), np.full(m, math.pi * r / m), np.full(NU, LW / NU)])
    x = LW + np.concatenate([[0], np.cumsum(np.cos(a) * d)]); z = np.concatenate([[0], np.cumsum(np.sin(a) * d)]); return x, z - z[:NU + 1].min(), np.concatenate([[0], np.cumsum(d)]) / d.sum()
def folded(s_):
    P_ = []
    for (r, dz, sh) in ((.00105, .0002, 0.0), (.00050, .00072, .0004)):      # outer and inner half of the first fold, one inside the other
        for j in range(NL + 1): v = j / NL - .5; x, z, w = profile(s_, -v * 2, r); P_ += [(x[k] + (sh if k < len(x) else 0), v * LH, z[k] + dz) for k in range(len(x))]
    n = len(P_) // 2 // (NL + 1); o, i_ = NL * n, NL * n + (NL + 1) * n      # the first fold itself: a round edge along the top
    for t in (.33, .67): P_ += [((P_[o + k][0] * (1 - t) + P_[i_ + k][0] * t), LH / 2 + .0005, (P_[o + k][2] * (1 - t) + P_[i_ + k][2] * t)) for k in range(n)]
    return P_, n
V0, n_ = folded(0.0); F_, U_ = [], []; nn = (NL + 1) * n_
for h_ in (0, 1):
    for j in range(NL):
        for k in range(n_ - 1): q = [h_ * nn + j * n_ + k, h_ * nn + j * n_ + k + 1, h_ * nn + (j + 1) * n_ + k + 1, h_ * nn + (j + 1) * n_ + k]; F_.append(tuple(q if h_ == 0 else q[::-1]))
R_o, R_i, R1, R2 = NL * n_, nn + NL * n_, 2 * nn, 2 * nn + n_
for A_, B_ in ((R_o, R1), (R1, R2), (R2, R_i)): F_ += [(A_ + k, A_ + k + 1, B_ + k + 1, B_ + k) for k in range(n_ - 1)]
lp = paper("ACV_nb_paper_letter", BL, IM[1]); lt = K.mesh("ACV_letter", V0, F_, lp); uv = lt.data.uv_layers.new(name="UVMap")
def uvof(i):
    if i >= 2 * nn: k = (i - 2 * nn) % n_; return (k / (n_ - 1), .5)
    h_, i = divmod(i, nn); j, k = divmod(i, n_); return (k / (n_ - 1), (.5 * j / NL) if h_ == 0 else 1 - .5 * j / NL)
for p_ in lt.data.polygons:
    for l_ in p_.loop_indices: uv.data[l_].uv = uvof(lt.data.loops[l_].vertex_index)
lt.shape_key_add(name="shut"); NS = 14
for q in range(1, NS + 1):
    k = lt.shape_key_add(name=f"s{q}"); co = folded(q / NS)[0]; k.data.foreach_set("co", np.asarray(co, np.float32).ravel())
KY = lt.data.shape_keys; KY.use_relative = False
for kb in KY.key_blocks: kb.interpolation = "KEY_LINEAR"
fr = [kb.frame for kb in KY.key_blocks]; F_UP, F_TOP, F_DOWN, F_SHUT = (E(k, d) for k, d in (("F_UP", "56"), ("F_TOP", "84"), ("F_DOWN", "99"), ("F_SHUT", "123")))
def wind(f):
    if f <= F_UP: return .05 * float(SS((f - F_UP + 26) / 26)) * (.5 + .5 * math.sin(f * .9))
    if f < F_TOP: t = (f - F_UP) / (F_TOP - F_UP); return float(SS(t)) * .86 + .05 * math.sin(f * .55) * t
    if f < F_DOWN: return .86 + .05 * math.sin(f * .55) + .03 * math.sin(f * 1.3)
    if f < F_SHUT: t = (f - F_DOWN) / (F_SHUT - F_DOWN); return max(0, (.86 + .05 * math.sin(F_DOWN * .55)) * (1 - t ** 1.7))
    t = f - F_SHUT; return .085 * math.exp(-t / 5) * abs(math.sin(t * .42))      # it touches down, comes up a hair, and lies
for f in range(1, FRAMES + 1): KY.eval_time = fr[0] + (fr[-1] - fr[0]) * min(1, max(0, wind(f))); KY.keyframe_insert("eval_time", frame=f)
for p_ in lt.data.polygons: p_.use_smooth = True
lt.location = (LX, LY, max(gh(LX + a * .04, LY + b * .05) for a in (-1, 0, 1, 2) for b in (-1, 0, 1)) + .0006); lt.rotation_euler.z = LYAW
biro(.200, -.075, .006, math.radians(68)); log("letter")      # the pen lies where it lies in S05''' + s[b:]
s1('("ACV_leaf_nb_dry", (x, y,', '("ACV_leaf_nb_dry", (x, y,') ; s1('keep=["ACV_sun", "ACV_nb_paper"]', 'keep=["ACV_sun", "ACV_nb_paper"]')
s1("    if (p / .19) ** 2 + (q / .13) ** 2 < 1: continue      # the book itself stands in the sun", "    if ((p - LP) / .105) ** 2 + ((q - LQ) / .062) ** 2 < 1: continue      # the letter stands in the sun, the book behind it in spots")
s1("V, F = [], []\nfor i in range(int(E(\"NGOB\"", "V, F = [], []; LC = Vector((LX + .05, LY, 0)); LP, LQ = LC.dot(u1), LC.dot(u2)\nfor i in range(int(E(\"NGOB\"")
s1("go.visible_transmission = False", "go.visible_transmission = False\nfor f in range(1, FRAMES + 1, 3): w = .0065 * math.sin(f / 24 * 1.25) + .0035 * math.sin(f / 24 * 2.9 + 1); go.location = tuple(u1 * w + u2 * (.0045 * math.sin(f / 24 * 1.7 + .6))); go.keyframe_insert('location', frame=f)")
a = s.index("if not LAST:\n    R_ = lambda a, rad, h"); b = s.index("sc.frame_set(1); Q.finish(")
s = s[:a] + '''CA, CR, CH = math.radians(E("CAMA", "-68")), E("CAMR", ".40"), E("CAMH", ".215"); LK = (LX + E("LKX", ".046"), LY + E("LKY", ".032"), .012); CP = (LX + .04 + CR * math.cos(CA), LY + CR * math.sin(CA), CH); FO = (LX + .055, LY - .02, .010)
MV.path(FRAMES, [(0, CP, LK, FO, 0, E("LENS", "62")), (1, (CP[0] + .006, CP[1] + .001, CP[2]), LK, FO, 0, E("LENS", "62"))], fstop=E("FST", "7"), a=.10)      # it stands: 6 mm in 8 seconds
''' + s[b:]
p = D + "build_ch09_s05c_letter_v1.py"; compile(s, p, "exec"); open(p, "w", encoding="utf8", newline="\n").write(s); print("ok", len(s))
