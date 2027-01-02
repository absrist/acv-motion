"""Version 9 of the film (PC, 2 Jan 2027, after the user's answers): version 8 with the chosen cuts, new words (v9_words.json), new pictures (PUT) and the cards (v9_cards.json).
Every old line keeps its pace and its voice. A new line lasts as long as it takes to say it; if the old reading still holds its words, they are cut out of it ("voice"), otherwise the line has no voice yet and its words stand in gold.
A new scene plays from its final clip as soon as that is there, before that from its small preview.
  python film_v9.py plan | put | parts | part <chapter> | sheets <chapter> ... | join <out.mp4> | voice <clean.wav> <out.wav> | lines | page ...      (OUT = work folder, JOBS, ENDTAIL as in silent_test_v9.py)"""
import os, sys, json, re, functools, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE); ARG = list(sys.argv)
W9 = json.load(open(HERE + "/v9_words.json", encoding="utf8")); NEW = {int(a): b for a, b in W9["new"].items()}; VOICE = {int(a): b for a, b in W9["voice"].items()}
os.environ["CUT"] = ",".join(map(str, W9["cut"])); os.environ.setdefault("ENDTAIL", "6.58"); SCR = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/"; os.environ.setdefault("OUT", SCR + "v11")
sys.argv = [ARG[0]]; import silent_test_v9 as V9; sys.argv = ARG
V8, T3, B, N, S = V9.V8, V9.T3, V9.B, V9.N, V9.S; V7 = V8.V7; LINES = V9.LINES; G = N.G; X = T3.X
# ---------------------------------------------------------------- the words
U = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
def spoken(w):      # how many words a number is when it is said
    m = re.match(r"[^\d]*([\d.,]+)", w)
    if not m: return 1
    n = int(re.sub(r"\D", "", m[1]) or 0); return 1 if n <= 20 or n in (30, 40, 50, 60, 70, 80, 90) else 2 if n < 100 or 1900 <= n < 2030 else 3
def say(i, nx, silence):
    x = NEW[i]; g = V8.gap(x, nx, silence)
    if i in VOICE: return sum(b - a for a, b in VOICE[i]) + .16 * (len(VOICE[i]) - 1) + g
    return sum(spoken(w) for w in x.split()) / 2.95 + .22 * len(re.findall(r"[.?!,:](?= )", x)) + .25 + g
old_table = V9.table
# the chapter titles (user, 2 Jan: "Let the title card finish showing. It cuts in between."): the layer plays from .875 s; its last letter comes at LAST; it stands 1.7 s more, then fades. The voice waits until the title is written
import random as _r
def _last(no, T):
    q = _r.Random(no); t = 1.90
    for c in T: u = t; t += q.uniform(.13, .20) + (.07 if c == " " else 0)
    return round(u, 2)
LAST = {k: _last(B.ORDER.index(k), B.NAME[k][1]) for k in B.ORDER if k not in ("Open", "I", "End")}; LAST["II"] = LAST["III"] = 3.6; TITLE = {k: (v - .875 + 1.7, v - .875 + 2.8) for k, v in LAST.items()}      # (fade starts, gone), seconds after the chapter's start
LEADX = {k: max(0., v - .875 + .45 - 1.4) for k, v in LAST.items()}
@functools.lru_cache(None)
def table(k):
    o = [list(e) for e in old_table(k)]
    for j, e in enumerate(o):
        if e[4] in NEW and e[5] > 0: n = next((q for q in o[j + 1:] if q[5] > 0), None); e[2] = NEW[e[4]]; e[5] = say(e[4], (NEW.get(n[4]) or B.clean(n[2])) if n and n[2] else None, n is None or n[2] is None)
    for e in o[:1]: e[5] += LEADX.get(k, 0)
    for e in o: e[5] += {664: 1.6}.get(e[4], 0) if e[5] > 0 else 0      # a little longer: the camp's name and the chief's name both need their time
    return o
V9.table = table; [f.cache_clear() for f in (V9.news, V9.timed9)]
@functools.lru_cache(None)
def where():      # line number -> (chapter, start, end) in the chapter's own seconds
    r = {}
    for k in B.ORDER:
        for e, a in zip(table(k), V9.news(k)):
            if e[4] is not None and e[5] > 0: r[e[4]] = (k, a, a + e[5])
    return r
