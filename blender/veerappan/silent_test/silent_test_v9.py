"""Version 9 of the silent test (PC, 28 Dec 2026): version 8 (the user's own pace and voice) with lines cut out. No new words, no new recording: it takes minutes. Pauses beside a cut melt into 1. Pictures without words left go; a clip whose action belongs to words jumps on, every other camera move only gets shorter.
CUTS = names from cuts_v1.json ("VI,VIII", or "all"), CUT = extra line numbers ("425,443"), KEEP = numbers that stay after all, SKIP = seconds to leave out at the start of a line, for a loose "And" ("231:0.3").
ENDTAIL = seconds the last picture runs on after the last word. Without CUTS it's version 8 again, with all new pictures (Veerappan_V8_at-your-pace_v2, 29 Dec).
  python silent_test_v9.py plan | parts | part <chapter> | sheets <chapter> ... | join <out.mp4> | voice <clean.wav> <out.wav> | page <page of V8.html> <out.html> <mp4 name> <title> <memory key> | read <chapter>"""
import os, sys, json, re, functools, subprocess, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE); ARG = sys.argv; sys.argv = ["x", "none"]
import silent_test_v8 as V8; sys.argv = ARG
from concurrent.futures import ThreadPoolExecutor
T3, B, N, S = V8.T3, V8.B, V8.N, V8.S; O9 = os.environ.get("OUT", S + "v9/").rstrip("/") + "/"; [os.makedirs(O9 + d, exist_ok=True) for d in ("parts", "sheets")]; B.PARTS, B.SHEETS = O9 + "parts", O9 + "sheets"
C = json.load(open(HERE + "/cuts_v1.json", encoding="utf8")); nm = [x for x in os.environ.get("CUTS", "").replace(" ", "").split(",") if x]; nm = [x for x in C if x not in ("about", "IV")] if nm == ["all"] else nm; ints = lambda v: {int(x) for x in os.environ.get(v, "").split(",") if x}
CUT = ({i for n in nm for i in C[n]["cut"]} | ints("CUT")) - ints("KEEP"); SKIP = {int(a.split(":")[0]): float(a.split(":")[1]) for a in os.environ.get("SKIP", "").split(",") if a}; LATE = {n: C[n].get("late", 0.) for n in nm}; SWAP = {a: b for n in nm for a, b in C[n].get("swap", {}).items()}; DROP = {w for n in nm for w in C[n].get("drop", [])}; LINES = V8.LINES; FIRST = {}; [FIRST.setdefault(l["k"], i) for i, l in enumerate(LINES)]
t8 = V8.timed8; O8 = {k: list(v) for k, v in N.OVER.items()}
@functools.lru_cache(None)
def s8(k):                                            # V8's pictures, worked out with V8's times
    q = B.timed; B.timed = t8; r = [tuple(z) for z in V8.segs8(k)]; B.timed = q; return r
@functools.lru_cache(None)
def table(k):
    """every entry of V8's chapter: (start, end, text, section, line number or None, seconds it keeps)"""
    X = t8(k); n = FIRST[k]; o = []
    for a, b, x, s in X: o.append([a, b, x, s, n if x else None, b - a]); n += x is not None
    for e in o:
        if e[4] in CUT: e[5] = 0.
        elif e[4] in SKIP: e[5] -= SKIP[e[4]]
    if k == "End": o[-1][5] += float(os.environ.get("ENDTAIL", "0"))      # the film's last picture runs on after the last word (29 Dec: 6.58 s, the lamp burns on alone)
    last = None; gone = False                          # pauses that now stand side by side: only the longest stays
    for e in o:
        if e[4] is not None and e[5] == 0: gone = True
        elif e[2] is None:
            if last is not None and gone:
                if e[5] > last[5]: last[5] = 0.; last = e
                else: e[5] = 0.
            else: last = e
        else: last = None; gone = False
    return o
@functools.lru_cache(None)
def news(k):
    t = 0.; r = []
    for e in table(k): r.append(t); t += e[5]
    return r + [t]
def at(k, t):                                            # a moment of V8's chapter -> the same moment now
    E, W = table(k), news(k); i = max(j for j, e in enumerate(E) if e[0] <= t + 1e-6); return W[i] + min(E[i][5], t - E[i][0])
