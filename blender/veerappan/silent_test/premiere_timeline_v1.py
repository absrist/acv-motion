"""The whole film as a Premiere timeline (PC, 28 Dec 2026): every picture, every layer and every line of the voice is its own clip, at the place it has in the silent film.
  VER=silent_test_v8 (default) says which film; VER=silent_test_v9 with its CUTS=... works too
  python -I premiere_timeline_v1.py plan                          what it uses: finished clips, scenes still rendering, moves over stills
  python -I premiere_timeline_v1.py media                         makes what's missing: a small preview of every scene still rendering (same file name and length as the final one), moves over the 4K stills, held pictures (JOBS=3)
  python -I premiere_timeline_v1.py xml <name> <film-long voice.wav on S:> [film.mp4 on S:]   08 Premiere Pro/Project Files/<name>.xml, <name>_MAC.xml, <name>.srt (subs), <name>_cut-list.csv
  python -I timeline_every_shot_v1.py <name> <film.mp4> <out folder>         every shot once, for small differences (a missing caption, a man too many): run it after every xml
  python -I premiere_timeline_v1.py check <name> <film.mp4> [how many]       reads the XML back, puts random pictures together from its files and compares them with the film (FROM=0 TO=120 = only these seconds)
The opening and Chapter I are in the silent film as joined review cuts; joined_cuts_v1.py takes them apart. even_v1.py takes the small jumps out of the camera moves (EVEN=0 = exactly as version 8 shows them); compare such a timeline with a film made by silent_test_v9.py without cuts.
Tracks: V1 pictures, V2 and up layers (map lines, places, dates, typed letters), the top one the rough film itself (switched off, to compare), A1 the voice, cut line by line. Colours: green = finished, rose = still rendering, blue = move over a still, orange = held picture.
When a scene is finished: Premiere, right click on its clip, Link Media (or Replace Footage) -> the file with the same name in 05 Videos/Graphics/<chapter>. Or write a new XML.
Not tested in Premiere yet: if a sped-up clip starts at the wrong place there, write the XML again with RAWIN=1."""
import os, sys, re, json, math, csv, random, hashlib, subprocess, importlib, urllib.parse, xml.etree.ElementTree as ET
from xml.sax.saxutils import escape as X
from concurrent.futures import ThreadPoolExecutor
A = sys.argv[1:]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + "/checks"]; os.chdir(HERE); VER = os.environ.get("VER", "silent_test_v8"); os.environ["MOD"] = VER; sys.argv = ["x", "none"]; V9F = VER == "film_v9"      # version 9: VER=film_v9 (cards as stills with a dissolve on both sides, the chapter titles in full, no voice yet for the new lines)
if V9F: os.environ["NOPHOTO"] = "1"
import numpy as np, cv2
M = importlib.import_module(VER); import need, functools, joined_cuts_v1 as JC, even_v1 as EV
T3, B, N = M.T3, M.B, M.N; EVEN = os.environ.get("EVEN", "1") != "0"
if VER not in ("silent_test_v9", "film_v9") and EVEN: s0 = T3.segs; T3.segs = functools.lru_cache(None)(lambda k: [tuple(z) for z in EV.apply(T3, N, B, k, s0(k))])      # V9 does it itself
V7 = getattr(M, "V7", None) or M.V8.V7; FF = B.FF; G = N.G; F = os.path.normpath(G + "../..").replace("\\", "/") + "/"; W, H = 1920, 1080; TAG = {"silent_test_v8": "V8", "silent_test_v9": "V9", "film_v9": "V9"}.get(VER, VER)
OUT = F + "05 Videos/Placeholders/"; PH, MV = OUT + "Scenes still rendering/", OUT + f"Timeline {TAG}/Moves over stills/"; PRJ = os.environ.get("PRJ", F + "08 Premiere Pro/Project Files/"); R = F + "10 Exports/Review Drafts/"
FULL = {"C": R + "CH01-FB1_joined_cut_v3.mp4", "O": R + "Veerappan_cold_open_cut_v2.mp4", "roadf": G + "Cold open v1/INTRO_S07_papparapatti_ambulance_road_v2.mp4", **({"slips3": G + "CH08 v1/CH08_A_slips_v2.mp4"} if os.path.exists(G + "CH08 v1/CH08_A_slips_v2.mp4") else {})}
K4 = {"VI37": "CH06 v1/CH06_S37_magazines_4K_v1", "VIII18": "CH08 v1/CH08_S18_tied-file_4K_v1", "book": "CH08 v1/CH08_S23_one-book_4K_v1", "five1": "CH08 v1/CH08_S21_5-men_at-gunpoint_4K_v2", "five0": "CH08 v1/CH08_S21_5-men_by-choice_4K_v2", "river7": "CH10 v1/CH10_S07_river-dusk-wide_4K_v1", "river9": "CH10 v1/CH10_S09_river-dusk-close_4K_v1",
      **{f"torch{i}": f"CH11 v1/CH11_S12_until-six_{i}_4K_v1" for i in (4, 5, 6)}, **{f"ways{i}": f"CH11 v1/CH11_S13_three-ways_L{i}_4K_v1" for i in (1, 2, 3)}, **{f"wall{i}": f"CH11 v1/CH11_S17_black-wall_L{i}_4K_v1" for i in (0, 1)}, "cloth": "ENDING v1/ENDING_S05_earth-in-a-cloth_4K_v2", "cloth0": "ENDING v1/ENDING_S06b_cloth-empty_4K_v2", **{f"chair{i}": f"ENDING v1/ENDING_S08_empty-chair_L{i}_4K_v1" for i in range(5)},
      "slips1": "CH08 v1/CH08_S24_slips-1_4K_v1", "slips2": "CH08 v1/CH08_S24_slips-2_4K_v1", "slips3": "CH08 v1/CH08_S25_slips-3_4K_v1", "list0": "CH08 v1/CH08_S32_list-first_4K_v1", "list2": "CH08 v1/CH08_S32_list-names_4K_v1", "stk0": "CH12 v1/CH12_S13_stacks-wide_6K_v1", "boulders": "CH04 v1/CH04_S06_boulders_4K_v1", "judge": "CH08 v1/CH08_S10_empty-courtroom_4K_v1"}
