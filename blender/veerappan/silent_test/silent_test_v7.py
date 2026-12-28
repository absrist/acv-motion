"""Version 7 of the silent test (PC, 28 Dec 2026): version 6, and every scene that is finished plays from its final clip, by itself. Same words, same length, same page.
Start it again whenever scenes are finished: it asks the render list what's done, takes those clips, and builds only the chapters that change.
  python silent_test_v7.py what                       which pictures would now come from final clips, and in which chapters
  python silent_test_v7.py parts                      the clips and the chapters that changed (the others are copied from version 6)
  python silent_test_v7.py join <out.mp4> | page <out.html> <name of the mp4 next to it> | sheets VI ..."""
import os, sys, json, shutil, subprocess, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
import silent_test_v6 as V6
from concurrent.futures import ThreadPoolExecutor
V5, T3, B, N, S = V6.V5, V6.T3, V6.B, V6.N, V6.S; V = os.path.dirname(HERE).replace("\\", "/") + "/"; O7 = S + "v7/"; CL7 = O7 + "clips/"; G = N.G; F = os.path.normpath(G + "../..").replace("\\", "/") + "/"
for d in (CL7, O7 + "parts", O7 + "sheets"): os.makedirs(d, exist_ok=True)
NEW6 = V6.NEW6; V6S = V6.SPLIT; rep = V5.rep
# ---- film code -> scene of the render list (checks/need_map.json), and a few that have another name there
MAP = json.load(open(HERE + "/checks/need_map.json", encoding="utf8")); MAP.update({"xcab": "CH12_S04_cab-with-men", "xin": "CH12_S03B_men-check-the-van", "xcomes": "CH12_S05_he-comes", "xfar": "CH12_S07_van-far", "fivewalk": "CH08_S03_5-men-on-the-road", "fivesit": "CH08_S04_made-to-sit", "dust": "CH09_S05b_letters-in-the-dust", "sheet7": "CH07_S08b_the-sheet"})
MACS = {"campday": "CH10_S01_camp-by-day", "teahill": "CH10_S16_tea-hill", "teahouse": "CH10_S17_guest-house", "lampout": "CH10_S21_lamp-out", "shed": "CH12_S01_shed", "selam": "CH12_S02_selam", "village": "CH12_S03_village-edge", "sunrise": "CH12_G_road-before-sunrise", "firstlight": "CH07_S03_camp-first-light", "gift": "CH07_S04_gift", "razor": "CH07_S05_razor", "press": "CH07_S07_press-table", "nextday": "CH07_S08_next-day", "answers": "CH07_S09_ground-for-4-answers", "camp6km": "CH09_S02_force-camp", "campwaits": "CH09_S04_camp-waits", "notebook": "CH09_S05_notebook", "ridge9": "CH09_S06_ridge", "trial9": "CH09_S07_courtroom", "emptypage": "CH09_S08_empty-page", "pressroom": "CH12_S09_press-room", "mic12": "CH12_S10_microphone", "chairs12": "CH12_S12_empty-chairs", "player16": "CH12_S16_player"}
MAP.update(MACS); FILE = {"CH12_S04_cab-with-men_v1": "CH12_S04_cab-with-men_v2"}      # the finished file has another number than the list
LAY = {"m1map2": [G + f"CH09 v1/Overlays/CH09_M1_{x}_v1.mov" for x in ("map-gajanur-kamagere_routes", "map-gajanur-kamagere_places", "25-august-2002_dates")], "map4": [G + f"CH04 v1/Overlays/{x}.mov" for x in ("CH04_S04_map-ramapura-meenyam_routes_v1", "CH04_S04_map-ramapura-meenyam_places_v1")]}
MAP["map4"] = "CH04_S04_map-ramapura-meenyam"
sys.argv, av = [sys.argv[0]], sys.argv; sys.path.insert(0, V); import render_queue_v1 as R; sys.argv = av; import re
base = lambda n: re.sub(r"_v\d+$", "", n); FIN = {}
for e in R.L:
    if R.state(e["name"])[1] != "done": continue
    f = f"{G}{e['folder']}/{FILE.get(e['name'], e['name'])}.mp4"
    if os.path.exists(f):
        for c, s in MAP.items():
            if s == base(e["name"]): FIN[c] = [f] + [x for x in LAY.get(c, []) if os.path.exists(x)]
FIN["TRACKHILLS"] = [G + "CH05 v1/CH05_S16_track-hills_v2.mp4"]; USED = set(T3.used(B.ORDER)); FIN = {c: L for c, L in FIN.items() if c in USED and [str(x) for x in N.MOV.get(c, [])] != L}
wc6 = T3.wc; T3.wc = lambda n: CL7 + (n if n.islower() else "T_" + n) + ".mp4" if n in FIN else wc6(n)
for c, L in FIN.items(): N.MOV[c] = L; N.TEST.discard(c); V5.OLDF.pop(c, None); V5.NEWF.pop(c, None)
CHANGED = [k for k in B.ORDER if any(c in FIN for c in T3.used([k]))]; B.PARTS, B.SHEETS = O7 + "parts", O7 + "sheets"
def stamp(k): return hashlib.md5(json.dumps([[s[:3] for s in T3.segs(k)], sorted((c, FIN[c], [os.path.getmtime(x) for x in FIN[c]]) for c in T3.used([k]) if c in FIN)]).encode()).hexdigest()
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "what":
        for k in B.ORDER: u = [x for x in T3.used([k]) if x in FIN]; u and print(k, ", ".join(f"{x} = {os.path.basename(FIN[x][0])}" for x in u))
    elif c == "part":
        k = sys.argv[2]; T3.render(k); open(B.PARTS + f"/{k}.txt", "w").write(stamp(k))
    elif c == "parts":
        with ThreadPoolExecutor(4) as ex:
            for n, r in ex.map(T3.make, sorted(FIN)): r and print(n, r, flush=True)
        todo = []
        for k in B.ORDER:
            p, q = f"{B.PARTS}/{k}.mp4", f"{V6.O6}parts/{k}.mp4"
            if k not in CHANGED:
                if not os.path.exists(p) or os.path.getmtime(p) < os.path.getmtime(q): shutil.copy2(q, p); print(k, "copied from version 6")
            elif not os.path.exists(p) or not os.path.exists(f"{B.PARTS}/{k}.txt") or open(f"{B.PARTS}/{k}.txt").read() != stamp(k): todo.append(k)
        with ThreadPoolExecutor(3) as ex: bad = [k for k, r in zip(todo, ex.map(lambda k: subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "part", k]).returncode, todo)) if r]
        print("PARTS DONE, built:", todo, "failed:", bad)
    else: T3.main()
    if c == "page":
        p = sys.argv[2]; t = open(p, encoding="utf8").read(); drawn = any(T3.label(s[2]) == "sketch" for k in B.X.PIC for s in T3.segs(k))
        for x, y in [("Veerappan: silent test v3, watch once", "Veerappan: silent test v7, watch once"), ("K='veerappan-silent-test-v3'", "K='veerappan-silent-test-v6'")] + ([] if drawn else [('<br>"sketch": only a drawing, not built yet.', "")]):      # the marks of version 6 stay: same words, same length
            assert x in t, x; t = t.replace(x, y)
        open(p, "w", encoding="utf8", newline="\n").write(t); print("page made right, sketches left:", drawn)
