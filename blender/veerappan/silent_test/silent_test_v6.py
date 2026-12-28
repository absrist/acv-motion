"""Version 6 of the silent test (PC, 28 Dec 2026, night): version 5 with the 5 scenes that were repaired after it: the march and the bus stop (real legs under long cloth), her voice (the hut's post is wood),
the night path and the last light (the shirt's hem, whole feet). Same words, same length. Nothing here is a full render.
  python silent_test_v6.py clips | sheets VI VII IX | parts | join <out.mp4> | page <out.html> <name of the mp4 next to it>
Other small films: `import silent_test_v6` first, then their own script: they get these clips."""
import os, sys, shutil, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
import silent_test_v5 as V5
from concurrent.futures import ThreadPoolExecutor
T3, B, N, S = V5.T3, V5.B, V5.N, V5.S; O6 = S + "v6/"; CL6 = O6 + "clips/"
for d in (CL6, O6 + "parts", O6 + "sheets"): os.makedirs(d, exist_ok=True)
NEW6 = {k: O6 + k for k in ("march", "bstop", "voice", "ygroup", "yout", "dust")}; NEW6.update(damf=O6 + "dam", fivewalk=O6 + "fivewalk5", fivesit=O6 + "fivesit5", sheet7=O6 + "sheet7"); wc5 = T3.wc
T3.wc = lambda n: CL6 + n + ".mp4" if n in NEW6 else wc5(n)
V5.NEWF.update(NEW6); [V5.OLDF.pop(k, None) for k in NEW6]; N.MOV.update({k: ["2:" + d] for k, d in NEW6.items()})
# ---- passages that were longer than their clip (the picture would have crawled or stood still) get a 2nd picture that we already have; 2 maps say the right day now
G = N.G; N.MOV.update({"campn2": [G + "CH05 v1/CH05_S01_camp-night_v2.mp4"], "m_heli3": [G + "CH10 final v2/Full graphics/CH10_S15_helicopters-map_" + x for x in ("plate_v3.mp4", "routes_v3.mov", "places_v5.mov", "dates_v3.mov")]})
B.X.STILL["sheet8"] = os.path.normpath(G + "../../03 Storyboard/Review sheets/Full-size check Mac/CH07_S08_next-day_v3_0384.png").replace("\\", "/")      # stands in for the 2nd angle on the typed sheet
rep = V5.rep
rep("IV", "Gopal's hoping", ("The next day, 12", "M:radio@0", 15), ("The Supreme Court has stopped", "M:supreme@15.5"), ("There's a word", "M:radio@10.4", 15))      # the hut stays over "Gopal's hoping"; on the news itself we see the court
rep("V", "Veerappan and", ("Veerappan and", "M:campn2@0", 1)); rep("V", "By one account, his", ("By one account, his", "M:desk@8"), ("He stays.", "M:lamp@0", 17))      # the lamp burns when he's praying
rep("VII", "Before they", ("Before they", "M:gift@4", 4), ("They parted", "M:firstlight@6", 3)); rep("VII", "Veerappan had", ("Veerappan had", "M:m_heli@0")); rep("VII", "16 November", ("16 November", "M:m_heli@14.6"))      # the medallion comes up on the goddess's name; then the 2 blankets
rep("VII", "He's thinner", ("He's thinner", "M:m_heli3@0.8*.7")); rep("VII", "Then Jakkur", ("Then Jakkur", "M:m_heli3@10")); rep("VII", "But his son", ("But his son", "M:nextday@0", 8), ("He was misunder", "M:sheet7@0!", "8b"))
rep("II", "So he'll", ("So he'll", "phone@.7"), ("He was too", "M:states@0")); rep("II", "Then his phone", ("Then his phone", "M:phoneh@0")); rep("II", "He calls"); N.MOV.update({"phoneh": [os.path.dirname(N.MOV["hut"][0]) + "/CH02_S01_telephone_hold_v2.mp4", G + "CH02 v1/Overlays/CH02_S01_calls_v1.mov"]})      # as in the approved timing draft: the 2 police forces on the map while he says it, then the phone with its counter
rep("III", "So who was", ("So who was", "M:p_pun@1")); rep("III", "And in 2012", ("And in 2012", "M:p_pun@11.3"))      # the 2007 page stays until the voice is in 2012
rep("IV", "Gopal has the", ("Gopal has the", "hutin@.25")); rep("IV", "31 August"); rep("V", "3 hostages", ("3 hostages", "m_camps0@.1"))      # 28 Dec: 2 maps showed the wrong day: "Gopal's first mission" weeks later, "Govindaraj freed, 16 Oct" on day 63
rep("VIII", "Let's assume", ("Let's assume", "M:farmpush@25")); N.OVER["VIII"] = [("Let's assume", 0, None, "D:CH08_S02_30-july-2000")] + N.OVER["VIII"]; rep("VIII", "It's a little", ("5 men step", "M:fivewalk@0!", 3)); rep("VIII", "They make the 5", ("They make the 5", "M:fivesit@0!", "3b")); rep("VIII", "Whoever sent", ("Whoever sent", "door@.3"), ('"The old house,"', "M:farmpeople@0!")); rep("VIII", "So, at gun", ("So, at gun", "S:five1", "21")); rep("VIII", "The ruling has it", ("Or by choice?", "S:five0", "21")); [D_.update(five1=O6 + "five1.png", five0=O6 + "five0.png") for D_ in (N.STILL, B.X.STILL)]      # 28 Dec: the 5 men on the road, in the order of the words. The date says ABOUT 8.30 PM, like the voice (the opening's layer said ABOUT 9 PM); "with rifles, without rifles" is now about these 5
rep("IX", "And in the for", ("And in the for", "M:notebook@0*.7", 5)); rep("IX", "From the next", ("From the next", "M:notebook@13.1*.7", 5), ("And he tries", "M:dust@0!", "5b")); rep("IX", "There was a let", ("There was a let", "M:notebook@30.9*.7", 5)); rep("IX", "The last pr", ("The last pr", "M:notebook@37.2*.65", 5))      # the notebook once, from start to end; a page falls shut on "leave that one closed"
# ---- every camera move gets to its point before the cut: the shot starts later in its clip, or plays a little faster (then the real scene gets fewer pictures)
rep("VI", "1993.", ("1993.", "M:BOARD@1.7", "5")); rep("VI", "Even Gopal", ("Even Gopal", "M:NEG2@2.4", "17")); rep("VI", "And number 3", ("And number 3", "M:OFFICE@1.6", "23"))      # the light wipes his photo out; the light goes out after "killer"; inside the office before the cut
rep("VI", "And why not a", ("And why not a", "M:CIN@3", "32")); rep("VI", "They'd talked", ("But Rajkumar was at", "farmn@.6"))      # from the padlock up to the empty, lit board on "Rajinikanth"; the farm on "at his farm"
rep("VI", "And before he", ("And before he", "M:EAT@4.6", "40")); rep("VI", "The governments did", ("The governments did", "M:camp6km@14.5", "42")); rep("VI", "Then 3", ("Then 3", "M:HUTDOOR@4.4", "45")); rep("VI", "Rajkumar's sons", ("Rajkumar's sons", "M:carv2@1.6", "55"))
rep("VI", "So he takes", ("So he takes", "M:nightwalk@9.8!"))      # him, led away: not the same cassette a 3rd time
rep("VIII", "September 2018", ("September 2018", "M:GATE@2.4", "12")); rep("VIII", "And the cass", ("And the cass", "M:DUST@2.9", "15")); rep("VIII", "It never reached"); rep("VIII", "Rajkumar never", ("Rajkumar never", "M:WITNESS@1.5", "16"))      # 1 move over both lines: the clean shape in the dust, where the cassette lay; the light leaves the witness box
rep("IX", "Karnataka's Chief", ("Karnataka's Chief", "M:PHONE@5")); rep("IX", "Then he's in", ("Then he's in", "M:camp6km@25", "2")); rep("IX", "The camp's still")      # the bus goes by far behind the camp that waits
rep("IX", "They find", ("They find", "M:ridge9@0*1.3", "6")); rep("IX", "Who fired", ("Who fired", "M:ridge9@13.7*1.3", "6")); rep("IX", "A few hun", ("A few hun", "M:ridge9@28.8*1.3", "6")); rep("IX", "He'd marked", ("He'd marked", "M:emptypage@0*1.65", "8"))
rep("X", "", ("", "M:campday@3.2", "1")); rep("X", "She'd never", ("She'd never", "M:SLATE@1.2*1.15", "5")); rep("X", "A meeting", ("A meeting", "M:teahill@3.6", "16"))
rep("XI", "Around the", ("Around the", "S:stop4=", "6")); rep("XI", "Bus cond", ("Bus cond", "M:BUSSTOP@0.3*2.2", "6"), ("Some of them", "S:stop4=", "6"))      # first the 4 men, then their 4 things on the 4 words, then the men again with the label POLICE
rep("XII", "The police chief didn", ("The police chief didn", "M:mic12@3.5!", "10")); rep("XII", "The police had", ("The police had", "M:sunrise@0", "G"))
N.OVER["IX"] = [(r[0], r[1], 9.5, r[3]) if "10-km" in r[3] else r for r in N.OVER["IX"]]      # 28 Dec: the label "10 km to Gajanur" stood 6 seconds on black
rep("VI", "1 evening", ("1 evening", "M:PLAYER@0!", "13"))      # 28 Dec, noon, the user about the dancing shadow: "Does it add any weight to the story?" It doesn't: the voice tells it, the player and the fire stay
HOLD = {"IX": 3.0, "XII": 8.0}; tm_, len_ = B.timed, B.F.length      # 2 endings that need silence: the empty page, and the empty player on the road
SPLIT = {"VI": ["But Rajkumar was at his farm."], "VIII": ["Or by choice?"]}      # a cut in the middle of a line: the line becomes 2
def timed6(k):
    B.F.length = len_; T = list(tm_(k)); B.F.length = lenh; T += [(T[-1][1], T[-1][1] + HOLD[k], None, T[-1][3])] if k in HOLD else []
    for q in SPLIT.get(k, []):
        i = next(i for i, x in enumerate(T) if x[2] and " " + q in x[2]); a, b, t, sec = T[i]; j = t.index(q); m = a + (b - a) * len(t[:j].split()) / len(t.split()); T[i:i + 1] = [(a, m, t[:j].strip(), sec), (m, b, t[j:], sec)]
    return T
