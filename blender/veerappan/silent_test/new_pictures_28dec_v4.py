"""Version 4 (28 Dec 2026, 03:45): v3 with 3 more: the typed sheet from close by (VII), the 5 men on the road (VIII, the start of the kidnap night in the order of the words) and the same picture twice, with rifles and without (VIII).
The pictures changed early on 27 Dec 2026 (PC, night) as 1 small film in the frame of the silent test, every line typed under its picture. User, 19:22: "Go ahead and render, but consider how I might ask you to change things. So you do them early."
  python new_pictures_28dec_v4.py plan | part <N1 ...> | film <out.mp4> | page <out.html> <name of the mp4 next to it>          first: python silent_test_v6.py clips
The pictures are the small previews of silent_test_v5.py (640x360). Nothing here is a full render."""
import os, re, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
import silent_test_v6 as V6; V5 = V6.V5
from concurrent.futures import ThreadPoolExecutor
T3, B, N = V5.T3, V5.B, V5.N; OUTD = V6.O6 + "new4/"; os.makedirs(OUTD, exist_ok=True); B.PARTS = OUTD; T0 = V6.timed6; CARD = 2.2
# key: chapter, first line, last line, number and name on the card, pictures, layers
P = {"N1": ("VI", "1 evening", "1 evening", "1 OF 11, CHAPTER VI", "He dances", [("1 evening", "M:dance@1!")], []),
     "N2": ("VI", "But in December", "Other men are", "2 OF 11, CHAPTER VI", "Old guns in the camp", [("But in December", "M:campv2@0*1.3")], []),
     "N3": ("VI", "That's not a small", "It got huge", "3 OF 11, CHAPTER VI", "1982, the streets", [("That's not a small", "M:march@1!")], [("In 1982", 0, None, "D:CH06_S24_1982")]),
     "N3a": ("VI", "And why not a", "They'd talked", "0 OF 11, CHAPTER VI", "The empty cinema board", [("And why not a", "M:CIN@3")], []),
     "N3b": ("VI", "She answers", "It was music", "0 OF 11, CHAPTER VI", "Her voice", [("She answers", "M:voice@0.8!")], []),
     "N4": ("VI", "She asks Veer", "But he gives", "4 OF 11, CHAPTER VI", "The tape for Nedumaran", [("She asks", "M:HUTMAT@9.8"), ("But he gives", "M:tape@0!")], []),
     "N5": ("VI", "Rajkumar's sons", "He leaves that", "5 OF 11, CHAPTER VI", "Somebody is in the car", [("Rajkumar's sons", "M:carv2@0"), ("11 November", "M:deskday@0"), ("He leaves", "M:cargov2@0!")], []),
     "N6": ("VII", "Fans light", "His wife sends", "6 OF 11, CHAPTER VII", "The firecrackers burn", [("Fans light", "M:fire7@1!"), ("His wife sends", "M:boxes7@1!")], []),
     "N6s": ("VII", "And the next day", "It's Nedumaran who", "0 OF 11, CHAPTER VII", "The typed sheet", [("And the next day", "M:nextday@7.6"), ("He was misunder", "M:sheet7@0!")], []),
     "N6p": ("VIII", "5 men step", '"The old house,"', "0 OF 11, CHAPTER VIII", "The 5 men on the road", [("5 men step", "M:fivewalk@0!"), ("They make the 5", "M:fivesit@0!"), ("Whoever sent", "door@.3"), ('"The old house,"', "M:farmpeople@0!")], []),
     "N6a": ("VIII", "And the cass", "It never reached", "0 OF 11, CHAPTER VIII", "Where the cassette lay", [("And the cass", "M:DUST@2.9")], []),
     "N6d": ("VIII", "So, at gun", "The ruling has it", "0 OF 11, CHAPTER VIII", "The same picture, twice", [("So, at gun", "S:five1"), ("Or by choice", "S:five0")], []),
     "N6b": ("IX", "About 80 kilo", "About 80 kilo", "0 OF 11, CHAPTER IX", "The map, in our colours", [("About 80 kilo", "M:m1map2@13.5!")], []),
     "N7": ("IX", "Veerappan's walk", "Keep your lights", "7 OF 11, CHAPTER IX", "He stops a bus", [("Veerappan's walk", "M:bstop@1!"), ("A member of the", "M:bin@1!"), ("Keep your lights", "M:bpass@1!")], []),
     "N8": ("IX", "Then it's cass", "Then it's cass", "8 OF 11, CHAPTER IX", "6 cassettes", [("Then it's cass", "M:sixa@1!")], []),
     "N9": ("IX", "4 of them ask", "4 of them ask", "9 OF 11, CHAPTER IX", "4 of the 6", [("4 of them ask", "M:fourb@1!")], []),
     "N9b": ("IX", "And he tries", "And he tries", "0 OF 11, CHAPTER IX", "A Kannada letter in the dust", [("And he tries", "M:dust@0!")], []),
     "N10": ("IX", "Sunday, 8 Dec", "The police fired at us", "10 OF 11, CHAPTER IX", "The 6th", [("Sunday, 8", "M:sixthc@1!")], []),
     "N10a": ("XI", "Around the", "Some of them", "0 OF 11, CHAPTER XI", "4 things on 4 words", [("Around the", "S:stop4="), ("Bus cond", "M:BUSSTOP@0.3*2.2"), ("Some of them", "S:stop4=")], [("Some of them", 0, None, "L:CH11_S06_police-x2_typed")]),
     "N10b": ("XI", "First, they try", "He learns to talk", "0 OF 11, CHAPTER XI", "He leaves his uniform behind", [("First, they", "M:mirror2@0")], []),
     "N10c": ("XI", "13 October", "There's a new plan", "0 OF 11, CHAPTER XI", "The torch from the forest path", [("13 October", "M:mobile2@0!")], []),
     "N10d": ("XII", "This time", "This time", "0 OF 11, CHAPTER XII", "8 seconds of quiet", [("This time", "M:player16@0!")], []),
     "N11": ("End", "At the grave", "Nothing, they said", "11 OF 11, THE ENDING", "Earth in a cloth", [("At the grave", "S:cloth~.64,.60,.66>.50,.49,.92"), ("An old woman", "M:prints7@0"), ("Nothing, they", "S:cloth0~.50,.49,.92>.50,.49,.92")], [])}
