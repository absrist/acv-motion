"""Version 5 of the silent test (PC, 27 Dec 2026, night): same words and length as version 4; in it now: all shots with people (the user's yes of 27 Dec, 15:14, 17:35, 18:12, 18:19), the opening road and the
police truck standing the same way, and the pictures changed early after their words of 19:22 ("consider how I might ask you to change things. So you do them early"). Nothing here is a full render.
  python silent_test_v5.py plan [Part ...] | clips | sheets [Part ...] | parts | join <out.mp4> | page <out.html> <name of the mp4 next to it>
As a module: `import silent_test_v5 as V5` gives the new clip codes (V5.NEWF) to other small films. Rows, clips and layers as in build_silent_test_v3.py / v3_pictures.py."""
import os, re, sys, glob, shutil, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
import build_silent_test_v3 as T3
from concurrent.futures import ThreadPoolExecutor
B, N = T3.B, T3.N; F, G, S = B.F, N.G, N.S; AM = S + "am/"; O5 = S + "v5/"; CL = O5 + "clips/"; wc0 = T3.wc; REN = N.REN
for d in (CL, O5 + "parts", O5 + "sheets"): os.makedirs(d, exist_ok=True)
# ---- small previews: folder with f_XXXX.png (the numbers are the scene's own frames), frames at which the picture jumps
NEWF = {"prints7": S + "prints/mv4", "damf": S + "damf/mv", "voice": S + "voice/mv", "m1plate": S + "m9/mv", "mirror2": S + "shirt/mvR", "mobile2": S + "shirt/mvP", "dance": S + "dance/mv3", "campv2": S + "guns/mv", "march": S + "march/mv", "tape": S + "tape/mv", "carv2": S + "car/mvC", "cargov2": S + "car/mvG", "fire7": S + "crk/F", "boxes7": S + "crk/B",
        "bstop": S + "bus/mvS2", "bin": S + "bus/mvI2", "bpass": S + "bus/mvP2", "sixa": S + "six/A", "fourb": S + "six/B", "sixthc": S + "six/C"}
OLDF = {**{k: AM + f"film2/{k}.mp4" for k in ("xcab", "xin", "xcomes", "xmirror", "xwait", "xshuta", "xleaveb", "xfar", "xroad", "xfire")}, **{k: AM + f"film7/{k}.mp4" for k in ("ycamera", "yout", "ygroup", "ycrop", "yguest", "ytorch")}}
T3.wc = lambda n: CL + n + ".mp4" if n in NEWF else OLDF[n] if n in OLDF else wc0(n)
for k in NEWF: N.MOV[k] = ["2:" + NEWF[k]]
for k in OLDF: N.MOV[k] = ["2:" + OLDF[k]]
N.TEST.update(set(NEWF) | set(OLDF))
ROAD = REN + "INTRO_S07_road_v2/INTRO_S07_v2_final.mp4"; road = os.path.exists(ROAD)
N.MOV.update({"farmpush": [G + "Cold open v1/INTRO_S02_gajanur_farm_push_v1.mp4"], "tvblue": [G + "CH06 v1/CH06_S11_street-in-blue_v1.mp4"], "xlookf": [G + "CH12 v1/CH12_S03B_men-look-inside_v1.mp4"], "mapoct": [G + "CH10 final v2/Plates/CH10_S11a_govindaraj-freed_plate_v2.mp4", G + "CH06 v1/Overlays/CH06_S38_sathyamangalam_places_v1.mov"]})
if road: N.MOV["roadf"] = [ROAD]
N.MOV["m1map2"] = [CL + "m1plate.mp4"] + [G + f"CH09 v1/Overlays/CH09_M1_{x}_v1.mov" for x in ("map-gajanur-kamagere_routes", "map-gajanur-kamagere_places", "25-august-2002_dates")]      # the teal map: plate and its 3 layers
B.X.STILL.update({"stop4": G + "CH11 v1/CH11_S06_bus-stop-wide_4K_v2.png", "vandark": G + "CH12 v1/CH12_S08_when-its-quiet_4K_v1.png", "cloth": G + "ENDING v1/ENDING_S05_earth-in-a-cloth_4K_v2.png", "cloth0": G + "ENDING v1/ENDING_S06b_cloth-empty_4K_v2.png"})
# ---- lines whose sentences get their own picture
L12 = F.P["XII"]; a12 = next(i for i, x in enumerate(L12) if x[1] and x[1].startswith("Monday, 18")); b12 = next(i for i, x in enumerate(L12) if x[1] and x[1].startswith("And Veerappan.")); T0 = B.timed
NEWWORDS = {"2 reports have a truck across the road.": "1 report has a truck across the road. Another has it parked at the side."}      # the old line was wrong (27 Dec, 16:30); in its time, the script itself is corrected at the rewrite
def timed(k):
    out = []
    for i, (q, e, x, s) in enumerate(T0(k)):
        if x is None or not ((k == "XII" and a12 <= i <= b12) or (k == "VII" and x.startswith("Fans light"))): out.append((q, e, x, s)); continue
        p = re.split(r"(?<=[.?!])\s+(?=[A-Z0-9])", x); w = [len(z.split()) for z in p]; t = q
        for z, n in zip(p, w): u = t + (e - q) * n / sum(w); out.append((t, u, NEWWORDS.get(z, z), s)); t = u
    return out
