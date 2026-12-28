"""Version 8 of the silent test (PC, 28 Dec 2026): the film at the user's own pace. Words, pictures and subs of version 7, but every line lasts as long as the user really spoke it (their reading of 28 Dec, 1 hour 25 in one go: voice_v7_lines.json), then a short stop; the planned silences stay. The pictures hang on the lines, so they follow by themselves.
  python silent_test_v8.py plan                       length of every chapter, before and now
  python silent_test_v8.py parts                      builds the chapters (JOBS=3)
  python silent_test_v8.py part <chapter> | sheets <chapter> ...
  python silent_test_v8.py join <out.mp4>             the 14 parts, one after the other, silent
  python silent_test_v8.py voice <clean.wav> <out.wav> every line from the cleaned recording at its new place (SHIFT = what the cleaned file was moved, 2.6 s)
  python silent_test_v8.py page <page with the voice, V7> <out.html> <mp4 name> <title> <memory key>"""
import os, sys, json, hashlib, subprocess, functools, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
import silent_test_v7 as V7
from concurrent.futures import ThreadPoolExecutor
[print("new clip", *V7.T3.make(n), flush=True) for n in sorted(V7.FIN) if not os.path.exists(V7.T3.wc(n))]      # a scene finished a moment ago: its working clip first
T3, B, N, S = V7.T3, V7.B, V7.N, V7.S; O8 = S + "v8/"; [os.makedirs(O8 + d, exist_ok=True) for d in ("parts", "sheets")]; B.PARTS, B.SHEETS = O8 + "parts", O8 + "sheets"
LINES = json.load(open(HERE + "/voice_v7_lines.json", encoding="utf8")); BY = {}; [BY.setdefault(l["k"], []).append(l) for l in LINES]
LEAD, TAIL = 1.4, 1.8            # seconds before the first line and after the last line of a chapter
T7, start7, segs7 = B.timed, B.start, T3.segs
def gap(x, nx, silence):
    if silence: return .35                                          # a planned silence comes anyway
    if x.rstrip()[-1] in ",:" or (nx and nx[0].islower()): return .30      # the sentence goes on
    return 1.05 if x.rstrip()[-1] == "?" else 1.0 if len(x.split()) <= 4 else .80
@functools.lru_cache(None)
def timed8(k):
    X = T7(k); L = BY[k]; i = 0; t = 0.; o = []
    if k != "Open" and X[0][2]: o.append((0., LEAD, None, X[0][3])); t = LEAD
    for j, (a, b, x, s) in enumerate(X):
        if x is None: d = b - a
        else:
            l = L[i]; i += 1; assert B.clean(x) == l["text"], (k, x, l["text"]); n = X[j + 1] if j + 1 < len(X) else None; d = l["b"] - l["a"] + gap(l["text"], B.clean(n[2]) if n and n[2] else None, n is None or n[2] is None)
        o.append((t, t + d, x, s)); t += d
    assert i == len(L), (k, i, len(L)); o.append((t, t + TAIL, None, X[-1][3])); return tuple(o)
# ---- clips whose action belongs to a word: start (and pace) so that it lands there again. (chapter, code of V7) -> code
ADJ = {("VI", "M:TVOFF@0!"): "M:TVOFF@1.6!", ("VI", "M:march@1!"): "M:march@3.5*1.28!", ("VIII", "M:fivewalk@0!"): "M:fivewalk@2.6*1.22!", ("VIII", "M:fivesit@0!"): "M:fivesit@1.6*1.3!", ("VIII", "M:POT@0!"): "M:POT@0*1.3!", ("IX", "M:ycrop@0!"): "M:ycrop@4*1.1!", ("IX", "M:yguest@0!"): "M:yguest@2.2*1.15!",
       ("IX", "M:dust@0!"): "M:dust@0*1.6!", ("X", "M:ytorch@0!"): "M:ytorch@1.2*1.12!", ("XII", "M:xwait@0!"): "M:xwait@.2*1.2!"}
