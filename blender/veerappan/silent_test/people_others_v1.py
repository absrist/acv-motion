"""The 7 other places with people (VI S06, VI S39, VII S01, IX S01, IX S03, X S18, XI S06) as 1 small film in the frame of the silent test, every line typed under its picture (PC, 27 Dec 2026). User, 15:14: "Put people in all 3 places" (read as: all 13).
  python people_others_v1.py plan | clips | part <P8 ... P14> | film <out.mp4>
The pictures are small previews (640x360, every 2nd to 8th frame) of figures/move_people_v1.py in the scratch folder am/pv/M_<SHOT>. Nothing here is a full render."""
import os, re, sys, glob, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
import build_silent_test_v3 as T3
from concurrent.futures import ThreadPoolExecutor
B, N = T3.B, T3.N; AM = N.S + "am/"; OUTD = AM + "film7/"; os.makedirs(OUTD, exist_ok=True); B.PARTS = OUTD; T0 = B.timed; CARD = 2.2
NEWC = {"ycamera": ("M_CAMERA4", ()), "yout": ("M_OUT", ()), "ygroup": ("M_GROUP", ()), "ycrop": ("M_CROP2", ()), "yguest": ("M_GUEST", (262,)), "ytorch": ("M_TORCH4", ())}      # the numbers: frames at which the picture jumps (the door is open), nothing is worked out over them
T3.wc = lambda n: OUTD + n + ".mp4" if n in NEWC else N.S + "v3/clips/" + (n if n.islower() else "T_" + n) + ".mp4"
for k in NEWC: N.MOV[k] = ["2:" + AM + "pv/" + NEWC[k][0]]
N.TEST.update(NEWC); B.X.STILL["stop4"] = AM + "o/full/STOP.png"
# key: chapter, first line, last line, number and name on the card, pictures, layers
P = {"P8": ("VI", "Then a magazine reporter", "He likes it.", "8 OF 14, CHAPTER VI", "The reporter's camera", [("Then a mag", "M:ycamera@0!"), ("And now ev", "M:NEG@0"), ("He likes it", "M:ycamera@7.2!")], []),
     "P9": ("VI", "2 days later, 1 man", "Rajkumar insisted", "9 OF 14, CHAPTER VI", "1 man comes out", [("2 days later", "M:yout@0!")], []),
     "P10": ("VII", "12 November", "But they're quietly", "10 OF 14, CHAPTER VII", "Into the forest with 1 torch", [("12 November", "M:ygroup@0!")], [("12 November", 0, 11, "D:CH07_S00_12-november")]),
     "P11": ("IX", "H. Nagappa is in", "His wife falls", "11 OF 14, CHAPTER IX", "Out of the crop", [("H. Nagappa is", "M:ycrop@0!")], []),
     "P12": ("IX", "He'd come to B", "And then he was gone", "12 OF 14, CHAPTER IX", "The guest house, 1986", [("He'd come to B", "M:yguest@0!")], [("He'd come to B", 1.2, None, "L:CH09_S03_10-km_typed")]),
     "P13": ("X", "And he comes", "Why? Vijay Kumar", "13 OF 14, CHAPTER X", "He comes with a torch", [("And he comes", "M:ytorch@0!")], [("About 20", 0, 6, "L:CH10_S18_about-20-km-away_typed")]),
     "P14": ("XI", "Around the forest, people", "Some of them are", "14 OF 14, CHAPTER XI", "4 men at the bus stop", [("Around the f", "M:BUSSTOP@0!"), ("Bus conductors", "S:stop4=")], [("Some of them", 0, None, "L:CH11_S06_police-x2_typed")])}
def timed(k):
    ch, a, b = P[k][:3]; T = T0(ch); i = next(j for j, x in enumerate(T) if x[2] and x[2].startswith(a)); j = next(q for q, x in enumerate(T) if q >= i and x[2] and x[2].startswith(b)); j += 1 if j + 1 < len(T) and T[j + 1][2] is None else 0
    s0 = T[i][0] - CARD; out = [(0, CARD, None, "K")]
    for q, e, x, s in T[i:j + 1]:
        q, e = q - s0, e - s0
        if x is None: out.append((q, e, x, s)); continue
        p = re.split(r"(?<=[.?!])\s+(?=[A-Z0-9])", re.sub(r"^H\. ", "H.\ue000", x)); w = [len(z.split()) for z in p]; t = q      # "H. Nagappa" is 1 name, not the end of a sentence
        for z, n in zip(p, w): u = t + (e - q) * n / sum(w); out.append((t, u, z.replace("\ue000", " "), s)); t = u
    return out