@functools.lru_cache(None)
def timed9(k): W = news(k); return tuple((W[i], W[i + 1], e[2], e[3]) for i, e in enumerate(table(k)) if e[5] > 1e-6)
def segs9(k):
    E = table(k); out = []
    for a, b, p, l, nr in s8(k):
        p = SWAP.get(p, p) if k in nm else p; I = [e for e in E if a - .01 <= (e[0] + e[1]) / 2 < b]
        if not any(e[5] > 0 and e[2] for e in I) and any(e[4] in CUT for e in I): continue      # none of its words is left
        m = re.match(r"(M:(\w+)@)([\d.]+)(-[\d.]+)?(?:\*([\d.]+))?(!?)(\^?)$", p); tied = m and (m[6] or m[2] == "C"); R = []; pos = 0.
        for e in I:                                      # runs of entries that stay together
            if e[5] <= 0: continue
            if R and abs(R[-1][1] - e[0]) < .02: R[-1][1] = e[1]
            else: R.append([e[0], e[1]])
        if not tied or len(R) < 2 and (not R or abs(R[0][0] - a) < .02): out.append([at(k, I[0][0]) if not R else at(k, R[0][0]), None, p, l, nr]); continue
        sp = float(m[5]) if m[5] else 1.
        for j, (x, y) in enumerate(R): q = LATE.get(k, 0.) if j else 0.; out.append([at(k, x), None, f"{m[1]}{float(m[3]) + (x - a) * sp + q:.2f}{m[4] or ''}*{max(.6, sp - q / (y - x)):.3f}{m[6]}", l if j == 0 else "", nr])      # late: the clip's own date comes a little after the word: skip past the old one, then play slower
    end = timed9(k)[-1][1]; out[0][0] = 0.
    for q, r in zip(out, out[1:] + [[end]]): q[1] = r[0]
    return [q for q in out if q[1] - q[0] > .05]
def over9():
    for k, v in O8.items():
        if k not in B.ORDER: continue
        E = [e for e in table(k) if e[2]]; S0 = s8(k); S1 = segs9(k); r = []
        for l, off, dur, w in v:
            e = next(x for x in E if x[2].startswith(l))
            if e[5] <= 0 or w in DROP: continue
            a1 = at(k, e[0]); e0 = next((z[1] for z in S0 if z[0] - .01 <= e[0] < z[1] - .01), None); e1 = next((z[1] for z in S1 if z[0] - .01 <= a1 < z[1] - .01), None); q = min(1, (e1 - a1) / (e0 - e[0])) if e0 and e1 else 1
            r.append((l, off * q, dur * q if dur else dur, w))
        N.OVER[k] = r