B.timed = timed
# ---- the rows that change
NEW = {k: list(v) for k, v in N.NEW.items()}
def rep(k, first, *rows): i = [j for j, r in enumerate(NEW[k]) if r[0] == first]; assert len(i) == 1, (k, first, len(i)); NEW[k][i[0]:i[0] + 1] = list(rows)
if road: rep("Open", "he'd get into", ("he'd get into", "M:roadf@0!"))
rep("VI", "Then a mag", ("Then a mag", "M:ycamera@0!", "6")); rep("VI", "He likes", ("He likes", "M:ycamera@7.2!", "8")); rep("VI", "1996.", ("1996.", "M:tvblue@0", "11")); rep("VI", "1 evening", ("1 evening", "M:dance@1!", "13"))
rep("VI", "By then", ("By then", "M:campv2@0.0*.03", "18")); rep("VI", "But in December", ("But in December", "M:campv2@0", "19")); rep("VI", "That's not a small", ("That's not a small", "M:march@1!", "24")); rep("VI", "It got huge")
rep("VI", "14 October", ("14 October", "M:mapoct@.5!", "38")); rep("VI", "2 days later", ("2 days later", "M:yout@0!", "39")); rep("VI", "The governments did", ("The governments did", "M:camp6km@20", "42")); rep("VI", "But he gives", ("But he gives", "M:tape@0!", "48"))
rep("VI", "Rajkumar's sons", ("Rajkumar's sons", "M:carv2@0", "55")); rep("VI", "He leaves", ("He leaves", "M:cargov2@0!", "57")); rep("VI", "And still", ("And still", "M:cargov2@10!", "59"))
rep("VI", "She answers", ("She answers", "M:voice@0.8!", "46"))      # her voice makes rings on the water in his tumbler
NEW["VII"][0] = ("", "M:ygroup@0!", "1"); rep("VII", "Fans light", ("Fans light", "M:fire7@1!", "6"), ("His wife sends", "M:boxes7@1!", "6")); rep("VII", "She warned", ("She warned", "M:lamp@0")); rep("VII", "But 1 of the", ("But 1 of the", "M:ygroup@4", "1"))
rep("VIII", "So here's", ("So here's", "M:farmpush@12", "11")); rep("VIII", "The local")      # the farm and the village round it, without the labels of that night
rep("IX", "H. Nag", ("H. Nag", "M:ycrop@0!", "1")); rep("IX", "He's been warn"); rep("IX", "He's just"); rep("IX", "He stops", ("Veerappan's walk", "M:bstop@1!", "2b"), ("A member of the", "M:bin@1!", "2c"), ("Keep your lights", "M:bpass@1!", "2d")); rep("IX", "He'd come to B", ("He'd come to B", "M:yguest@0!", "3"))
rep("IX", "Sunday, 25", ("Sunday, 25", "M:m1map2@0", "M1")); rep("XI", "First, they", ("First, they", "M:mirror2@0", "10")); rep("XI", "13 October", ("13 October", "M:mobile2@0!", "16")); rep("End", "It's Moolakadu", ("It's Moolakadu", "M:damf@0", "2"))      # the map in teal, his uniform, his torch, the lake mud
rep("IX", "Then it's", ("Then it's", "M:sixa@1!", "4b")); rep("IX", "4 of them", ("4 of them", "M:fourb@1!", "4c")); rep("IX", "Sunday, 8", ("Sunday, 8", "M:sixthc@1!", "4d"))
rep("X", "And he comes", ("And he comes", "M:ytorch@0!", "18")); rep("XI", "Around the", ("Around the", "M:BUSSTOP@0!", "6")); rep("XI", "Bus cond", ("Bus cond", "S:stop4=", "6"))
rep("End", "At the", ("At the", "S:cloth~.64,.60,.66>.50,.49,.92", "5")); rep("End", "An old", ("An old", "M:prints7@0", "6")); rep("End", "Nothing, they", ("Nothing, they", "S:cloth0~.50,.49,.92>.50,.49,.92", "5"))      # the same frame, empty
i, j = (next(n for n, r in enumerate(NEW["XII"]) if r[0] == w) for w in ("Next to him", "1 of them had")); NEW["XII"][i:j] = [("The driver", "M:xcab@0", "4"), ("2 men come", "M:xin@1.7!", "3"), ("They get in", "M:xlookf@0", "3"), ("Then Veer", "M:xcomes@1.0!", "5"), ("But he doesn", "M:xmirror@0", "5"), ("4 men get in", "M:xshuta@0.5!", "5"),
    ("On the way", "M:xleaveb@0!", "5"), ("You've seen", "M:roadf@0!" if road else "M:xroad@0!"), ("Now we know", "M:xwait@0!", "6"), ("This is what", "M:xfar@0!", "7"), ("Then the men", "M:xfire@0!", "8"), ("When it's quiet", "S:vandark~.50,.50,1>.50,.51,.95", "7")]