PART = {"temple": ("CH05 v1/CH05_S14_temple_crop-8K_v1", .25, .36, .75, .90), "pressend": ("CH12 v1/CH12_S10_press-end_crop_v1", .32, .18, .72, .58)}      # a fine part of the picture (left, top, right, bottom), for a slow push that ends close
LAST = {"hillsend": "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/renders/from_mac/CH10_S02_hills-at-night_v1_frames/f_0360.png"}      # the last picture of a finished scene, held
AS = {"M:JUDGE@": "S:judge="}      # rough moving pictures whose final is a still
# ---- what lies over the picture and isn't a film clip of its own (28 Dec, evening: they were missing or went too early)
ST = OUT + f"Timeline {TAG}/Captions that stand longer/"      # typed words and dates that stand longer than their file: the same file, its last picture held to the end of the shot
TYPED = {"THE POLICE CHIEF": "CH12_S08_police-chief_gang-fired-first_typed", "THE OFFICER IN THE VAN": "CH12_S08_officer_grenade-came-first_typed", "The gang fired first.": "", "The grenade came first.": ""}      # words the silent film writes itself -> their finished layer ("" = it's in the other one)
TITLE = {"II": 3.04, "III": 3.21, "IV": 3.75, "V": 4.04, "VI": 4.0, "VII": 3.79, "VIII": 3.62, "IX": 3.75, "X": 4.75, "XI": 3.83, "XII": 3.96}      # the finished chapter titles: second of the last letter; they stand until 8.17 and are gone at 9.12. Chapter I's title is on the cassette itself
FLASH = {("III", "19 May 1992"): (2, "in", 1, "2000 to 1992"), ("III", "But this is August"): (2, "back", 1, "to August 2000"), ("IV", "August 1992."): (3, "in", 1, "2000 to 1992"), ("IV", "8 months later"): (3, "back", 2, "1999 to 2000"), ("V", "Gopinatham."): (4, "in", 1, "2000 to 1991"), ("V", "Same man."): (4, "back", 1, "1991 to 2000"), ("VI", "1993."): (5, "in", 1, "2000 to 1993"), ("VI", "Now he's got men"): (5, "back", 2, "1998 to 2000"),
         ("IX", "Once. In 1986."): (6, "in", 1, "2002 to 1986"), ("IX", "At 2 in the morning"): (6, "back", 1, "1986 to 2002"), ("X", "1989."): (7, "in", 2, "2004 to 1989"), ("X", "2004. Coimbatore."): (7, "back", 2, "2000 to 2004")}      # where the film winds back or forward: a marker, the switch itself is made in the edit
def title(k): n = "CH%02d" % B.ORDER.index(k) if k in TITLE else ""; q = [f for f in (G + f"Chapter cards v1/{n}_S00_chapter-card_v1.mov", G + f"{n} v1/Overlays/{n}_S00_chapter-card_v1.mov") if n and os.path.exists(f)]; return q[0] if q else None
def lit(f):
    """does something still stand in the layer's last picture? (some fade out by themselves)"""
    o = subprocess.run([FF, "-v", "error", "-ss", f"{max(0, frames(f)[0] - 1.4) / 24:.4f}", "-i", f, "-frames:v", "1", "-vf", "scale=480:270,format=rgba", "-f", "rawvideo", "-"], capture_output=True).stdout; a = np.frombuffer(o, np.uint8).reshape(-1, 4).astype(np.float32) if len(o) == 480 * 270 * 4 else np.zeros((1, 4)); return float((a[:, :3].max(1) * a[:, 3]).mean()) / 255 > .06
CUT = JC.table(G, F); live = need.live; _n = {}; FASTER = ("CH10_S05_slate", "CH11_S06_bus-stop"); LEN = {e["name"]: e["frames"] for e in need.L}
TAIL = {"LAMP"}      # the film's last picture runs on after the last word, as long as its clip is
def frames(f):
    if f[-4:] == ".png" and "/Cards v1/" in f: return 10 ** 7, W, H      # a card: a still, as long as it's needed
    if f not in _n: v = cv2.VideoCapture(f); _n[f] = (int(v.get(7)), int(v.get(3)), int(v.get(4))); v.release()
    return _n[f]
def typed(n):                      # a typed page, card or layer: its finished file on S:
    c = n.split("_")[0] + " v1/"; c = "ENDING v1/" if n.startswith("ENDING") else c
    for d in ("Overlays/", "Full graphics/", "Pages/", ""):
        for e in ("_v1.mov", "_v1.mp4"):
            if os.path.exists(G + c + d + n + e): return G + c + d + n + e
    return None
def source(n):
    """film code -> (kind, plate, [layers], factor its length changes by)"""
    if n in V7.EVEN and n in V7.FIN: f = V7.FIN[n][0]; return "final", f, V7.FIN[n][1:], frames(f)[0] / V7.EVEN[n]      # a final that is evenly slower than its preview
    L = [str(x) for x in N.MOV[n]]; f = FULL.get(n) or L[0]
    if V9F and f in M.WAIT: return "waits", PH + "/".join(M.WAIT[f]) + ".mp4", L[1:], 1.
    if f.startswith(F) and "preview" not in os.path.basename(f): return "final", f, [x for x in L[1:]], 1.
    if "/typed-04-12/out/" in f:
        q = typed(os.path.basename(f)[:-4]); assert q, f; return "final", q, L[1:], 1.
    b = need.scene(n) or V7.MAP.get(n); e = live.get(b); w = frames(T3.wc(n))[0]
    if not e and f.startswith(F): return "final", f, L[1:], 1.
    if e: return "waits", PH + e["folder"] + "/" + e["name"] + ".mp4", [x for x in L[1:]], e["frames"] / w if b in FASTER else 1.      # the others are only cut shorter at the end
    return "waits", PH + "Others/" + n + ".mp4", L[1:], 1.
