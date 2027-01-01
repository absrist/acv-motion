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
PLACE = {("IX", "M:fieldhouse@38"): "M:emptyhouse@.6!", ("VIII", "M:DUST@2.9"): "M:emptytag@2.9*1.4!", ("IX", "M:notebook@30.9"): "M:letter@1.8*1!", ("End", "M:COWS@0"): "M:COWS2@0*1.3!", ("V", "M:srini@13"): "M:srini@6!", ("End", "M:FLAME@8!"): "M:LAMP@0*1!", ("IX", "M:bpass@1!"): "M:bpass@1.5*1.3!", ("VIII", "M:NINE@9"): "M:NINE@10.6*1.2!", ("XII", "M:sunrise@0"): "M:sunrise@7.4*1.35!", ("XII", "M:S13OUT@0!"): "M:S13OUT@3.3!", ("V", "M:p_but@0"): "M:p_but@8.2!", ("XI", "M:FOUR@0"): "M:FOUR@1.5*1.3!", ("XII", "M:mic12@3.5!"): "M:mic12@11.2!", ("XII", "M:chairs12@0"): "M:chairs12@4.5*1.2!", ("XI", "M:CROSSING@0"): "M:CROSSING@2.05*1.4!", ("X", "M:SLATE@1.2"): "M:SLATE@1.5*2.1!", ("End", "M:HIDE@0"): "M:HIDE@4.67*1.15!", ("End", "M:OTHERS@0"): "M:OTHERS@.8*1.23!", ("XI", "M:TOWN@0"): "M:TOWN@3.25*1.3!", ("VIII", "M:POT@0"): "M:POT@2.2*1.3!", ("IV", "M:stream@0"): "M:stream@2.2*1.3!"}      # 29 Dec: "It never reached the court": a clean shape in the dust says the opposite (it lay there and was taken), so an evidence tag tied to nothing. 28 Dec: the finished house of IX S01 has the gang in front of it; "His family turns down the state funeral" needs nobody there (scene CH09_S06b_empty-house)
# 29 Dec, after 2 strangers compared all 442 pictures with their words: "We'll leave that one closed" stood over an open book whose page turns (now a folded letter); "the police posts were gone" over a post that still stood (now it's gone); on "4 men are walking with him" a bush hid 2 of the 5
# The last picture, timed to the user's own reading: the lamp is lit on "the first prayer", the day goes on "Not for the man the forest hid", the lamp is set down on "without a gun" and burns on alone for 6 s. (Version 8 ended before the day went out: its preview was timed for a slower voice.)
# checks/cut_off_end.py found 2 more scenes that the fast voice cut off before their last moment: the bus is past and the inspector stands there alone, he noticed nothing; the camera comes down to the empty tape player that the next shot shows; the lamp goes out for both stacks right after "We won't pick for you."; the marker comes on "But for the escape"
# 1 Jan: found by checks/missed_moments.py: XI S03, the boat's lamp goes out on the far bank (picture 465) after "the wrong side of it", just before "And he can't see properly"; X S05, the 2nd letter is finished (picture 145; SLATE counts on a scale of 288 pictures, the clip has 192: 1.5*2.1 = picture 24 at 1.4)
# 1 Jan: Ending S09, the 2nd light comes out from behind a trunk (picture 402) on "The elephants." (from 0 at 1.3 it came 2.7 seconds later)
# 1 Jan: Ending S10, its 3 lights come closer to their words (gang killed .65, police beat 5.2 for 4.9, Mysuru 10.9 for 9.9); not past second 22, there a 4th light shows at the right edge
# 1 Jan: slow moments (checks/cut_off_end.py with .6 3.5): XI S04, the lights go out of focus again on "The right one was weak"; VIII S07, pot, flask and lantern stand whole in the picture; IV S12, his cloth on the branch hangs whole in the picture (all 3 only started later, their first 2 seconds hardly move)
# 1 Jan: XII S12, the microphone's small lamp goes out at picture 481: from second 4.5 at 1.2 it goes out right after "imagination" (from 0 at 1.3 the cut came at 468, before it)
# 1 Jan: XII S10, the focus goes glass, microphone, empty chair: from second 11.2 the microphone comes on "didn't deny it" and the empty chair on "Why couldn't they take him alive?" (from 3.5 the cut came before the chair)
# 1 Jan: XI S08, the 4 blankets round the embers: started at second 1.5 each blanket goes with its line, and at the end only 1 is left (from 0 the cut came just as the 3rd one went)
WHOLE = {("Open", "M:title@0!"): 1.5, ("XI", "M:WAYSDOWN@0"): 3.25}      # this clip must run to its very end (the title's fade-out): it starts at this second, and its speed is set so that the end of the clip is the end of the shot
# 1 Jan: XI S13, the camera sinks to the fork and arrives exactly at the picture where the 1st lamp goes on (from 0 it was cut on the way, a small jump)
# 1 Jan: XII G, the camera comes down to the open player (as in V8 v2), which gets sharp only from about picture 390: from second 7.4 at 1.35 the cut comes at 397 with the player sharp (from 6.2 at 1.3 it came at 361, still soft); its lid comes in at 215, so the road is empty for the first second
# a cut that moves: (chapter, picture that starts later) -> (the line it starts with, the picture before it, its new code). "40 of them, for people who don't have one. A temple." stood over a brass pot; the flight over the roofs ends on houses and temple, so it stays until the next line
MOVED = {("V", "M:tap@0"): ("He uses his own salary", "M:roofs@0", "M:tap@6*1.3!")}
def moved(T3, B, k, S):
    S = [list(z) for z in S]
    for i in range(1, len(S)):
        r = next((v for (c, a), v in MOVED.items() if c == k and S[i][2].startswith(a)), None)
        if not r or not S[i - 1][2].startswith(r[1]): continue
        x = next((x for x in B.timed(k) if x[2] and B.clean(x[2]).startswith(r[0])), None)
        if x is None or not S[i][0] + .5 < x[0] < S[i][1] - 2: continue      # the line is cut, or the voice runs another way
        t = x[0] - .4; L = t - S[i - 1][0]; sp = min(1.3, (T3.Mov(r[1] + "!", 1, None).D - .9) / L); S[i - 1][1] = S[i][0] = t; S[i - 1][2] = f"{r[1]}*{sp:.4f}!"; S[i][2], S[i][3] = r[2], x[2]
    return S
def place(T3, k, S):
    o = []
    for z in S:
        z = list(z); w = next(((a, v) for (c, a), v in WHOLE.items() if c == k and z[2].startswith(a)), None)
        if w: n = T3.parse(z[2])[0]; D = T3.Mov(z[2], 1, None).D; L = z[1] - z[0]; sp = (D - .04 - w[1]) / L; z[2] = f"M:{n}@{w[1]}*{sp:.4f}!" if .85 < sp < 1.35 else z[2]
        n = next((b for (c, a), b in PLACE.items() if c == k and z[2].startswith(a)), None)
        if n: z[2] = n; r = T3.make(T3.parse(n)[0])[1]; assert not r or r.startswith("ok"), r      # "ok 16.0 s" = just made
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
def apply(T3, N, B, k, S): S = moved(T3, B, k, place(T3, k, S)); return even(T3, opening(T3, N, B, S) if k == "Open" else S)