GRAPH = set("pg2 k7 kyears pg11 pg17 k3 k40 kdem k119 p4mv p47mv strokes338 mapoct slips3 list".split())      # typed pages and counts: letters may run faster
N.MOV["xfire"] = [O8 + "fire8.mp4"]; wc7 = T3.wc; T3.wc = lambda n: O8 + "clips/xfire.mp4" if n == "xfire" else wc7(n); os.makedirs(O8 + "clips", exist_ok=True)      # the red flashes, mixed for this reading: lights out on "fired", first flash after "And the police fired back"
@functools.lru_cache(None)
def old(k):
    """picture + first words -> how long it stood in V7"""
    B.timed = T7; r = {(q[2].rstrip("^"), q[3]): q[1] - q[0] for q in segs7(k)}; B.timed = timed8; return r
def segs8(k):
    if k == "I":                 # the approved cut: every scene of it as a whole, a bit faster
        sec = []; [sec.append(x[3]) for x in T7(k) if x[3] not in sec]; w = lambda T, q: (min(x[0] for x in T if x[3] == q), max(x[1] for x in T if x[3] == q)); o = []; nr = N.NUM[k][0] if N.NUM.get(k) else None
        for i, q in enumerate(sec): a, b = w(T7(k), q); c, d = w(timed8(k), q); c = 0 if i == 0 else c; sp = min(1.6, max(.75, (b - a) / (d - c))); o.append([c, d, f"M:C@{a:.2f}*{sp:.3f}", "", nr])
        return o
    R = old(k); out = []
    for a, b, p, l, nr in segs7(k):
        m = re.match(r"(M:\w+@[\d.]+(?:-[\d.]+)?)(?:\*([\d.]+))?$", p); d7 = R.get((p.rstrip("^"), l))
        if m and d7 and d7 > b - a + .2: p = f"{m[1]}*{float(m[2] or T3.Mov(p, d7).sp) * min(1.3, d7 / (b - a)):.3f}"      # a camera move gets a little faster, so more of it is seen; clips with people keep their own speed ("!")
        g = re.match(r"(M:(\w+)@[\d.]+(?:-[\d.]+)?)!$", p)
        if (k, p) in ADJ: p = ADJ[(k, p)]
        elif g and g[2] in GRAPH and d7 and d7 > b - a + .2: p = f"{g[1]}*{min(1.6, d7 / (b - a)):.3f}!"
        elif "BUSSTOP" in p: p = "M:BUSSTOP@1.3*2.9!"      # the 4 words take 2.45 s in this reading: the camera moves on at 0.4, 1.1 and 1.8 s
        out.append([a, b, p, l, nr])
    return out
OV7 = {k: list(v) for k, v in N.OVER.items()}
def over8():
    for k, v in OV7.items():
        if k not in B.ORDER: continue
        X = [x for x in timed8(k) if x[2]]; Y = [x for x in T7(k) if x[2]]; S8 = segs8(k); B.timed = T7; S7 = segs7(k); B.timed = timed8; r = []
        for l, off, dur, w in v:
            i = next(j for j, x in enumerate(X) if x[2].startswith(l)); a8 = X[i][0]; a7 = Y[i][0]; e8 = next((z[1] for z in S8 if z[0] - .01 <= a8 < z[1] - .01), None); e7 = next((z[1] for z in S7 if z[0] - .01 <= a7 < z[1] - .01), None)
            q = min(1, (e8 - a8) / (e7 - a7)) if e8 and e7 else 1; r.append((l, off * q, dur * q if dur else dur, w))
        N.OVER[k] = r
