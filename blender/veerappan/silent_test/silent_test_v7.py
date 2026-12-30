"""Version 7 of the silent test (PC, 28 Dec 2026): version 6, and every scene that is finished plays from its final clip, by itself. Same words, same length, normal subs (whole line, soft fade).
Start it again whenever scenes are finished: it asks the render list what's done, takes those clips, and builds only the chapters that change.
  python silent_test_v7.py what                       which pictures would now come from final clips, and in which chapters
  python silent_test_v7.py parts                      the clips, and every chapter that changed (JOBS=6: 6 at the same time)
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
    if R.state(e["name"])[1] != "done" or e["name"] in ("CH07_S08b_the-sheet_v1",): continue      # the sheet v1 is too soft: only v2 (31 Dec)
    f = f"{G}{e['folder']}/{FILE.get(e['name'], e['name'])}.mp4"
    if os.path.exists(f):
        for c, s in MAP.items():
            if s == base(e["name"]): FIN[c] = [f] + [x for x in LAY.get(c, []) if os.path.exists(x)]
FIN["TRACKHILLS"] = [G + "CH05 v1/CH05_S16_track-hills_v2.mp4"]; USED = set(T3.used(B.ORDER)) | {"emptyhouse", "emptytag", "letter", "COWS2", "LAMP"}      # only V9 and the timeline use these (even_v1.PLACE)
FIN = {c: L for c, L in FIN.items() if c in USED and [str(x) for x in N.MOV.get(c, [])] != L}
PV = "S:/ACViO/Veerappan - The Man The Forest Hid/03 Storyboard/Review sheets/"; NEWPV = {"voice": PV + "CH06_S46_rings-in-his-tumbler_move_preview_v4.mp4"}      # newer previews of scenes that still wait
NEWPV = {c: f for c, f in NEWPV.items() if c not in FIN and os.path.exists(f)}
wc6 = T3.wc; T3.wc = lambda n: CL7 + (n if n.islower() else "T_" + n) + ".mp4" if n in FIN or n in NEWPV else wc6(n)
for c, f in NEWPV.items(): N.MOV[c] = [f]; V5.OLDF.pop(c, None); V5.NEWF.pop(c, None)
for c in NEWPV: r = T3.make(c)[1]; r and print("new preview", c, r, flush=True)
for c, L in FIN.items(): N.MOV[c] = L; N.TEST.discard(c); V5.OLDF.pop(c, None); V5.NEWF.pop(c, None)
# finals that are the same scene, but evenly slower than the preview the film was cut with (the Mac made them as long as their words, 28 Dec): pictures of that preview. The rough film plays them at the preview's pace, so that
# every second in a film code still means the same moment; the Premiere timeline takes the final itself and counts with the factor (premiere_timeline_v1.source)
EVEN = {"notebook": 984, "answers": 720, "razor": 384, "emptypage": 528, "ridge9": 864, "BUSSTOP": 240, "SLATE": 288}
for c, w in EVEN.items():
    if c not in FIN: continue
    q = CL7 + "even_" + c + ".mp4"; f = FIN[c][0]
    for old in (CL7 + c + ".mp4", CL7 + "T_" + c + ".mp4"):      # a working clip from before the scene stood in EVEN (it has the final's own pace): away with it, or the timeline stops too early (30 Dec, the empty page)
        if os.path.exists(old) and int(__import__("cv2").VideoCapture(old).get(7)) != w: os.replace(old, old[:-4] + "_before-even.mp4")
    if not os.path.exists(q) or os.path.getmtime(q) < os.path.getmtime(f):
        import cv2; n = int(cv2.VideoCapture(f).get(7)); o = CL7 + f"even_{c}_{os.getpid()}.mp4"; r = subprocess.run([B.FF, "-v", "error", "-y", "-i", f, "-an", "-vf", f"setpts=PTS*{w}/{n},fps=24,scale=1280:720", "-frames:v", str(w), "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-pix_fmt", "yuv420p", o], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-300:]; os.replace(o, q); print("even pace", c, n, "->", w, flush=True)
    N.MOV[c] = [q] + FIN[c][1:]
CHANGED = [k for k in B.ORDER if any(c in FIN for c in T3.used([k]))]; B.PARTS, B.SHEETS = O7 + "parts", O7 + "sheets"
# ---- normal subs (user, 28 Dec, 12:28: "instead of using the type writer style of showing the subs, just make a fade in and fade out. Just like normal subs. I will record with it"): the whole line at once, under the picture,
# up to half a second before it's spoken (a reader needs that), 0.2 s in and 0.2 s out
SUBFONT, SUBSIZE, FADE, LEAD, SUBS_V = "C:/Windows/Fonts/seguisb.ttf", 36, .20, .25, "subs 1"
def rows(x, f, w):
    """1 row if it fits, else 2 even rows, broken after a comma or a full stop where that's nearly as even; else 3"""
    if f.getlength(x) <= w: return [x]
    q = x.split(" "); C = []
    for i in range(1, len(q)):
        a, b = " ".join(q[:i]), " ".join(q[i:]); m = max(f.getlength(a), f.getlength(b))
        if m <= w: C.append((m - (260 if a[-1] in ".!?:" else 160 if a[-1] == "," else 0), a, b))
    return list(min(C)[1:]) if C else B.wrap(x, f, w)