def part(c):
    """a slide that stays inside the fine part of its picture: (file, the slide counted in that part), else None"""
    m = T3.SLD.match(c); q = PART.get(m[1]) if m else None
    if not q or not os.path.exists(G + q[0] + ".png"): return None
    k = [float(m[i]) for i in range(2, 8)]; x0, y0, x1, y1 = q[1:]
    if any(cx - w / 2 < x0 - .001 or cx + w / 2 > x1 + .001 or cy - w / 2 < y0 - .001 or cy + w / 2 > y1 + .001 for cx, cy, w in (k[:3], k[3:])): return None
    return G + q[0] + ".png", [(k[0] - x0) / (x1 - x0), (k[1] - y0) / (y1 - y0), k[2] / (x1 - x0), (k[3] - x0) / (x1 - x0), (k[4] - y0) / (y1 - y0), k[5] / (x1 - x0)]
def still(n): f = LAST.get(n) or G + K4.get(n, "-") + ".png"; return f if os.path.exists(f) else (N.STILL.get(n) or T3.X.STILL[n])
def joined(P, O):
    """pieces of 1 clip that simply go on become 1 clip with 1 speed (its first and last picture stay); a piece under 0.7 s joins the clip of the same file beside it. Typed pages keep their own speeds. The layers follow their picture"""
    o, old = [], []; page = re.compile("_page_|_black_|slips|_list_|_news_")
    for r in sorted(P, key=lambda r: r[2]):
        b = list(r); a = o[-1] if o else None
        if a and a[4] == b[4] and a[0] == b[0] and a[3] == b[2] and not b[4].startswith(MV):
            n, m = a[3] - a[2], b[3] - b[2]; j = b[5] - a[5] - n / 24 * a[6]; few = min(n, m) < 17; e = b[5] + m / 24 * b[6]
            if few and abs(j) < .15 or abs(j) < .09 and (abs(a[6] - b[6]) < .02 * a[6] or max(a[6], b[6]) < 1.3 * min(a[6], b[6]) and not page.search(os.path.basename(b[4]))): a[6] = (e - a[5]) / ((n + m) / 24); a[3] = b[3]; a[8] = a[8] or b[8]; old.append((r, a)); continue
            if few and m <= n and a[5] + (n + m) / 24 * a[6] <= frames(b[4])[0] / 24 + .02: a[3] = b[3]; old.append((r, a)); continue
        o.append(b); old.append((r, b))
    L = []
    for r in O:
        q = next(((x, y) for x, y in old if x[2] <= r[2] < x[3] and abs(x[6] - r[6]) < 1e-9), None); r = list(r)
        if q: x, y = q; f = r[2]; r[5] = max(0, r[5] - x[5] - (f - x[2]) / 24 * x[6] + y[5] + (f - y[2]) / 24 * y[6]); r[6] = y[6]; r[3] = min(r[3], f + max(1, int((frames(r[4])[0] / 24 - r[5]) / r[6] * 24 + 1e-6)))
        L.append(r)
    l = []
    for r in sorted(L, key=lambda r: (r[4], r[2])):
        a = l[-1] if l else None
        if a and a[4] == r[4] and a[0] == r[0] and a[3] == r[2] and abs(a[6] - r[6]) < .02 * a[6] and abs(r[5] - a[5] - (a[3] - a[2]) / 24 * a[6]) < .12: a[3] = r[3]; continue
        l.append(r)
    return [tuple(r) for r in o], [tuple(r) for r in l]
