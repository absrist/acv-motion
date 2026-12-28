"""No jumps inside 1 camera move (PC, 28 Dec 2026). When the voice is faster than the plan, a clip that runs under several lines was cut at every line and jumped a few seconds forward or back.
  even(): such a run of the same clip gets 1 even speed from its first to its last picture. Only for clips in MOVE: the camera moves and nothing in them belongs to a single word. Typed pages and counts stay on their words.
  opening(): the opening from its own plates and layers instead of the joined review cut of 22 Dec (whose card says "55 km"; 33 is right, places v4). The flight ends at the village; the farm is 1 piece, the name comes
             right after it's said and the small map on "about 3 km from the border"; Dimbam's card comes right after "about 33 km away", the 2nd card on "Was that tip planted?".
  place(): another scene where the finished one has people in it who don't belong to the line (PLACE).
  apply(T3, N, B, k, segs) does all 3.
  OWN = {clip put together here: [("P" picture | "L" layer, file, from, to (seconds of the shot), second of the file at "from", speed, order)]}: premiere_timeline_v1.py takes the single files from it."""
import os, json, hashlib, subprocess
MOVE = set("city m_camps hutin tent view eletrick ver road m_vill mmh jail4 jd crt bench m_nagappa ridge9".split()); OWN, FILES = {}, {}
TMP = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/v9/own"
PLACE = {("IX", "M:fieldhouse@38"): "M:emptyhouse@.6!", ("VIII", "M:DUST@2.9"): "M:emptytag@2.9*1.4!"}      # 29 Dec: "It never reached the court": a clean shape in the dust says the opposite (it lay there and was taken), so an evidence tag tied to nothing. 28 Dec: the finished house of IX S01 has the gang in front of it; "His family turns down the state funeral" needs nobody there (scene CH09_S06b_empty-house)
def place(T3, k, S):
    o = []
    for z in S:
        z = list(z); n = next((b for (c, a), b in PLACE.items() if c == k and z[2].startswith(a)), None)
        if n: z[2] = n; r = T3.make(T3.parse(n)[0])[1]; assert not r, r
        o.append(z)
    return o
def even(T3, S):
    S = [list(z) for z in S]; prev = None; R = []
    for z in S:
        m = T3.parse(z[2]); q = T3.Mov(z[2], z[1] - z[0], prev) if m else None; prev = q; R.append((m[0] if m else None, q))
    i = 0
    while i < len(S):
        j = i
        while R[i][0] in MOVE and j + 1 < len(S) and R[j + 1][0] == R[i][0]: j += 1
        if j > i and any(abs(R[n + 1][1].a - R[n][1].a - (S[n][1] - S[n][0]) * R[n][1].sp) > .12 for n in range(i, j)):
            a0, L, D, s0 = S[i][0], S[j][1] - S[i][0], R[i][1].D, R[i][1].a; e = max(min(D, R[n][1].a + (S[n][1] - S[n][0]) * R[n][1].sp) for n in range(i, j + 1)); sp = (e - s0) / L; sp = min(1., (D - s0) / L) if sp < 1 else sp
            for n in range(i, j + 1): S[n][2] = f"M:{R[i][0]}@{s0 + (S[n][0] - a0) * sp:.3f}*{sp:.4f}!"
        i = j + 1
    return S