def subtimes(k):
    """[(comes, is gone, words)] in seconds of the chapter"""
    X = B.timed(k); D = X[-1][1]; o = []; come = {}
    for i, x in enumerate(X):
        if x[2]: g = 0 if i and X[i - 1][2] else x[0] - (X[i - 1][0] if i else 0); come[i] = max(0, x[0] - (LEAD if i and X[i - 1][2] else min(.55, .6 * g)))
    for i, x in enumerate(X):
        if x[2]: n = X[i + 1] if i + 1 < len(X) else None; o.append((come[i], come[i + 1] if n and n[2] else min(D, x[1] + (min(.6, .4 * (n[1] - n[0])) if n else 0)), B.clean(x[2])))
    return o
def subs7(k):
    import numpy as np; from PIL import Image, ImageDraw
    L = subtimes(k); im = {}; h = B.HH - B.PH
    def pic(i):
        if i not in im:
            f = B.ImageFont.truetype(SUBFONT, SUBSIZE); R = rows(L[i][2], f, 1180); st = 46
            if len(R) > 2: f = B.ImageFont.truetype(SUBFONT, 31); R = rows(L[i][2], f, 1200); st = 40
            p = Image.new("L", (B.W, h), 0); d = ImageDraw.Draw(p); y = h / 2 - (len(R) - 1) * st / 2
            for r in R: d.text((B.W / 2, y), r, font=f, fill=255, anchor="mm"); y += st
            im.clear(); im[i] = np.asarray(p).astype(np.float32)[..., None] / 255 * np.float32([238, 243, 244])
        return im[i]
    c = [0]
    def put(fr, t):
        while c[0] < len(L) and t >= L[c[0]][1]: c[0] += 1
        if c[0] < len(L) and t >= L[c[0]][0]: a, b, _ = L[c[0]]; q = min(1, (t - a) / FADE + .1, (b - t) / FADE); q = q * q * (3 - 2 * q); fr[B.PH:] = np.maximum(fr[B.PH:], (pic(c[0]) * q).astype(np.uint8))
    return put