def collect():
    """every picture and every layer: (track kind, chapter, shot, first frame, end frame, file, first source second, speed, colour, words, code)"""
    P, O, MK, do = [], [], [], {}
    for k in B.ORDER:
        t0 = B.start(k); S = T3.segs(k); prev = None; fr = lambda t: math.ceil((t0 + t) * 24 - 1e-6); nm = " ".join(x for x in B.NAME[k] if x) or k; MK.append((fr(0), nm, "chapter")); ch = "ENDING" if k == "End" else "OPEN" if k == "Open" else "CH%02d" % B.ORDER.index(k)
        for i, (a, b, p, l, nr) in enumerate(S):
            p = next((v for q, v in AS.items() if p.startswith(q)), p); m = T3.parse(p); b = a + frames(T3.wc(m[0]))[0] / 24 if m and m[0] in TAIL and i == len(S) - 1 else b; f0, f1 = fr(a), fr(b); c = p.rstrip("^"); base = f"{ch}_S{nr or i + 1:02}" if isinstance(nr or i, int) else f"{ch}_S{nr}"
            if c == "K": prev = None; continue
            if m and m[0] in EV.OWN:      # a shot put together by even_v1.py: its single plates and layers
                prev = None; L = b - a
                for w, x, u0, u1, s, v, j in EV.OWN[m[0]]:
                    x0 = f0 + round(u0 * 24); x1 = f1 if u1 > L - .06 else min(f1, f0 + round(u1 * 24)); x1 = min(x1, x0 + int((frames(x)[0] / 24 - s) / v * 24 + 1e-6)) if w == "L" else x1
                    if x1 > x0: (P if w == "P" else O).append((k, nr, x0, x1, x, s, v, "Forest" if w == "P" else "Lavender", l, c if w == "P" else j))
            elif m:      # its layers run on to the end of the shot; standing() holds or shortens them afterwards
                q = T3.Mov(p, b - a, prev); prev = q; kind, f, L, r = source(m[0]); n = f1 - f0; run = n if q.a + n / 24 * q.sp <= q.D + .3 else max(0, min(n, int((q.D - q.a) / q.sp * 24)))
                if kind == "waits": do[f] = ("wait", m[0], r)
                if m[0] in CUT:      # a joined review cut: its single plates and layers
                    for w, x0, x1, x, s, shot, j in JC.pieces(CUT, m[0], q.a, q.sp, f0, run, frames):
                        if w == "P" and x[-4:] == ".png": h = f"{MV}{ch}_{shot}_{os.path.basename(x)[:-4]}_{x0 - f0}.mp4"; do[h] = ("move", "F:" + x, (x1 - x0) / 24, 0); x, s = h, 1.
                        (P if w == "P" else O).append((k, shot, x0, x1, x, s, 1. if x.startswith(MV) else q.sp, ("Cerulean" if x.startswith(MV) else "Forest") if w == "P" else "Lavender", l, c if w == "P" else j))
                    L = []
                elif run: P.append((k, nr, f0, f0 + run, f, q.a * r, q.sp * r, "Forest" if kind == "final" else "Rose", l, c))
                if n - run > 1: h = f"{MV}{base}_{m[0]}_hold-{int(q.D * 24)}.mp4"; do[h] = ("hold", m[0], q.D, n - run); P.append((k, nr, f0 + run, f1, h, 1., 1., "Mango", l, c))
                for j, x in enumerate(L): run and O.append((k, nr, f0, f0 + run, x, q.a, q.sp, "Lavender", l, j))
            else: prev = None; n = re.split(r"[~^=]", c[2:])[0]; h = f"{MV}{base}_{re.sub('[^A-Za-z0-9]', '', n)}_move.mp4"; h = h if h not in do else h[:-4] + f"_{i + 1}.mp4"; do[h] = ("move", c, b - a, i); P.append((k, nr, f0, f1, h, 1., 1., "Cerulean", l, c))
        T = [x for x in B.timed(k) if x[2]]; c = title(k)
        if V9F and c: h, g = M.TITLE[k]; n = round(h * 24); O += [(k, None, fr(0), fr(0) + n, c, .875, 1., "Lavender", "chapter title", 8), (k, None, fr(0) + n, fr(0) + n + 27, c, 8.0, 1., "Lavender", "chapter title", 8)]; c = None
        if k == "VI" and c: MK.append((fr(0), "TITLE GOES HERE: VI, THE MOUSTACHE", "About 6 s of black in front of this line, with " + os.path.basename(c) + ". The chapter opens on a name card in the middle of the picture, so the title can't lie over it"))
        elif c:      # the chapter's title: from the second its number comes. In a short first shot it stands 1.6 s after its last letter and then fades: 2 pieces of the same file, the cut between them can't be seen
            z = S[0][1] - S[0][0]; u = TITLE[k] + 1.6
            if z >= 8: O.append((k, None, fr(0), fr(0) + 197, c, .9, 1., "Lavender", "chapter title", 8))
            else: n = round((u - .9) * 24); O += [(k, None, fr(0), fr(0) + n, c, .9, 1., "Lavender", "chapter title", 8), (k, None, fr(0) + n, fr(0) + n + 26, c, 8.08, 1., "Lavender", "chapter title", 8)]
        for (k2, l), (no, d, v, y) in FLASH.items():
            if k2 != k or V9F and l == "19 May 1992": continue      # there the picture itself winds back
            a = next((x[0] for x in T if x[2].startswith(l)), None)
            if a is None: continue      # the line is cut
            f = f"SWITCH_FB{no}_{d}_counter_v{v}.mov"; assert os.path.exists(G + "Flashback switch/Flashback 2 to 7/" + f), f; MK.append((fr(a), ("FLASHBACK, the film winds back: " if d == "in" else "FLASHBACK ends, the film winds forward: ") + y, f"{f} + SWITCH_tape-lines_{'rewind-short' if d == 'in' else 'forward'}_v1.mov + its sound, in Graphics/Flashback switch (README.md)"))
        for l, off, dur, w in N.OVER.get(k, []):
            a = next(x[0] for x in T if x[2].startswith(l)); e = next(z[1] for z in S if z[0] - .01 <= a < z[1] - .01); s = a + off; z = min(e, s + dur) if dur and w[:2] != "Y:" else s + dur if dur else e
            if w[:2] == "Y:":
                y = w[2:].split("|")[0]; f = typed(TYPED[y]) if TYPED.get(y) else None
                if f: O.append((k, None, fr(s), fr(z), f, 0., 1., "Lavender", l, 9))
                elif y not in TYPED: MK.append((fr(s), "TYPE: " + y, w[2:]))
                continue
            n, _, sp = w[2:].partition("*"); sp = float(sp or 1); f = T3.lay(n) if w[:2] == "D:" else typed(n)
            if not f or not os.path.exists(f): print("LAYER MISSING", k, w); continue
            O.append((k, None, fr(s), fr(z), f, 0., sp, "Lavender", l, 9)) if fr(z) > fr(s) else None
        for a, b, x, _ in B.timed(k):
            if not x and b - a > 2.5: MK.append((fr(a), f"silence {b - a:.0f} s", ""))
    O = standing(O, do); P, O = joined(P, O)
    if V9F:
        import importlib.util as iu; q = iu.spec_from_file_location("cards_v9", HERE + "/../cards_v9/cards_v9.py"); a_ = sys.argv; sys.path.insert(0, HERE + "/../cards_v9"); CV = iu.module_from_spec(q); q.loader.exec_module(CV); sys.argv = a_
        for c in M.CARDS: O.append((M.where()[c["i"]][0], None, math.ceil(c["a"] * 24 - 1e-6), math.ceil(c["b"] * 24 - 1e-6), CV.file(c), 0., 1., {"T": "Tan", "B": "Teal", "R": "Brown"}.get(c["z"], "Yellow"), "card: " + c["name"], 20 + "0MBTR".index(c["z"]))); c["blur"] and MK.append((math.ceil(c["a"] * 24), "BLUR under the quote", f"The picture below {c['name']} goes out of focus while the quote stands (Gaussian Blur, about 30)"))
    if V9F:      # what is only a stand-in
        last = None
        for r in sorted(P, key=lambda r: r[2]):
            w = str(r[9]) if len(r) > 9 else ""; n = next((t for q, t in (("v9dinakar", "TEST COVER: C. Dinakar's book|A shop picture of the cover. Before publishing: your own photo or scan of the book you bought"), ("v9kvk", "TEST COVER: K. Vijay Kumar's book|A shop picture of the cover. Before publishing: your own photo or scan of the book you bought"), ("v9saga", "TEST COVER: P. Sivasubramaniam's book|A shop picture of the cover. Before publishing: your own photo or scan of the book you bought"), ("BOARD", "HIS REAL PHOTO GOES HERE|The drawn photo stays until the bought one is in the scene"), ("NEG", "HIS REAL PHOTO GOES HERE|The drawn negative stays until the bought photo is in the scene")) if q in w), None)
            if n and n != last: MK.append((r[2], *n.split("|")))
            last = n
    return P, O, sorted(MK), do