B.timed = timed8; B.start = lambda k: sum(timed8(q)[-1][1] for q in B.ORDER[:B.ORDER.index(k)]); T3.segs = segs8; over8()
stamp = lambda k: hashlib.md5(json.dumps(["v8.1", V7.SUBS_V, timed8(k), [s[:3] for s in segs8(k)], [list(o) for o in N.OVER.get(k, [])]]).encode()).hexdigest(); f = lambda t: "%d:%02d:%02d" % (t // 3600, t // 60 % 60, t % 60)
def voice(src, out, shift=2.6):
    import numpy as np; FF = B.FF; sr = 48000; x = np.frombuffer(subprocess.run([FF, "-v", "error", "-i", src, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32); D = B.start("End") + timed8("End")[-1][1]; o = np.zeros(int(D * sr) + 1, np.float32); P = [(k, a) for k in B.ORDER for a, b, t, s in timed8(k) if t]; assert len(P) == len(LINES)
    for i, ((k, a), l) in enumerate(zip(P, LINES)):
        g0 = l["a"] - LINES[i - 1]["b"] if i else 9; g1 = LINES[i + 1]["a"] - l["b"] if i + 1 < len(LINES) else 9; p0, p1 = min(.14, g0 / 2), min(.24, g1 / 2); q0, q1 = int((l["a"] - p0 - shift) * sr), int((l["b"] + p1 - shift) * sr); w = x[max(0, q0):q1].copy(); n = int(.02 * sr); w[:n] *= np.linspace(0, 1, n); n = int(min(.09, p1) * sr); w[-n:] *= np.linspace(1, 0, n); z = int((B.start(k) + a - p0) * sr); o[z:z + len(w)] += w[:len(o) - z]
    subprocess.run([FF, "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le", out], input=o.tobytes(), check=True); print("voice", out, f(D))
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "plan":
        t = 0
        for k in B.ORDER: d = timed8(k)[-1][1]; print(f"{k:5} from {f(t)} | {f(d)} (V7 {f(T7(k)[-1][1])}) | pictures {len(segs8(k)):3d}, middle {sorted(s[1] - s[0] for s in segs8(k))[len(segs8(k)) // 2]:.1f} s, longest {max(s[1] - s[0] for s in segs8(k)):.1f} s"); t += d
        print("film", f(t))
    elif c == "part": k = sys.argv[2]; T3.render(k); open(B.PARTS + f"/{k}.txt", "w").write(stamp(k))
    elif c == "parts":
        with ThreadPoolExecutor(3) as ex: [print(n, r, flush=True) for n, r in ex.map(T3.make, sorted(V7.FIN) + ["xfire"]) if r]      # clips finished since V7
        todo = [k for k in B.ORDER if not os.path.exists(f"{B.PARTS}/{k}.mp4") or not os.path.exists(f"{B.PARTS}/{k}.txt") or open(f"{B.PARTS}/{k}.txt").read() != stamp(k)]
        with ThreadPoolExecutor(int(os.environ.get("JOBS", "3"))) as ex: bad = [k for k, r in zip(todo, ex.map(lambda k: subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "part", k]).returncode, todo)) if r]
        print("PARTS DONE, built:", todo, "failed:", bad)
    elif c == "voice": voice(sys.argv[2], sys.argv[3])
    elif c == "page":
        src, out, mp4, title, key = sys.argv[2:]; t = open(src, encoding="utf8").read(); P = [[round(B.start(k), 1), " ".join(x for x in B.NAME[k] if x)] for k in B.ORDER]; Q = [[round(B.start(k) + s[0], 1), (T3.parse(s[2]) or [re.split(r"[@~^=]", s[2].split(":")[-1])[0]])[0]] for k in B.ORDER for s in segs8(k)]
        t, a = re.subn(r"(?m)^const P=\[.*\];$", lambda m: "const P=" + json.dumps(P) + ";", t); t, b = re.subn(r"(?m)^const S=\[.*\];$", lambda m: "const S=" + json.dumps(Q) + ";", t); t, d = re.subn(r"<title>.*?</title>", f"<title>{title}</title>", t); t, e = re.subn(r'src="[^"]+\.mp4"', f'src="{mp4}"', t); t, g = re.subn(r"K='[^']+'", f"K='{key}'", t); D = B.start("End") + timed8("End")[-1][1]; t, h = re.subn(r'max="5102"', f'max="{int(D)}"', t); t, j = re.subn(r"<b>Your voice is on the film now\.</b>", f"<b>This is the film at your own pace: {int(D // 3600)} hour and {round(D % 3600 / 60)} minutes.</b>", t); assert (a, b, d, e, g, h, j) == (1,) * 7, (a, b, d, e, g, h, j); open(out, "w", encoding="utf8", newline="\n").write(t); print("page", out)
    else: T3.main()