import inspect; src = inspect.getsource(T3.render); a = src.index("        while j > 0 and T[j][2] is None: j -= 1\n"); b = src.index("        s = int(n / FPS)\n"); src = src[:a] + "        SUBS(fr_, t)\n" + src[b:]; src = src.replace("def render(k):\n", "def render(k):\n    SUBS = subs7(k)\n", 1); T3.subs7 = subs7; exec(compile(src, "render with normal subs", "exec"), T3.__dict__)
def stamp(k): return hashlib.md5(json.dumps([SUBS_V, [s[:3] for s in T3.segs(k)], sorted((c, FIN[c], [os.path.getmtime(x) for x in FIN[c]]) for c in T3.used([k]) if c in FIN)]).encode()).hexdigest()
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
            p = f"{B.PARTS}/{k}.mp4"
            if not os.path.exists(p) or not os.path.exists(f"{B.PARTS}/{k}.txt") or open(f"{B.PARTS}/{k}.txt").read() != stamp(k): todo.append(k)
        with ThreadPoolExecutor(int(os.environ.get("JOBS", "3"))) as ex: bad = [k for k, r in zip(todo, ex.map(lambda k: subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "part", k]).returncode, todo)) if r]
        print("PARTS DONE, built:", todo, "failed:", bad)
    else: T3.main()
    if c == "page":      # its own memory (place and marks), a jump to every chapter, and a countdown for recording: 3, 2, 1, then it plays
        p = sys.argv[2]; t = open(p, encoding="utf8").read(); drawn = any(T3.label(s[2]) == "sketch" for k in B.X.PIC for s in T3.segs(k))
        for x, y in [("Veerappan: silent test v3, watch once", "Veerappan: silent film V7"), ("K='veerappan-silent-test-v3'", "K='veerappan-silent-test-v7'"),
            ("Watch it once, in one go. It starts again where you stopped.<br>", "<b>To record:</b> start Audacity, then click <b>Record</b> below (or press <b>R</b>). It counts 3, 2, 1 and plays.<br><b>To watch:</b> Space starts and stops it. It starts again where you stopped.<br><br>"),
            ("Space starts and stops it. <b>F</b> is full screen.", "<b>F</b> is full screen."),
            ('<div id="bar">', '<div id="count" aria-live="assertive"></div>\n<div id="bar"><button class="main" id="r">Record: 3, 2, 1 (R)</button><select id="ch" aria-label="Jump to a chapter"></select>'),
            ("#toast.on{opacity:1}", "#toast.on{opacity:1}\n#count{position:absolute;inset:0;display:none;align-items:center;justify-content:center;font:600 150px/1 'Segoe UI',sans-serif;color:#ffd49a;background:#000a;pointer-events:none}\nselect{font:inherit;padding:8px 10px;border:1px solid #397f78;border-radius:4px;background:#12201e;color:#f2f0e9}"),
            ("\nshow();\n", """
const ch=document.getElementById('ch');ch.innerHTML='<option value="">Go to chapter</option>'+P.map((p,i)=>'<option value="'+i+'">'+f(p[0])+'  '+p[1]+'</option>').join('');ch.onchange=()=>{if(ch.value!==''){v.pause();v.currentTime=P[+ch.value][0];toast(P[+ch.value][1]);ch.value='';ch.blur();save()}};
let ct=0,rc=false;v.addEventListener('pause',()=>{if(!rc)v.controls=true});function rec(){rc=true;v.controls=false;const e=document.getElementById('count');document.getElementById('wrap').appendChild(e);clearInterval(ct);v.pause();document.getElementById('hint').hidden=true;document.getElementById('r').blur();let n=3;e.textContent=n;e.style.display='flex';marks.push({t:v.currentTime,k:'RECORDED from here',n:Date.now()});marks.sort((a,b)=>a.t-b.t);show();ct=setInterval(()=>{n--;if(n>0)e.textContent=n;else{clearInterval(ct);e.style.display='none';v.play();rc=false}},1000)}
document.getElementById('r').onclick=rec;addEventListener('keydown',e=>{if(e.ctrlKey||e.altKey||e.metaKey||e.repeat)return;if(e.key.toLowerCase()==='r'){e.preventDefault();rec()}},true);
show();
""")] + ([] if drawn else [('<br>"sketch": only a drawing, not built yet.', "")]):
            assert t.count(x) == 1, (t.count(x), x[:60]); t = t.replace(x, y)
        open(p, "w", encoding="utf8", newline="\n").write(t); print("page made right, sketches left:", drawn)