# ---------------------------------------------------------------- the pictures
P9, Q9 = S + "v9pics/", S + "mv/"
WAIT = {}      # preview -> (folder, name) of the finished clip it stands for
def fin(name, prev, folder=None):      # the finished clip, or its preview
    d = folder or ('ENDING v1' if name[:6] == 'ENDING' else name[:4] + ' v1'); f = f"{G}{d}/{name}.mp4"; WAIT[Q9 + prev + ".mp4"] = (d, name); return [f] if os.path.exists(f) else [Q9 + prev + ".mp4"]
CLIPS = {"v9tent": fin("CH02_S08b_tent-from-far_v1", "CH02_S08b"), "v9hear": fin("CH03_S11_hearing_v1", "CH03_S11"), "v9files": fin("CH03_S11b_files-on-the-table_v1", "CH03_S11b"), "v9one": fin("CH03_S12_one-chair_v2", "CH03_S12"), "v9pegs": fin("CH04_S03_four-pegs_v1", "CH04_S03"), "v9pairs": fin("CH03_S13_66-pairs_v2", "CH03_S13"), "v9years": fin("CH03_S14_cell-years_v1", "CH03_S14"),
    "v9drive": fin("CH04_S05b_they-drive_v1", "CH04_S05b"), "v9rocks": fin("CH04_S05c_boulders_v1", "CH04_S05c"), "v9fight": fin("CH04_S06b_ambush_v1", "CH04_S06b"), "v9after": fin("CH04_S06c_after_v1", "CH04_S06c"), "v9up": fin("CH05_S08b_he-gets-up_v1", "CH05_S08b"), "v9gone": fin("CH05_S08c_he-is-gone_v1", "CH05_S08c"),
    "v9taken": fin("CH06_S08_officer-taken_v1", "CH06_S08"), "v9hero": fin("CH06_S10_film-hero_v1", "CH06_S10"), "v9night": fin("CH06_S35_cell-night_v1", "CH06_S35"), "v9medal": fin("CH07_S04b_medallion_v1", "CH07_S04b"), "v9walk": fin("CH08_S03_5-men-on-the-road_v2", "walk"), "v9shells": fin("CH09_S06c_27-shells_v1", "CH09_S06c"),
    "v9river": fin("CH10_S04b_river-with-him_v1", "CH10_S04b"), "v9boat": fin("CH11_S03b_he-leaves-by-boat_v1", "CH11_S03b"), "v9mirror": fin("CH11_S10b_officer-at-the-mirror_v1", "CH11_S10b"), "v9brass": fin("CH12_S11b_shells-on-the-road_v1", "CH12_S11b"), "v9queue": fin("ENDING_S03b_queue_v1", "ENDING_S03b"), "v9cows": fin("ENDING_S12_checkpost-with-cows_v3", "cows"),
    "v9over40": fin("CH05_S15_gang-over-40_v1", "CH05_S15a"), "v9left8": fin("CH05_S15_gang-8-left_v1", "CH05_S15b"), "v9day": fin("ENDING_S13_temple-flowers-day_v3", "ENDING_S13a"), "v9eve": fin("ENDING_S13_lamp-stays_v3", "ENDING_S13c")}