B.X.PIC.update({k: [r[:2] for r in v] for k, v in NEW.items()}); N.NUM.update({k: [r[2] if len(r) > 2 else None for r in v] for k, v in NEW.items()})
# ---- dates and labels
N.OVER["VI"] += [("14 October", 0, None, "D:CH06_S38_14-october"), ("2 days later", 0, None, "D:CH06_S39_16-october")]
N.OVER["XI"] = [o for o in N.OVER["XI"] if o[0] != "Bus cond"] + [("Some of them", 0, None, "L:CH11_S06_police-x2_typed")]
q_ = {x[2]: x[0] for x in timed("XII") if x[2]}; at = lambda s: next(v for k, v in q_.items() if k.startswith(s)); quiet = at("When it's quiet")
ov = [("Monday, 18", 0, None, "D:CH12_S03_18-october-2004"), ("Next to him", .6, None, "L:CH12_S04_the-officers-account_typed"), ("It's near", 0, at("Around 10.40") - at("It's near") - .1, "D:CH12_S06_10-15-pm"), ("Around 10.40", 0, None, "D:CH12_S06_10-40-pm"), ("This is what", 0, None, "D:CH12_S07_10-50-pm"), ("Then the men", 0, 3.5, "D:CH12_S07_10-50-pm"), ("When it's quiet", 0, None, "D:CH12_S07_11-10-pm")]
for l, who, say, x in (("But in his account", "THE POLICE CHIEF", "The gang fired first.", ".26"), ("The grenade came", "THE OFFICER IN THE VAN", "The grenade came first.", ".74")): ov += [(l, .1, quiet - at(l) - .3, f"Y:{who}|{x}|.80|22|m"), (l, .6, quiet - at(l) - .8, f"Y:{say}|{x}|.86|40|m|E")]
keep = [o for o in N.OVER["XII"] if not (o[0].startswith(("Monday", "Next to", "It's near", "Around 10", "Either way", "This is what", "The police chief has", "The grenade came")))]; N.OVER["XII"] = ov + keep
CHANGED = (["Open"] if road else []) + ["VI", "VII", "VIII", "IX", "X", "XI", "XII", "End"]
B.PARTS, B.SHEETS = O5 + "parts", O5 + "sheets"
def clip(k):
    """a working clip from a folder of preview pictures; a picture that wasn't rendered is worked out from its neighbours"""
    fr = [f for f in sorted(glob.glob(NEWF[k] + "/f_*.png")) if os.path.getsize(f)]; o = T3.wc(k)
    if not fr: return k + " NO FRAMES"
    if os.path.exists(o) and os.path.getmtime(o) > max(map(os.path.getmtime, fr)): return k + " there"
    nr = [int(os.path.basename(f)[2:6]) for f in fr]; last = nr[-1] + (nr[-1] - nr[-2]) - 1; t = o + ".txt"; open(t, "w").write("".join(f"file '{f}'\nduration {(b - a) / 24:.7f}\n" for f, a, b in zip(fr, nr, nr[1:] + [last + 1])) + f"file '{fr[-1]}'\n")
    mid = "" if nr[1] - nr[0] == 1 else "minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,"
    r = subprocess.run([B.FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", t, "-vf", f"{mid}tpad=stop_mode=clone:stop=30,fps=24,trim=end_frame={last},setpts=N/24/TB,scale=1040:586:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p", "-r", "24", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-bf", "0", "-g", "12", "-threads", "3", "-colorspace", "bt709", o], capture_output=True, text=True); return f"{k} {len(fr)} pictures, {round(T3.length(k) * 24)} of {last} frames {r.stderr[:200]}"
def clips(only=None):
    with ThreadPoolExecutor(4) as ex:
        for x in ex.map(clip, [k for k in NEWF if not only or k in only]): print(x, flush=True)
        if only: return
        rest = [n for n in T3.used(CHANGED) if n not in NEWF and n not in OLDF]
        for n, r in ex.map(T3.make, rest):
            if r: print(n, r, flush=True)
    print("CLIPS DONE")
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "clips": clips(set(sys.argv[2:]) or None)
    elif c == "part": T3.render(sys.argv[2])
    elif c == "parts":
        for k in B.ORDER:
            if k not in CHANGED: shutil.copyfile(S + f"v3/parts/{k}.mp4", B.PARTS + f"/{k}.mp4")
        L = sys.argv[2:] or CHANGED
        with ThreadPoolExecutor(3) as ex: bad = [k for k, r in zip(L, ex.map(lambda k: subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "part", k]).returncode, L)) if r]
        print("PARTS DONE, failed:", bad)
    else: T3.main()