lenh = lambda k: len_(k) + HOLD.get(k, 0)
B.timed = timed6; B.F.length = lenh
B.X.PIC.update({k: [r[:2] for r in v] for k, v in V5.NEW.items()}); N.NUM.update({k: [r[2] if len(r) > 2 else None for r in v] for k, v in V5.NEW.items()})
B.PARTS, B.SHEETS = O6 + "parts", O6 + "sheets"; CHANGED = ["II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "clips":
        for k in sys.argv[2:] or NEW6: print(V5.clip(k), flush=True)
    elif c == "part": T3.render(sys.argv[2])
    elif c == "parts":
        for k in B.ORDER:
            if k not in CHANGED: shutil.copyfile(V5.O5 + f"parts/{k}.mp4", B.PARTS + f"/{k}.mp4")
        with ThreadPoolExecutor(3) as ex: bad = [k for k, r in zip(CHANGED, ex.map(lambda k: subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "part", k]).returncode, CHANGED)) if r]
        print("PARTS DONE, failed:", bad)
    else: T3.main()
    if c == "page":      # 28 Dec: the page of v3 is the pattern, so its title, its memory (place and marks) and its words are made right for this version
        p = sys.argv[2]; t = open(p, encoding="utf8").read(); drawn = any(T3.label(s[2]) == "sketch" for k in B.X.PIC for s in T3.segs(k))
        for x, y in [("Veerappan: silent test v3, watch once", "Veerappan: silent test v6, watch once"), ("K='veerappan-silent-test-v3'", "K='veerappan-silent-test-v6'")] + ([] if drawn else [('<br>"sketch": only a drawing, not built yet.', "")]):
            assert x in t, x; t = t.replace(x, y)
        open(p, "w", encoding="utf8", newline="\n").write(t); print("page made right, sketches left:", drawn)