def own(T3, N, B, name, I, L):
    """the working clip of a shot, 1 second = 1 second of the film: its plates one after the other, its layers on top"""
    if not getattr(T3, "_own", 0): w = T3.wc; T3.wc = lambda n: FILES.get(n) or w(n); T3._own = 1
    I = [(k, f, round(a, 3), round(b, 3), round(s, 3), round(v, 4), j) for k, f, a, b, s, v, j in I]; h = hashlib.md5(json.dumps([I, [os.path.getmtime(x[1]) for x in I]]).encode()).hexdigest()[:10]; o = f"{TMP}/{name}_{h}.mp4"; OWN[name] = I; FILES[name] = o; N.MOV[name] = [I[0][1]]
    if os.path.exists(o): return
    os.makedirs(TMP, exist_ok=True); a, fc = [], []; P = [i for i, x in enumerate(I) if x[0] == "P"]; n = lambda x: round(x[3] * 24) - round(x[2] * 24)
    for i, (k, f, u0, u1, s, v, j) in enumerate(I):
        a += ["-ss", f"{max(0, round(s * 24) - .4) / 24:.5f}", "-i", f]; sc = "scale=1040:586:in_color_matrix=bt709" + (":flags=bicubic+accurate_rnd+full_chroma_int,format=gbrp" if k == "P" else ",format=gbrap")
        fc.append(f"[{i}:v]setpts=(PTS-STARTPTS)/{v},fps=24,{sc},trim=end_frame={n(I[i])},setpts=PTS-STARTPTS" + (f"+{round(u0 * 24)}/24/TB" if k == "L" else "") + f"[v{i}]")
    fc.append("".join(f"[v{i}]" for i in P) + f"concat=n={len(P)}:v=1[b]"); c = "b"
    for i, x in enumerate(I):
        if x[0] == "L": fc.append(f"[{c}][v{i}]overlay=format=gbrp:eof_action=pass[c{i}]"); c = f"c{i}"
    fc.append(f"[{c}]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]"); t = o + f".{os.getpid()}.mp4"
    subprocess.run([B.FF, "-v", "error", "-y", *a, "-filter_complex", ";".join(fc), "-map", "[v]", "-an", "-r", "24", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-bf", "0", "-g", "12", "-threads", "3", "-colorspace", "bt709", t], check=True); os.replace(t, o)
def opening(T3, N, B, S):
    """layer times measured in the files (seconds): village name 1.62 to 6.79, "The old house" 17.04 to 23.75, "Armed men" from 27.21, the men's lights from 24.46, small map 6.83 to 16.46; Dimbam: name full at 8.35, card 1 full at 8.75, card 2 from 11.05 to 11.6. Word times: checks/word_at.py"""
    if not any(z[2].startswith("M:O@19") for z in S): return S
    G = N.G; CO, CV, P = G + "Cold open v1/", G + "Cold open v1/Overlays v3/", G + "CH10 final v2/"; V3 = P + "Overlays v3/"; T = {B.clean(x[2])[:14]: x[0] for x in B.timed("Open") if x[2]}; at = lambda w: next((v for q, v in T.items() if q.startswith(w)), None)
    I = [at(w) for w in ("This is Dodda", "In the old hou", "Then men", "How many", "They find him", "And that night", "Was that tip", "He'd keep")]
    if None in I: return S                                      # one of these lines is cut: the old way
    D, O, F0, H, F1, Z0, Z1, Z2 = I; v = min(1.45, 19.6 / D); own(T3, N, B, "opfly", [("P", P + "Plates/CH10_S01_descent-to-gajanur_plate_v3.mp4", 0, D, 19.6 - D * v, v, 0), ("L", CV + "INTRO_S01_descent_dates_v3.mov", 0, D, 0, 1., 0)], D)
    f = CV + "INTRO_S02_farm_"; L = F1 - D; sp = 24.9 / (F0 - D); o, h = O - D + .2, H - D + .1; assert 6 < o - .2 and o + 3.8 < h - .2, (o, h)
    own(T3, N, B, "opfarm", [("P", CO + "INTRO_S02_gajanur_farm_push_v1.mp4", 0, L, 0, sp, 0), ("L", f + "routes_v3.mov", 0, L, 0, sp, 0), ("L", f + "places_v4.mov", 0, 6, 1.62 - .4 * sp, sp, 1), ("L", f + "places_v4.mov", o - .2, o + 3.8, 17.04 - .2 * 1.9, 1.9, 1), ("L", f + "places_v4.mov", h - .2, L, 27.21 - .2 * sp, sp, 1),
                             ("L", f + "locator_v1.mov", 0, L, 6.83 - 2.0 * sp, sp, 2), ("L", f + "dates_v3.mov", 0, L, 0, sp, 3)], L)
    L, q = Z2 - Z0, Z1 - Z0; s0 = 8.35 - 3.6 * 1.3; m = (8.9 - s0) / 1.3; W = [(0, m, s0, 1.3), (m, q, 8.9, min(1., 2.3 / (q - m))), (q, L, 11.2, min(1., 2.8 / (L - q)))]; x = lambda k, f, j: [(k, f, *w, j) for w in W]
    own(T3, N, B, "opdim", x("P", P + "Plates/CH10_S04_stf-at-dimbam_plate_v3.mp4", 0) + x("L", V3 + "CH10_S04_stf-at-dimbam_routes_v3.mov", 0) + x("L", V3 + "CH10_S04_stf-at-dimbam_places_v4.mov", 1) + [("L", CV + "INTRO_S06_stf-at-dimbam_dates_no-counter_v1.mov", 0, L, .5, .8, 2)], L)
    o = []; done = set()
    for z in S:
        k = "fly" if z[1] <= D + .01 else "farm" if D - .01 <= z[0] < F1 - .01 else "dim" if Z0 - .01 <= z[0] < Z2 - .01 else None
        if k is None: o.append(list(z))
        elif k not in done: done.add(k); a, b = {"fly": (0., D), "farm": (D, F1), "dim": (Z0, Z2)}[k]; o.append([a, b, f"M:op{k}@0*1!", z[3], z[4]])
    return o
def apply(T3, N, B, k, S): S = place(T3, k, S); return even(T3, opening(T3, N, B, S) if k == "Open" else S)