def standing(O, do):
    """a caption that is needed longer than its file: a longer file with the last picture held (only if something still stands in it), else it ends with its file"""
    mx, long = {}, {}; [mx.__setitem__(r[4], max(mx.get(r[4], 0), r[5] + (r[3] - r[2]) / 24 * r[6])) for r in O if r[8] != "chapter title"]
    for x, t in mx.items():
        if t > frames(x)[0] / 24 + .1 and lit(x): h = ST + os.path.basename(x)[:-4] + "_stands.mov"; long[x] = h; do[h] = ("stand", x, math.ceil(t + 2)); _n[h] = (math.ceil(t + 2) * 24, W, H)
    o = []
    for r in O: r = list(r); r[4] = long.get(r[4], r[4]); r[3] = min(r[3], r[2] + int((frames(r[4])[0] / 24 - r[5]) / r[6] * 24 + 1e-6)); r[3] > r[2] and o.append(tuple(r))
    return o
def pipe(o, fps=24): os.makedirs(os.path.dirname(o), exist_ok=True); return subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-threads", "3", "-movflags", "+faststart", o + ".tmp.mp4"], stdin=subprocess.PIPE)
def slide(im, k, u):               # the same path as the silent film's Slide, in full size
    r = .16; u = u * u / (2 * r * (1 - r)) if u < r else (u - r / 2) / (1 - r) if u < 1 - r else 1 - (1 - u) ** 2 / (2 * r * (1 - r)); a, b = k[:3], k[3:]; w = a[2] * (b[2] / a[2]) ** u; h, w_ = im.shape[:2]; cx, cy = [a[i] + (b[i] - a[i]) * u for i in (0, 1)]; z = W / (w * w_); hh = H / (z * h)
    cx = min(max(cx, w / 2), 1 - w / 2); cy = min(max(cy, hh / 2), 1 - hh / 2) if hh < 1 else .5; return cv2.warpAffine(im, np.float32([[z, 0, W / 2 - cx * w_ * z], [0, z, H / 2 - cy * h * z]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def make(o, d):
    if d[0] == "stand":
        j = o + ".txt"; st = json.dumps(d)
        if os.path.exists(o) and os.path.exists(j) and open(j).read() == st and os.path.getmtime(o) > os.path.getmtime(d[1]): return None
        os.makedirs(os.path.dirname(o), exist_ok=True); r = subprocess.run([FF, "-v", "error", "-y", "-i", d[1], "-vf", "tpad=stop_mode=clone:stop=-1", "-frames:v", str(d[2] * 24), "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-alpha_bits", "8", "-qscale:v", "9", "-vendor", "apl0", "-threads", "4", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", o + ".tmp.mov"], capture_output=True, text=True); assert not r.returncode, r.stderr[:300]
        os.replace(o + ".tmp.mov", o); open(j, "w").write(st); _n.pop(o, None); return o
    big = source(d[1]) if d[0] == "hold" and d[1] not in CUT else None; big = big[1] if big and big[0] == "final" and not big[2] and abs(frames(big[1])[0] - frames(T3.wc(d[1]))[0]) < 2 else None      # a held picture comes from the finished file, in full size
    st = hashlib.md5(json.dumps([d, big or "2" if d[0] == "wait" or big else "1"] + ([os.path.basename(part(d[1])[0])] if d[0] == "move" and part(d[1]) else [])).encode()).hexdigest(); src = big or T3.wc(d[1]) if d[0] != "move" else None
    if d[0] == "move": n = re.split(r"[~^=]", d[1][2:])[0]; fine = part(d[1]); src = d[1][2:] if d[1][:2] == "F:" else fine[0] if fine else still(n) if d[1][:2] == "S:" else None
    j = o + ".txt"; tm = os.path.getmtime(src) if src else 0
    if os.path.exists(o) and os.path.exists(j) and open(j).read() == st and os.path.getmtime(o) > tm: return None
    if d[0] == "wait":
        os.makedirs(os.path.dirname(o), exist_ok=True); r = subprocess.run([FF, "-v", "error", "-y", "-i", src, "-vf", f"setpts={d[2]:.6f}*PTS,fps=24,scale={W}:{H}:flags=lanczos,format=yuv420p", "-frames:v", str(round(frames(src)[0] * d[2])), "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-threads", "3", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", o + ".tmp.mp4"], capture_output=True, text=True); assert not r.returncode, r.stderr[:300]
    elif d[0] == "hold":
        v = cv2.VideoCapture(src); v.set(1, int(d[2] * 24 + .5)); ok, im = v.read(); assert ok, (o, d); im = im if big else cv2.resize(im[:B.PH, :B.PW], (W, H), interpolation=cv2.INTER_CUBIC); p = pipe(o)
        for i in range(-24, d[3] + 24): z = 1 + min(.05, .0045 * max(0, i) / 24); p.stdin.write(cv2.warpAffine(im, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H), flags=cv2.INTER_CUBIC).tobytes())
        p.stdin.close(); assert p.wait() == 0
    else:
        c, L, odd = d[1], d[2], d[3] % 2; m = T3.SLD.match(c); p = pipe(o)
        if m: im = cv2.imdecode(np.fromfile(src, np.uint8), 1); k = fine[1] if fine else [float(m[i]) for i in range(2, 8)]; q = min(1, 2 * W / min(k[2], k[5]) / im.shape[1]); im = cv2.resize(im, None, fx=q, fy=q, interpolation=cv2.INTER_AREA) if q < 1 else im
        else: im = cv2.imdecode(np.fromfile(src, np.uint8), 1) if src else None; B.grab(c.rstrip("=")) if im is None else None; im = cv2.imread(B.key(c.rstrip("="))) if im is None else im; im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA if im.shape[1] > W else cv2.INTER_CUBIC); amt = 0 if c[-1] == "=" or c[:2] == "F:" else min(.05, .0045 * L)
        for i in range(-24, round(L * 24) + 24):
            u = min(max(i / 24 / max(L, .1), 0), 1)
            if m: f = slide(im, k, u)
            else: z = 1 + amt * (1 - u if odd else u); f = cv2.warpAffine(im, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H), flags=cv2.INTER_CUBIC)
            p.stdin.write(f.tobytes())
        p.stdin.close(); assert p.wait() == 0
    os.replace(o + ".tmp.mp4", o); open(j, "w").write(st); _n.pop(o, None); return o
def tc(n): return "%d:%02d:%02d" % (n // 86400, n // 1440 % 60, n // 24 % 60)
def voice_lines():
    """[(first frame, end frame, words)] of every spoken line on the film"""
    if V9F: o = [[math.floor((a - .13) * 24), math.ceil((b + .22) * 24), t] for a, b, t in M.spoken_at()]; [a.__setitem__(1, min(a[1], b[0])) for a, b in zip(o, o[1:])]; return o
    L = getattr(M, "LINES"); LP = [(k, a) for k in B.ORDER for a, b, t, s in B.timed(k) if t]; keep = getattr(M, "KEPT", None) or range(len(L)); o = []
    for (k, a), i in zip(LP, keep):
        l = L[i]; s = B.start(k) + a; o.append([math.floor((s - .13) * 24), math.ceil((s + l["b"] - l["a"] - getattr(M, "SKIP", {}).get(i, 0) + .22) * 24), l["text"]])
    for a, b in zip(o, o[1:]): a[1] = min(a[1], b[0])
    return o
RAWIN = os.environ.get("RAWIN") == "1"      # in and out of a sped clip counted in the file's own pictures. Normal: counted after the speed change (Apple's xmeml pages: a speed change alters the clip item's duration; media positions stand in other fields)
def write(name, wav, film=None):
    P, O, MK, do = collect(); miss = [f for f in do if not os.path.exists(f)]; assert not miss, ("run media first", len(miss), miss[:3]); files = {}; END = round((B.start("End") + B.timed("End")[-1][1]) * 24); ENDV = max(END, max(r[3] for r in P)); RT = "<rate><timebase>24</timebase><ntsc>FALSE</ntsc></rate>"; c_ = [0]
    url = lambda p: "file://localhost/" + urllib.parse.quote(p, safe="/:")
    def fel(f):
        if f in files: return f'<file id="{files[f]}"/>'
        i = files[f] = f"file-{len(files) + 1}"; h = f'<file id="{i}"><name>{X(os.path.basename(f))}</name><pathurl>{X(url(f))}</pathurl>{RT}'
        if f[-4:] == ".wav": return h + f"<duration>{END}</duration><media><audio><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics><channelcount>1</channelcount></audio></media></file>"
        n, w, q = frames(f); return h + f"<duration>{n}</duration><media><video><samplecharacteristics>{RT}<width>{w}</width><height>{q}</height><pixelaspectratio>square</pixelaspectratio></samplecharacteristics></video></media></file>"
    par = lambda i, v, lo=None, hi=None: f'<parameter authoringApp="PremierePro"><parameterid>{i}</parameterid><name>{i}</name>' + (f"<valuemin>{lo}</valuemin><valuemax>{hi}</valuemax>" if hi is not None else "") + f"<value>{v}</value></parameter>"
    PLAIN = os.environ.get("DISSOLVE") == "0"
    def fade(a, b, al): return f'<transitionitem><start>{a}</start><end>{b}</end><alignment>{al}</alignment><cutPointTicks>0</cutPointTicks>{RT}<effect><name>Cross Dissolve</name><effectid>Cross Dissolve</effectid><effectcategory>Dissolve</effectcategory><effecttype>transition</effecttype><mediatype>video</mediatype><wipecode>0</wipecode><wipeaccuracy>100</wipeaccuracy><startratio>0</startratio><endratio>1</endratio><reverse>FALSE</reverse></effect></transitionitem>'
    def still_(r):      # a card: a still picture with its dissolves
        k, nr, f0, f1, f, a, sp, col, l = r[:9]; c_[0] += 1; n = f1 - f0; x = 86400; h = f'<clipitem id="ci-{c_[0]}"><name>{X(os.path.basename(f))}</name><enabled>TRUE</enabled><duration>1036800</duration>{RT}<start>{f0 if PLAIN else -1}</start><end>{f1 if PLAIN else -1}</end><in>{x}</in><out>{x + n}</out><alphatype>straight</alphatype>{fel(f)}<labels><label2>{col}</label2></labels><comments><mastercomment1>{X((str(k) + " | " + l)[:120])}</mastercomment1></comments></clipitem>'
        return h if PLAIN else fade(f0, f0 + 11, "start-black") + h + fade(f1 - 8, f1, "end-black")
    def clip(r):
        if r[4][-4:] == ".png": return still_(r)
        k, nr, f0, f1, f, a, sp, col, l = r[:9]; c_[0] += 1; n = frames(f)[0]; one = abs(sp - 1) < .004; s_ = 1 if one else min(sp, (n - a * 24) / (f1 - f0 + .5)) if sp > .2 else sp; i0 = int(a * 24 + 1e-6) if one else round(a * 24 / s_); d = int(n / s_)
        if i0 + f1 - f0 > d: i0 = max(0, d - (f1 - f0))
        i1 = i0 + f1 - f0
        if RAWIN and not one: i0, i1, d = round(i0 * s_), round(i1 * s_), n
        flt = "" if one else "<filter><effect><name>Time Remap</name><effectid>timeremap</effectid><effectcategory>motion</effectcategory><effecttype>motion</effecttype><mediatype>video</mediatype>" + par("variablespeed", 0, 0, 1) + par("speed", round(s_ * 100, 3), -100000, 100000) + par("reverse", "FALSE") + par("frameblending", "FALSE") + "</effect></filter>"
        return f'<clipitem id="ci-{c_[0]}"><name>{X(os.path.basename(f))}</name><enabled>TRUE</enabled><duration>{d}</duration>{RT}<start>{f0}</start><end>{f1}</end><in>{i0}</in><out>{i1}</out>{fel(f)}{flt}<labels><label2>{col}</label2></labels><comments><mastercomment1>{X((str(k) + " " + str(nr or "") + " | " + l)[:120])}</mastercomment1></comments></clipitem>'
    tr = [[]]; ends = [0]
    for r in sorted(P, key=lambda r: r[2]): tr[0].append(clip(r))
    lay_ = [[r for r in O if r[9] in g] for g in ((0, 1, 2, 3, 4, 5, 6, 7), (20,), (21,), (9, 23), (22,), (24,), (8,))] if V9F else [O]      # version 9, from below: map lines, dark sides, quotes and numbers, dates and typed words, names and places, source numbers, chapter titles
    for g in lay_:
        z = len(tr)
        for r in sorted(g, key=lambda r: (r[2], r[9])):
            j = next((j for j in range(z, len(tr)) if ends[j] <= r[2]), None)
            if j is None: tr.append([]); ends.append(0); j = len(tr) - 1
            tr[j].append(clip(r)); ends[j] = r[3]
    if film: tr.append([f'<clipitem id="ref-1"><name>{X(os.path.basename(film))}</name><enabled>FALSE</enabled><duration>{frames(film)[0]}</duration>{RT}<start>0</start><end>{min(END, frames(film)[0])}</end><in>0</in><out>{min(END, frames(film)[0])}</out>{fel(film)}<filter><effect><name>Basic Motion</name><effectid>basic</effectid><effectcategory>motion</effectcategory><effecttype>motion</effecttype><mediatype>video</mediatype>{par("scale", round(100 * W / frames(film)[1], 2), 0, 1000)}</effect></filter><labels><label2>Violet</label2></labels><comments><mastercomment1>The rough film, switched off. Switch it on (Shift+E) to compare.</mastercomment1></comments></clipitem>'])
    au = [f'<clipitem id="vo-{i + 1}"><name>{X(t[:60])}</name><enabled>TRUE</enabled><duration>{END}</duration>{RT}<start>{max(0, a)}</start><end>{min(b, END)}</end><in>{max(0, a)}</in><out>{min(b, END)}</out>{fel(wav)}<sourcetrack><mediatype>audio</mediatype><trackindex>1</trackindex></sourcetrack></clipitem>' for i, (a, b, t) in enumerate(voice_lines())]
    mk = "".join(f"<marker><name>{X(n)}</name><comment>{X(c)}</comment><in>{f}</in><out>-1</out></marker>" for f, n, c in MK)
    x = f'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n<xmeml version="4"><project><name>{X(name)}</name><children><sequence id="seq-1"><name>{X(name)}</name><duration>{ENDV}</duration>{RT}<timecode>{RT}<string>00:00:00:00</string><frame>0</frame><displayformat>NDF</displayformat></timecode><media><video><format><samplecharacteristics>{RT}<width>{W}</width><height>{H}</height><pixelaspectratio>square</pixelaspectratio><fielddominance>none</fielddominance></samplecharacteristics></format>' + "".join("<track>" + "".join(t) + "</track>" for t in tr) + "</video><audio><numOutputChannels>2</numOutputChannels><format><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics></format><track>" + "".join(au) + "</track></audio></media>" + mk + "</sequence></children></project></xmeml>\n"
    ET.fromstring(x.split("<!DOCTYPE xmeml>\n")[1]); os.makedirs(PRJ, exist_ok=True)
    for e, t in ((".xml", x), ("_MAC.xml", x.replace("file://localhost/S:/ACViO/", "file://localhost/Users/abhishek/ACViO/"))): assert not os.path.exists(PRJ + name + e) or os.environ.get("AGAIN"), "exists: " + name + e; open(PRJ + name + e, "w", encoding="utf8", newline="\n").write(t)
    ts = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t // 60 % 60, t % 60, round(t % 1 * 1000) % 1000); q = [(B.start(k) + a, B.start(k) + b, w) for k in B.ORDER for a, b, w in V7.subtimes(k)]; open(PRJ + name + ".srt", "w", encoding="utf8", newline="\n").write("".join(f"{i + 1}\n{ts(a)} --> {ts(b - .04)}\n{w}\n\n" for i, (a, b, w) in enumerate(q)))
    with open(PRJ + name + "_cut-list.csv", "w", encoding="utf-8-sig", newline="") as h:
        c = csv.writer(h); c.writerow(["from", "seconds", "chapter", "shot", "state", "speed", "file", "first words"]); [c.writerow([tc(r[2]), f"{(r[3] - r[2]) / 24:.1f}", B.NAME[r[0]][0] or r[0], r[1] or "", {"Forest": "finished", "Rose": "still rendering", "Cerulean": "move over a still", "Mango": "held picture"}[r[7]], f"{r[6]:.2f}", os.path.basename(r[4]), r[8][:80]]) for r in sorted(P, key=lambda r: r[2])]
    print(name, "| pictures", len(P), "layers", len(O), "on", len(tr) - 1, "tracks | lines", len(au), "| markers", len(MK), "| files", len(files), "| length", tc(END))
def check(name, film, n=60):
    """puts single pictures together from the XML's own files and compares them with the film"""
    t = ET.parse(PRJ + name + ".xml").getroot(); seq = t.find(".//sequence"); fl = {}; TR = []
    for f in t.iter("file"):
        if f.find("pathurl") is not None: fl[f.get("id")] = urllib.parse.unquote(f.find("pathurl").text).replace("file://localhost/", "")
    gone = [p for p in fl.values() if not os.path.exists(p)]; print("files", len(fl), "missing", gone)
    for tr in seq.find("media/video").findall("track"):
        if tr.find("clipitem/enabled").text == "FALSE": continue
        L = []
        for c in tr.findall("clipitem"): sp = c.find("filter/effect/parameter[parameterid='speed']/value"); L.append((int(c.find("start").text), int(c.find("end").text), int(c.find("in").text), float(sp.text) / 100 if sp is not None else 1., fl[c.find("file").get("id")], c.find("labels/label2").text))
        assert all(a[1] <= b[0] for a, b in zip(L, L[1:])), "overlap"; TR.append(L)
    random.seed(int(os.environ.get("SEED", "1"))); vf = cv2.VideoCapture(film); END = min(int(seq.find("duration").text), int(vf.get(7))); cut = {b for L in TR for a, b, *_ in L} | {a for L in TR for a, *_ in L}; Q = sorted(random.sample([i for i in range(max(24, int(float(os.environ.get("FROM", "0")) * 24)), min(END - 24, int(float(os.environ.get("TO", "1e6")) * 24))) if not any(i - j in cut for j in range(-1, 9))], n)); bad = []; al = []; sh = []
    def grab(p, k, a=False):
        o = subprocess.run([FF, "-v", "error", *([] if p[-4:] == ".png" else ["-ss", f"{max(0, k - .4) / 24:.5f}"]), "-i", p, "-frames:v", "1", "-vf", "scale=1040:586:flags=bicubic,format=" + ("rgba" if a else "rgb24"), "-f", "rawvideo", "-"], capture_output=True).stdout; c = 4 if a else 3; return np.frombuffer(o, np.uint8).reshape(586, 1040, c).astype(np.float32) if len(o) == 586 * 1040 * c else None
    def at(n):
        im = np.zeros((586, 1040, 3), np.float32); w = []
        for j, L in enumerate(TR):
            for a, b, i, sp, p, col in L:
                if a <= n < b:
                    g = grab(p, int((i + n - a) * sp + 1e-6), j > 0); w.append(os.path.basename(p))
                    if g is None: w.append("NO PICTURE"); continue
                    if j == 0: im = g
                    else: q = g[:, :, 3:] / 255; im = im * (1 - q) + g[:, :, :3] * q
        return im[:585], w
    with ThreadPoolExecutor(5) as ex: R_ = list(ex.map(at, Q))
    for n, (im, w) in zip(Q, R_):
        vf.set(1, n); ok, f = vf.read(); f = f[:585, 120:1160, ::-1].astype(np.float32); d = float(np.abs(cv2.GaussianBlur(f, (0, 0), 2) - cv2.GaussianBlur(im, (0, 0), 2)).mean()); al.append(d)
        if d > 3 or "NO PICTURE" in w: bad.append((round(d, 1), tc(n), w)); sh.append(np.hstack([f, im]))
    print("compared", len(Q), "middle", round(float(np.median(al)), 2), "worst", round(max(al), 1), "over 3:", len(bad)); [print("  ", b) for b in sorted(bad, reverse=True)[:25]]
    if sh: cv2.imwrite(os.environ.get("SHEET", "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/ppro/check.jpg"), np.vstack([cv2.resize(s, (1040, 292), interpolation=cv2.INTER_AREA) for s in sh[:12]])[:, :, ::-1].astype(np.uint8))
if __name__ == "__main__":
    c = A[0]
    if c == "plan":
        P, O, MK, do = collect(); import collections; print("pictures", collections.Counter(r[7] for r in P), "layers", len(O), "markers", len(MK), "to make", collections.Counter(d[0] for d in do.values())); [print("  other length:", os.path.basename(f), frames(T3.wc(d[1]))[0], "->", LEN[os.path.basename(f)[:-4]], f"x {d[2]:.2f}") for f, d in do.items() if d[0] == "wait" and LEN.get(os.path.basename(f)[:-4]) and abs(frames(T3.wc(d[1]))[0] - LEN[os.path.basename(f)[:-4]]) > 3]; print("  previews on S: without a name:", sorted({os.path.basename(r[4]) for r in P if r[7] == "Forest" and "preview" in os.path.basename(r[4])})); print("  without a name on the render list:", [d[1] for f, d in do.items() if "/Others/" in f]); print("  stills not in 4K:", sorted({re.split(r"[~^=]", d[1][2:])[0] for d in do.values() if d[0] == "move" and d[1][:2] == "S:" and not re.search("_[468]K_", still(re.split(r"[~^=]", d[1][2:])[0])) and not part(d[1])}))
    elif c == "media":
        do = collect()[3]
        with ThreadPoolExecutor(int(os.environ.get("JOBS", "3"))) as ex: r = [x for x in ex.map(lambda f: make(f, do[f]), do) if x]
        old = [f for d in (MV, ST) for r_, _, fs in os.walk(d) for f in (os.path.join(r_, x).replace("\\", "/") for x in fs) if f.replace(".txt", "") not in do]; [os.remove(f) for f in old]      # moves of an earlier run that nothing uses any more
        print("MEDIA DONE, made", len(r), "of", len(do), "| old ones removed:", len(old))
    elif c == "xml": write(A[1], A[2], A[3] if len(A) > 3 else None)
    elif c == "check": check(A[1], A[2], int(A[3]) if len(A) > 3 else 60)