X9 = json.load(open(HERE + "/v9_graphics.json", encoding="utf8")) if os.path.exists(HERE + "/v9_graphics.json") else {}      # maps, calendar, demands page, rewind, eyes, road with smoke: code -> [files]
CLIPS.update({c: [f.replace("$G/", G).replace("$S/", S) for f in L] for c, L in X9.get("clips", {}).items()}); N.MOV.update(CLIPS); STILLS = {c: f.replace("$G/", G).replace("$S/", S) for c, f in X9.get("stills", {}).items()}; X.STILL.update(STILLS); N.STILL.update(STILLS)
# (chapter, from (line, seconds after its start), up to, picture, number in the shot list). "up to" is the start of that line (or a moment in it)
PUT = [("II", (152, 0), (155, 0), "M:v9tent@1!", "8b"),
    ("III", (187, 1.0), (191, 0), "M:v9rew@0!", "1"), ("III", (217, 0), (221, 0), "M:v9hear@.6!", 11), ("III", (221, 0), (225, 0), "M:v9files@.6!", "11b"), ("III", (225, 0), (227, 0), "M:v9one@3!", 12), ("III", (227, 0), (229, 0), "M:v9pairs@1.5!", 13), ("III", (239, 0), (244, 0), "M:v9years@.5!", 14), ("III", (273, 0), (275, 0), "M:supreme@1!", 16),
    ("IV", (284, 0), (286, 0), "M:v9pegs@1!", 3), ("IV", (289, 0), (292, 0), "M:v9drive@.8!", 5), ("IV", (292, 0), (294, 1.7), "M:v9rocks@2!", "5c"), ("IV", (294, 1.7), (296, 0), "M:v9fight@.4!", 6), ("IV", (296, 0), (298, 0), "M:v9after@1!", "6c"),
    ("V", (344, 0), (345, 2.2), "M:v9up@.1!", 8), ("V", (345, 2.2), (346, 0), "M:v9gone@7!", "8c"), ("V", (379, 0), (379, 2.95), "M:v9over40@1!", 15), ("V", (379, 2.95), (380, 0), "M:v9left8@3.95!", 15),
    ("VI", None, (404, 0), "M:desk@0!", 1), ("VI", (411, 0), (412, 0), "M:v9taken@1!", 8), ("VI", (412, 0), (415, 0), "M:v9hero@.5!", 10), ("VI", (424, 0), (425, 0), "M:v9count@0!", 16), ("VI", (432, 0), (435, 0), "M:v9dem@1!", 20), ("VI", (446, 0), (448, 0), "M:v9night@.8!", 35), ("VI", (452, 0), (453, 0), "M:v9count@8.2!", 36), ("VI", (483, 0), (485, 0), "M:cargov2@0!", 52),
    ("VII", (495, 0), (496, 0), "M:v9medal@1!", 4),
    ("III", (247, 0), (250, 0), "M:trial9@10.6!", 16), ("VIII", (590, 0), (593, 0), "M:nightwalk@5!", 27), ("VIII", (541, 0), (544, 0), "M:v9walk@4.2!", 3), ("VIII", (576, 0), (577, 0), "S:v9dinakar~.50,.52,.86>.50,.48,.70", 24),
    ("IX", None, (610, -.1), "M:LORRIES@0!", 1), ("IX", (610, -.1), (612, 0), "M:v9delhi@0!", 1), ("IX", (621, 0), (624, 0), "M:v9camp@0!", 3), ("IX", (630, 0), (632, 3.2), "M:TOWN@0!", 4), ("IX", (632, 3.2), (635, 0), "M:yguest@1.7!", 4), ("IX", (649, 0), (651, -.1), "M:v9cal@0!", 7), ("IX", (651, -.1), (652, 0), "M:sixthc@1!", 7), ("IX", (652, 0), (652, 4.2), "M:v9cal@12!", 7), ("IX", (657, 0), (658, 0), "M:v9shells@2!", "6c"),
    ("X", (670, 0), (672, 0), "M:v9river@.5!", 4), ("X", (688, .8), (690, 0), "M:v9eyes@0!", 12), ("X", (690, 0), (692, 0), "S:v9kvk~.50,.54,.90>.50,.48,.72", 13),
    ("XI", (715, 0), (719, 0), "M:v9boat@.5!", 3), ("XI", (732, 0), (733, 0), "M:PHONE@5!", 8), ("XI", (733, 0), (735, 0), "S:v9kvk~.50,.46,.66>.50,.52,.82", 9), ("XI", (735, 0), (738, 0), "M:v9mirror@.5!", 10),
    ("XII", (803, 2.2), (816, 0), "M:v9smoke@0!", 8), ("XII", (824, 0), (828, 0), "M:v9brass@1!", "11b"), ("XII", (830, 0), (831, 0), "S:v9saga~.50,.52,.90>.50,.48,.74", 13),
    ("End", (852, 0), (854, 0), "M:v9queue@1!", 3), ("End", (876, 0), (878, 0), "M:v9cows@1.5!", 12), ("End", (878, 0), (880, 0), "M:v9day@.5!", 13), ("End", (880, 0), None, "M:v9eve@.3!", 13)]