B.timed = timed; L_ = {k: timed(k)[-1][1] for k in P}; B.start = lambda k: sum(L_[q] for q in list(P)[:list(P).index(k)])
for k, (ch, a, b, nr, nm, rows, over) in P.items():
    B.NAME[k] = ("", nr); B.X.PIC[k] = [("", "K")] + rows; N.NUM[k] = [None] * (len(rows) + 1); f = next(x[2] for x in timed(k) if x[2]); N.OVER[k] = [(f, .1 - CARD, CARD - .2, f"Y:{nr}|.5|.44|26|m"), (f, .3 - CARD, CARD - .4, f"Y:{nm}|.5|.53|58|m|E")] + over
def clips():
    def one(k):
        d, cut = NEWC[k]; fr = [f for f in sorted(glob.glob(AM + f"pv/{d}/f_*.png")) if os.path.getsize(f)]; o = T3.wc(k)
        if not fr: return k + " NO FRAMES"
        if os.path.exists(o) and os.path.getmtime(o) > max(map(os.path.getmtime, fr)): return k + " there"
        nr = [int(os.path.basename(f)[2:6]) for f in fr]; last = nr[-1]; edge = [1, *cut, last + 1]; a = []; fc = ""
        for i, (p, q) in enumerate(zip(edge, edge[1:])):      # every piece on its own: a picture stands until the next one that was rendered, the ones between are worked out
            m = [(f, n) for f, n in zip(fr, nr) if p <= n < q]; t = f"{o}.{i}.txt"; open(t, "w").write("".join(f"file '{f}'\nduration {(n1 - n) / 24:.7f}\n" for (f, n), n1 in zip(m, [n for _, n in m[1:]] + [q])) + f"file '{m[-1][0]}'\n"); a += ["-f", "concat", "-safe", "0", "-i", t]
            fc += f"[{i}:v]minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,tpad=stop_mode=clone:stop=30,trim=end_frame={q - p},setpts=N/24/TB,scale=1040:586:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[p{i}];"
        n = len(edge) - 1; fc += "".join(f"[p{i}]" for i in range(n)) + f"concat=n={n}:v=1[v]"
        r = subprocess.run([B.FF, "-v", "error", "-y", *a, "-filter_complex", fc, "-map", "[v]", "-r", "24", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-bf", "0", "-g", "12", "-threads", "3", "-colorspace", "bt709", o], capture_output=True, text=True); return f"{k} {len(fr)} pictures, {round(T3.length(k) * 24)} frames of {last} {r.stderr[:200]}"
    with ThreadPoolExecutor(3) as ex:
        for x in ex.map(one, NEWC): print(x, flush=True)
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "plan":
        for k in P:
            print(f"== {k} {P[k][3]}: {P[k][4]}   {B.start(k):.1f} to {B.start(k) + L_[k]:.1f}")
            for q, e, x, s in timed(k): print(f"   {q - CARD:6.1f} f{round((q - CARD) * 24) + 1:5d}  {e - q:5.2f}  {x or '~'}")
            for s in T3.segs(k): print(f"      {s[0]:6.1f} {s[1] - s[0]:5.1f} s = {round((s[1] - s[0]) * 24):4d} frames  {s[2]}")
        print("all", round(sum(L_.values()), 1))
    if c == "clips": clips()
    if c == "part": [T3.render(k) for k in sys.argv[2:]]
    if c == "film":
        with ThreadPoolExecutor(4) as ex: bad = [k for k, r in zip(P, ex.map(lambda k: subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "part", k]).returncode, P)) if r]
        assert not bad, bad
        t = OUTD + "list.txt"; open(t, "w").write("".join(f"file '{OUTD}/{k}.mp4'\n" for k in P)); subprocess.run([B.FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", t, "-c", "copy", "-movflags", "+faststart", sys.argv[2]], check=True); print("film", sys.argv[2])