P = {k: (v[0], v[1], v[2], f"{i + 1} OF {len(P)}, " + v[3].split(", ", 1)[1], *v[4:]) for i, (k, v) in enumerate(P.items())}      # numbered in film order
def timed(k):
    ch, a, b = P[k][:3]; T = T0(ch); i = next(j for j, x in enumerate(T) if x[2] and x[2].startswith(a)); j = next(q for q, x in enumerate(T) if q >= i and x[2] and x[2].startswith(b)); j += 1 if j + 1 < len(T) and T[j + 1][2] is None else 0
    s0 = T[i][0] - CARD; out = [(0, CARD, None, "K")]
    for q, e, x, s in T[i:j + 1]:
        q, e = q - s0, e - s0
        if x is None: out.append((q, e, x, s)); continue
        p = re.split(r"(?<=[.?!])\s+(?=[A-Z0-9])", x); w = [len(z.split()) for z in p]; t = q
        for z, n in zip(p, w): u = t + (e - q) * n / sum(w); out.append((t, u, z, s)); t = u
    return out
B.timed = timed; L_ = {k: timed(k)[-1][1] for k in P}; B.start = lambda k: sum(L_[q] for q in list(P)[:list(P).index(k)])
for k, (ch, a, b, nr, nm, rows, over) in P.items():
    B.NAME[k] = ("", nr); B.X.PIC[k] = [("", "K")] + rows; N.NUM[k] = [None] * (len(rows) + 1); f = next(x[2] for x in timed(k) if x[2]); N.OVER[k] = [(f, .1 - CARD, CARD - .2, f"Y:{nr}|.5|.44|26|m"), (f, .3 - CARD, CARD - .4, f"Y:{nm}|.5|.53|58|m|E")] + over
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "plan":
        for k in P:
            print(f"== {k} {P[k][3]}: {P[k][4]}   {B.start(k):.1f} to {B.start(k) + L_[k]:.1f}")
            for q, e, x, s in timed(k): print(f"   {q - CARD:6.1f}  {e - q:5.2f}  {x or '~'}")
            prev = None
            for s in T3.segs(k):
                m = T3.parse(s[2]); there = m and os.path.exists(T3.wc(m[0])); prev = T3.Mov(s[2], s[1] - s[0], prev) if there else None; print(f"      {s[0]:6.1f} {s[1] - s[0]:5.1f} s  {s[2]:22}", f"clip {prev.a:.1f} to {prev.a + (s[1] - s[0]) * prev.sp:.1f} of {prev.D:.1f} speed {prev.sp:.2f}" if there else "" if not m else "NO CLIP YET")
        print("all", round(sum(L_.values()), 1))
    if c == "page":      # the page with 1 key for "not this one" and 1 button that writes the answer (motion/_kit)
        sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "_kit")); import acv_review_page as RP; chap = lambda k: "The Ending" if P[k][0] == "End" else "Chapter " + P[k][0]
        RP.build(sys.argv[2], "New pictures, 28 December", [("All of them", sys.argv[3], [B.start(k) for k in P])], [(chap(k), i + 1, P[k][4]) for i, k in enumerate(P)]); print("page", sys.argv[2])
    if c == "part": [T3.render(k) for k in sys.argv[2:]]
    if c == "film":
        with ThreadPoolExecutor(5) as ex: bad = [k for k, r in zip(P, ex.map(lambda k: subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "part", k]).returncode, P)) if r]
        assert not bad, bad
        t = OUTD + "list.txt"; open(t, "w").write("".join(f"file '{OUTD}/{k}.mp4'\n" for k in P)); subprocess.run([B.FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", t, "-c", "copy", "-movflags", "+faststart", sys.argv[2]], check=True); print("film", sys.argv[2])