NOW = [("VI", 406, 408, "BOARD", "S:v9board~.52,.52,.94>.52,.46,.62"), ("VI", 409, 410, "NEG", "S:v9neg~.40,.52,.80>.58,.50,.72"), ("VI", 425, 426, "NEG2", "S:v9neg~.62,.50,.62>.44,.50,.72")]      # the same place, another picture (his real photo: only a test photo in this film)
if os.environ.get("NOPHOTO"): NOW = []      # the Premiere timeline gets no test photo: the drawn one stays until his real photo is bought
segs_old = V9.segs9e
def moment(q, k, end):
    if q is None: return end
    n = where()[q[0]]; assert n[0] == k, (q, n); return n[1] + q[1]
@functools.lru_cache(None)
def segs(k):
    R = [list(z) for z in segs_old(k)]; E = V9.timed9(k)[-1][1]; W = {e[2]: i for i, e in enumerate(table(k)) if e[2]}
    for c, i0, i1, was, now in NOW:
        if c == k: a, b = where()[i0][1], where()[i1][1]; h = [z for z in R if z[2].startswith("M:" + was + "@") and a - .1 <= z[0] < b]; assert h, (was, a, b); h[0][2] = now
    for c, p0, p1, code, nr in PUT:
        if c != k: continue
        if not ready(code): continue
        a, b = moment(p0, k, 0.), moment(p1, k, E); o = []
        for z in R:
            if z[1] <= a + .05 or z[0] >= b - .05: o.append(z); continue
            if z[0] < a - .05: o.append([z[0], a, *z[2:]])
            if z[1] > b + .05:
                m = re.match(r"(M:\w+@)([\d.]+)((?:-[\d.]+)?)((?:\*[\d.]+)?)(!?\^?)$", z[2]); p = f"{m[1]}{float(m[2]) + (b - z[0]) * float(m[4][1:] or 1 if m[4] else 1):.3f}{m[3]}{m[4]}{m[5]}" if m else z[2]; o.append([b, z[1], p, *z[3:]])
        o.append([a, b, code, next((e[2] for e, t in zip(table(k), V9.news(k)) if e[2] and e[5] > 0 and t >= a - .05), ""), nr]); R = sorted(o)
    for q, r in zip(R, R[1:]): q[1] = r[0]
    R[0][0] = 0.; R[-1][1] = E; return [tuple(z) for z in R if z[1] - z[0] > .05]
def ready(code):
    m = T3.parse(code); f = N.MOV.get(m[0], ["-"])[0] if m else X.STILL.get(re.split(r"[~^=]", code[2:])[0], "-"); ok = os.path.exists(f) if f[:2] not in ("1:", "2:") else True
    if not ok and code not in MISS: MISS.append(code); print("NOT THERE YET", code, f, flush=True)
    return ok
MISS = []; V9.segs9e = segs; T3.segs = segs
# ---------------------------------------------------------------- what lies over the pictures: the old layers that still fit, then the cards
DROP = set(W9.get("drop_layers", [])); OLD8 = {k: list(v) for k, v in V9.O8.items()}; TXT = {}
for k in B.ORDER:
    for e in old_table(k): e[4] is not None and TXT.setdefault(k, []).append((e[4], e[2]))
def over():
    for k, v in OLD8.items():
        if k not in B.ORDER: continue
        r = []; S0, S1 = V9.s8(k), segs(k)
        for l, off, dur, w in v:
            i, x = next((i, x) for i, x in TXT[k] if x.startswith(l))
            if w in DROP or i not in where(): continue
            a8 = next(e[0] for e in old_table(k) if e[4] == i); a1 = where()[i][1]; e0 = next((z[1] for z in S0 if z[0] - .01 <= a8 < z[1] - .01), None); e1 = next((z[1] for z in S1 if z[0] - .01 <= a1 < z[1] - .01), None); q = min(1, (e1 - a1) / (e0 - a8)) if e0 and e1 else 1
            o_, d_ = off * q, dur * q if dur else dur; g = TITLE[k][1] - .2 if k in TITLE else 0
            if a1 + o_ < g:      # not while the chapter's title stands
                pe = next((z[1] for z in S1 if z[0] - .01 <= g < z[1] - .01), g + 9); d_ = max(5.5, d_ - (g - a1 - o_)) if d_ else d_; o_ = g - a1
                if pe - g < 1.5: i, x = next((j, y) for j, y in TXT[k] if j in where() and where()[j][1] >= pe - .01); o_ = 0.; d_ = d_ and 7.
            r.append(((NEW.get(i) or x), o_, d_, w))
        N.OVER[k] = r