import even_v1 as EV      # no jumps inside 1 camera move, and the opening from its own layers (EVEN=0 = as in V8)
@functools.lru_cache(None)
def segs9e(k): S = segs9(k); return [tuple(z) for z in EV.apply(T3, N, B, k, S)] if os.environ.get("EVEN", "1") != "0" else S
[s8(k) for k in B.ORDER]; B.timed = timed9; T3.segs = segs9e; segs9e("Open"); over9(); f = lambda t: "%d:%02d:%02d" % (t // 3600, t // 60 % 60, t % 60)
B.start = lambda k: sum(timed9(q)[-1][1] for q in B.ORDER[:B.ORDER.index(k)]); V5 = V8.V7.V5; clipcode = lambda k: sorted({(T3.parse(s[2]) or [""])[0] for s in segs9e(k)} - {""})
def fresh(k):
    """every working clip of this chapter is made again if its finished scene or its map label is newer (29 Dec: a man still walked under "Alone." because the old clip was taken); then its date goes into the stamp, so the chapter is built again too"""
    o = []
    for c in clipcode(k):
        if c in V5.NEWF: r = V5.clip(c); assert "NO FRAMES" not in r, r      # folders of preview pictures with their own step (1, 2, 3 or 4): T3.make counts every picture as 2 and would play them at the wrong speed
        elif c in N.MOV and c not in V5.OLDF: r = T3.make(c)[1]; assert not r or r.startswith("ok"), (c, r)
        w = T3.wc(c); o.append((c, round(os.path.getmtime(w)) if os.path.exists(w) else 0))
    return o
stamp = lambda k: hashlib.md5(json.dumps(["v9.2", V8.V7.SUBS_V, timed9(k), [s[:3] for s in segs9e(k)], [list(o) for o in N.OVER.get(k, [])], round(B.start(k), 2), fresh(k)]).encode()).hexdigest()
KEPT = [e[4] for k in B.ORDER for e in table(k) if e[4] is not None and e[5] > 0]      # numbers of the lines that stay, in the film's order (for premiere_timeline_v1.py)
def voice(src, out, shift=2.6):
    import numpy as np; FF = B.FF; sr = 48000; x = np.frombuffer(subprocess.run([FF, "-v", "error", "-i", src, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32); D = B.start("End") + timed9("End")[-1][1]; o = np.zeros(int(D * sr) + 1, np.float32); n = 0
    for k in B.ORDER:
        for e, a in zip(table(k), news(k)):
            i = e[4]
            if i is None or e[5] <= 0: continue
            l = LINES[i]; s = SKIP.get(i, 0.); g0 = l["a"] - LINES[i - 1]["b"] if i else 9; g1 = LINES[i + 1]["a"] - l["b"] if i + 1 < len(LINES) else 9; p0, p1 = min(.14, g0 / 2) if not s else .01, min(.24, g1 / 2); w = x[max(0, int((l["a"] + s - p0 - shift) * sr)):int((l["b"] + p1 - shift) * sr)].copy()
            c = int(.02 * sr); w[:c] *= np.linspace(0, 1, c); c = int(min(.09, p1) * sr); w[-c:] *= np.linspace(1, 0, c); z = int((B.start(k) + a - p0) * sr); o[z:z + len(w)] += w[:len(o) - z]; n += 1
    subprocess.run([FF, "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le", out], input=o.tobytes(), check=True); print("voice", out, f(D), n, "lines")
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "plan":
        t = t0 = 0
        for k in B.ORDER: d = timed9(k)[-1][1]; d0 = t8(k)[-1][1]; print(f"{k:5} from {f(t)} | {f(d)} (V8 {f(d0)})" + (f" | {d0 - d:.0f} s shorter, pictures {len(segs9(k))} (V8 {len(s8(k))})" if d0 - d > .1 else "")); t += d; t0 += d0
        print("film", f(t), "V8", f(t0), "| lines cut:", len(CUT))
    elif c == "read":
        for k in sys.argv[2:]: [print("%5.1f %4.1f %s" % (a, b - a, B.clean(x) if x else "[pause]")) for a, b, x, s in timed9(k)]; [print("   %5.1f to %5.1f %s" % (q[0], q[1], q[2])) for q in segs9e(k)]
    elif c == "part": k = sys.argv[2]; T3.render(k); open(B.PARTS + f"/{k}.txt", "w").write(stamp(k))
    elif c == "parts":
        [fresh(k) for k in B.ORDER]      # 2 Jan: first, 1 after the other; into a new OUT folder the parts were built with old working clips otherwise
        todo = [k for k in B.ORDER if not os.path.exists(f"{B.PARTS}/{k}.mp4") or not os.path.exists(f"{B.PARTS}/{k}.txt") or open(f"{B.PARTS}/{k}.txt").read() != stamp(k)]
        with ThreadPoolExecutor(int(os.environ.get("JOBS", "4"))) as ex: bad = [k for k, r in zip(todo, ex.map(lambda k: subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "part", k]).returncode, todo)) if r]
        print("PARTS DONE, built:", todo, "failed:", bad)
    elif c == "voice": voice(sys.argv[2], sys.argv[3])
    elif c == "page":
        src, out, mp4, title, key = sys.argv[2:]; t = open(src, encoding="utf8").read(); P = [[round(B.start(k), 1), " ".join(x for x in B.NAME[k] if x)] for k in B.ORDER]; Q = [[round(B.start(k) + s[0], 1), (T3.parse(s[2]) or [re.split(r"[@~^=]", s[2].split(":")[-1])[0]])[0]] for k in B.ORDER for s in segs9e(k)]; D = B.start("End") + timed9("End")[-1][1]; n = []
        for a, b in ((r"(?m)^const P=\[.*\];$", "const P=" + json.dumps(P) + ";"), (r"(?m)^const S=\[.*\];$", "const S=" + json.dumps(Q) + ";"), (r"<title>.*?</title>", f"<title>{title}</title>"), (r'src="[^"]+\.mp4"', f'src="{mp4}"'), (r"K='[^']+'", f"K='{key}'"), (r'type="range" min="0" max="\d+"', f'type="range" min="0" max="{int(D)}"'), (r"<b>This is the film at your own pace: [^<]*</b>", f"<b>The shorter cut: {int(D // 3600)} hour and {round(D % 3600 / 60)} minutes.</b>")): t, q = re.subn(a, lambda m: b, t); n.append(q)
        assert n == [1] * 7, n; open(out, "w", encoding="utf8", newline="\n").write(t); print("page", out)
    else: T3.main()