over()
CARDS = json.load(open(HERE + "/v9_cards.json", encoding="utf8")) if os.path.exists(HERE + "/v9_cards.json") else []
import numpy as np, cv2
def line_to(img, al, tr, t, W, q=1.):
    """the thin line of a label: from the edge of its box to the person, who moves (track.py). img: the picture (float BGR) or a see-through layer with its own alpha al"""
    f = (tr["sec"] + (t - tr["t"]) * tr["sp"]) * 24 + 1; P = tr["pts"]; x, y = (float(np.interp(f, [p[0] for p in P], [p[i] for p in P])) for i in (1, 2)); k = W / 1920; z = 4; h = img.shape[0]
    pt = lambda a, b: (int(a * k * z), int(b * k * z)); m0, m1 = (np.zeros((h * z, W * z), np.uint8) for _ in "ab"); a0, b0 = pt(tr["ax"], tr["ay"]), pt(x, y); w = lambda v: max(1, int(round(v * k * z)))
    cv2.line(m0, a0, b0, 255, w(5)); cv2.circle(m0, b0, w(7.5), 255, -1); cv2.line(m1, a0, b0, 255, w(2.2)); cv2.circle(m1, b0, w(5.5), 255, -1); m0, m1 = (cv2.resize(m, (W, h), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255 * q for m in (m0, m1))
    for m, c, g in ((m0, (11, 12, 6), .55), (m1, (233, 240, 242), .9)):
        img[:] = img * (1 - m * g) + np.float32(c) * m * g * (1 if al is None else 1)
        if al is not None: al[:] = al * (1 - m * g) + m * g
class Card:      # a card: 9 px up and in within .45 s, still, out within .35 s. blur: the picture under it goes out of focus
    L = None
    def __init__(s, c, a0): s.a, s.b = c["a"] - a0, c["b"] - a0; s.f = c["png"].replace("$S/", S); s.blur = c.get("blur", 0); s.i = None; s.fi, s.fo = c.get("in", .45), c.get("out", .35); s.tr = c.get("track"); s.a0 = a0
    def put(s, v, t):
        if not s.a <= t < s.b: return v
        if s.i is None: i = cv2.imread(s.f, cv2.IMREAD_UNCHANGED).astype(np.float32); al = i[:, :, 3:] / 255; z = lambda q: cv2.resize(q, (T3.PW, T3.PH), interpolation=cv2.INTER_AREA); s.c, s.al = z(i[:, :, :3] * al), z(al)[..., None]; s.i = 1
        ss = lambda x: (lambda u: u * u * (3 - 2 * u))(min(max(x, 0), 1)); q = ss((t - s.a) / s.fi + .04) if s.fi else 1.; q = min(q, ss((s.b - t) / s.fo)) if s.fo else q; dy = (1 - ss((t - s.a) / s.fi)) * 9 * T3.PH / 1080 if s.fi else 0
        if s.blur: w = cv2.GaussianBlur(v, (0, 0), s.blur * T3.PW / 1920 * max(.05, q)); v = w
        c, al = (s.c, s.al) if dy < .05 else [cv2.warpAffine(x, np.float32([[1, 0, 0], [0, 1, dy]]), (T3.PW, T3.PH), flags=cv2.INTER_LINEAR) for x in (s.c, s.al)]; al = al if al.ndim == 3 else al[..., None]
        v = v.astype(np.float32)
        if s.tr: line_to(v, None, s.tr, t + s.a0, T3.PW, q)
        return np.clip(v * (1 - al * q) + c * q, 0, 255).astype(np.uint8)
ov_old = T3.overs
def overs(k, SS): a0 = B.start(k); E = V9.timed9(k)[-1][1]; C = [c for c in CARDS if a0 - .01 <= c["a"] < a0 + E]; return [Card(c, a0) for c in C if c["z"] in "0M"] + ov_old(k, SS) + [Card(c, a0) for c in C if c["z"] not in "0M"]      # quotes and their dark side first: dates and names stay bright
T3.overs = overs
# ---------------------------------------------------------------- chapter cards from their real layers, and gold words where the voice is still missing
CC = {k: f for k in B.ORDER for f in (f"{G}Chapter cards v1/CH{['Open', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'End'].index(k):02d}_S00_chapter-card_v1.mov", f"{G}CH{['Open', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'End'].index(k):02d} v1/Overlays/CH{['Open', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'End'].index(k):02d}_S00_chapter-card_v1.mov") if os.path.exists(f)}
class Title:      # the chapter's title layer from .875 s on; it stands until TITLE[k][0], then plays its own fade (from 8.0 s of the layer)
    L = None
    def __init__(s, k, skip=.875): s.a = 0.; r = T3.subprocess.run([B.FF, "-v", "error", "-ss", str(skip), "-i", CC[k], "-vf", f"fps=24,scale={T3.PW}:{T3.PH}:flags=area,format=rgba", "-f", "rawvideo", "-"], capture_output=True).stdout; s.v = np.frombuffer(r, np.uint8).reshape(-1, T3.PH, T3.PW, 4); s.h, s.b = TITLE[k]; s.j = 8.0 - skip
    def put(s, v, t):
        if not 0 <= t < s.b: return v
        u = t if t < s.h else s.j + t - s.h; i = s.v[min(int(u * 24 + 1e-6), len(s.v) - 1)]; al = i[:, :, 3:].astype(np.float32) / 255; return np.clip(v.astype(np.float32) * (1 - al) + i[:, :, 2::-1].astype(np.float32) * al, 0, 255).astype(np.uint8)
ov2 = T3.overs; T3.overs = lambda k, SS: ov2(k, SS) + ([Title(k)] if k in CC else [])
GOLD = {NEW[i] for i in NEW if i not in VOICE}; src = V7.src; a = "np.float32([238, 243, 244])"
s7 = __import__("inspect").getsource(V7.subs7); assert s7.count(a) == 1; s7 = s7.replace(a, "np.float32([118, 198, 255] if L[i][2] in GOLD else [238, 243, 244])"); ns = V7.__dict__; ns["GOLD"] = GOLD; exec(s7, ns); T3.subs7 = ns["subs7"]
assert src.count("if card is not None and t < 3.6") == 1; exec(compile(src.replace("if card is not None and t < 3.6", "if False"), "render for version 9", "exec"), T3.__dict__)
V9.stamp = lambda k: V9.hashlib.md5(json.dumps(["v9 film 2", TITLE.get(k), V7.SUBS_V, V9.timed9(k), [s[:3] for s in segs(k)], [list(o) for o in N.OVER.get(k, [])], round(B.start(k), 2), V9.fresh(k), [(c, round(os.path.getmtime(c["png"].replace("$S/", S)))) for c in CARDS if B.start(k) - .01 <= c["a"] < B.start(k) + V9.timed9(k)[-1][1]]]).encode()).hexdigest()
def spoken_at():
    """[(start, end, words)] of everything that has a voice, in film seconds: one entry for each old line, one for each new line cut out of the old reading"""
    o = []
    for k in B.ORDER:
        for e, a in zip(table(k), V9.news(k)):
            i = e[4]
            if i is None or e[5] <= 0 or i in NEW and i not in VOICE: continue
            t = B.start(k) + a; o.append((t, t + (sum(d - c + .16 for c, d in VOICE[i]) - .16 if i in NEW else LINES[i]["b"] - LINES[i]["a"]), NEW.get(i) or LINES[i]["text"]))
    return o
def voice(src_, out, shift=2.6):
    """every kept old line at its new place, and the new lines whose words the old reading still has"""
    import subprocess; FF = B.FF; sr = 48000; x = np.frombuffer(subprocess.run([FF, "-v", "error", "-i", src_, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32); D = B.start("End") + V9.timed9("End")[-1][1]; o = np.zeros(int(D * sr) + 1, np.float32); n = m = q = 0
    def lay(a, b, t, p0, p1, fi=.02, fo=.09):
        w = x[max(0, int((a - p0 - shift) * sr)):int((b + p1 - shift) * sr)].copy(); c = int(min(fi, max(.006, p0)) * sr) if p0 < .02 else int(fi * sr); w[:c] *= np.linspace(0, 1, c); c = int(max(.012, min(fo, p1)) * sr); w[-c:] *= np.linspace(1, 0, c); z = int((t - p0) * sr); o[z:z + len(w)] += w[:len(o) - z]
    for k in B.ORDER:
        for e, a in zip(table(k), V9.news(k)):
            i = e[4]
            if i is None or e[5] <= 0: continue
            l = LINES[i]; t = B.start(k) + a
            if i in NEW:
                if i not in VOICE: q += 1; continue
                for p, (c, d) in enumerate(VOICE[i]): lay(c, d, t, .03, .05); t += d - c + .16
                m += 1; continue
            g0 = l["a"] - LINES[i - 1]["b"] if i else 9; g1 = LINES[i + 1]["a"] - l["b"] if i + 1 < len(LINES) else 9; lay(l["a"], l["b"], t, min(.14, g0 / 2), min(.24, g1 / 2)); n += 1
    subprocess.run([FF, "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le", out], input=o.tobytes(), check=True); print("voice", out, V9.f(D), n, "old lines,", m, "new lines cut from the old reading,", q, "still without a voice")
if __name__ == "__main__":
    c = ARG[1]
    if c == "plan":
        t = 0
        for k in B.ORDER: d = V9.timed9(k)[-1][1]; print(f"{k:5} from {V9.f(t)} | {V9.f(d)} | pictures {len(segs(k))}"); t += d
        print("film", V9.f(t), "| lines cut", len(W9["cut"]), "| new lines", len(NEW), "| not there yet:", MISS)
    elif c == "put":      # every new picture: when, how long, how much of its clip is used
        for k in B.ORDER:
            for z in segs(k):
                if "v9" in z[2] or z[2] in [p[3] for p in PUT]:
                    m = T3.parse(z[2]); r = ""
                    if m: T3.make(m[0]); L = T3.length(m[0]); e = m[1] + (z[1] - z[0]) * (m[3] or 1); r = f"clip {m[1]:.1f} to {e:.1f} of {L:.1f}" + ("  <-- TOO SHORT" if e > L + .05 else "")
                    t = B.start(k) + z[0]; print(f"{int(t // 60)}:{t % 60:04.1f} {z[1] - z[0]:5.1f} s {k:5} {z[2][:44]:44} {r} | {z[3][:46]}")
    elif c == "lines": [print(f"{int((B.start(k) + a) // 60)}:{(B.start(k) + a) % 60:04.1f} {e[4]:4d} {k:5} {'CUT FROM OLD' if e[4] in VOICE else 'NEW' if e[4] in NEW else ''} {e[2]}") for k in B.ORDER for e, a in zip(table(k), V9.news(k)) if e[4] is not None and e[5] > 0]
    elif c == "part": k = ARG[2]; T3.render(k); open(B.PARTS + f"/{k}.txt", "w").write(V9.stamp(k))
    elif c == "parts":
        [V9.fresh(k) for k in B.ORDER]; todo = [k for k in B.ORDER if not os.path.exists(f"{B.PARTS}/{k}.mp4") or not os.path.exists(f"{B.PARTS}/{k}.txt") or open(f"{B.PARTS}/{k}.txt").read() != V9.stamp(k)]
        with V9.ThreadPoolExecutor(int(os.environ.get("JOBS", "4"))) as ex: bad = [k for k, r in zip(todo, ex.map(lambda k: V9.subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "part", k]).returncode, todo)) if r]
        print("PARTS DONE, built:", todo, "failed:", bad)
    elif c == "voice": voice(ARG[2], ARG[3])
    else: sys.argv = ARG; T3.main()
