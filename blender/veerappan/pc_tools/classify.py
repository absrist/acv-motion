# the exact list for the user: every file of Veerappan's work on C: gets "go" (with a group) or "keep". Nothing is deleted here. Writes can_go.tsv
import os, re, json, collections, time, glob
D = os.path.dirname(os.path.abspath(__file__)); S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad"; M = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion"; V = M + "/blender/veerappan"; R = V + "/renders"; H = M + "/hf-veerappan"; F = "S:/ACViO/Veerappan - The Man The Forest Hid"
SRC = [p for p in json.load(open(D + "/sources.json"))]; FILES = {p.lower() for p in SRC if os.path.isfile(p)}; DIRS = [p.lower().rstrip("/") + "/" for p in SRC if os.path.isdir(p)]
FILES |= {(R + "/from_mac/CH10_S02_hills-at-night_v1_frames/f_0360.png").lower()}      # the held last picture of a scene, the Premiere timeline script reads it
BROAD = {(S + "/" + x + "/").lower() for x in "am cam eye five fq full heads night pv st v6 v8".split()} | {(V + "/silent_test/").lower(), (R + "/CH05_S01_camp-night_v2_frames/").lower()}
DIRS = [d for d in DIRS if d not in BROAD]
def used(p): q = p.lower(); return q in FILES or any(q.startswith(d) for d in DIRS)
# words named in scripts (for .blend files)
txt = ""
for r in (V, S):
    for d, ds, fs in os.walk(r):
        ds[:] = [x for x in ds if x not in ("renders", "__pycache__", "node_modules", "space")]
        for f in fs:
            if f.endswith((".py", ".sh")) and os.path.getsize(os.path.join(d, f)) < 2e6: txt += open(os.path.join(d, f), encoding="utf8", errors="ignore").read() + "\n"
named = set(re.findall(r"[\w\-]+\.blend", txt)); vtxt = ""
for d, ds, fs in os.walk(V):
    ds[:] = [x for x in ds if x not in ("renders", "__pycache__")]
    for f in fs:
        if f.endswith((".py", ".sh")): vtxt += open(os.path.join(d, f), encoding="utf8", errors="ignore").read() + "\n"
vnamed = set(re.findall(r"[\w\-]+\.blend", vtxt)) | {x + ".blend" for x in re.findall(r"renders/([\w\-]+)[\"']", vtxt)}
GO, KEEP = [], []; now = time.time()
def go(g, p, z): (KEEP.append(("read by the rough film or a script", p, z)) if used(p) else GO.append((g, p, z)))
def walk(r):
    for d, ds, fs in os.walk(r):
        for f in fs:
            p = os.path.join(d, f).replace("\\", "/")
            try: yield p, os.path.getsize(p), os.path.getmtime(p)
            except OSError: pass
# --- 1 to 3: pictures of finished scenes
ok = {(q[0]): q[1] for q in json.load(open(D + "/masters_read.json")) if q[1] == q[2] and not q[3]}; FR = json.load(open(D + "/frames.json")); sub = set()
NEW = {"CH05_S13_tap_v1", "CH12_F_two-stacks_v1", "CH06_A_desk_v1", "CH08_C_court-office_v1", "CH08_A_slips_v1", "CH05_S01_camp-night_v1", "CH02_S08_tent-in-white_v1", "CH07_S01_path-at-night_v9_pieces"}
MAKE = ("INTRO_S04b_farm-people_v1_post16", "CH07_S02_day-108_walk_v2_frames", "CH07_S02_day-108_walk_v2_frames_clean", "INTRO_S04b_farm-people_v1_frames", "INTRO_S04b_farm-people_v1_graded", "INTRO_S07_road_v2", "CH03_S03_forest-road_v2_frames", "CH08_G_list_v1_frames")
for r in FR:
    good = r.get("mov") in ok and r["n"] == r.get("mov_n") and r["gap"] == 0 and all(x is not None and x < .7 for x in r["mov_diff"])
    g = "1 pictures of finished scenes, a clean master is on S:" if good else "2 pictures of old versions, replaced" if r["base"] in NEW or r["name"] in NEW or "before-folds" in r["name"] or r["name"].endswith("_frames_1-96") else "3 pictures of 5 more finished scenes, their masters are made now" if r["name"] in MAKE else None
    sub.add(r["dir"].lower())
    for p, z, t in walk(r["dir"]):
        if g is None: KEEP.append(("small, open or needed pictures", p, z))
        else: go(g, p, z)
# --- 4: old scene files
OLD = "CH12_S05_he-comes_v1 CH07_S02_day-108_walk_v1 CH05_S09_search_v1 CH05_S09_search_v2 CH05_S08_lantern_v1 CH05_S08_lantern_v2 CH05_S08_lantern_v3 CH12_S08_police-fire_v1 CH12_S06_police-wait_v1 CH05_S12_gopinatham-roofs_v1 CH05_S12_gopinatham-roofs_v2 CH05_S13_tap_v1 CH05_S13_tap_v2 CH05_S13_tap_v3 CH05_S13_tap_v4 CH05_S16_track-hills_v1 CH04_S12_stream_v1 CH05_S01_camp-night_v1 CH07_S16_runway_v3 CH07_S16_runway_v4_white CH07_S16_runway_v5_close CH05_S04_farm-day_v1 CH06_A_desk_v1 CH08_C_court-office_v1 CH08_A_slips_v1 CH12_F_two-stacks_v1".split()
fin = open(D + "/final_groups.json").read() if os.path.exists(D + "/final_groups.json") else ""
Q = F + "/05 Videos/Blender/Queue VI to the Ending/"; L = {e["name"] for e in json.load(open(V + "/render_queue_27dec.json", encoding="utf8"))}
for e in os.scandir(R):
    if e.is_file():
        p = e.path.replace("\\", "/"); z = e.stat().st_size; b = e.name.split(".blend")[0]
        if e.name.endswith(".blend1") or (b in OLD and e.name not in vnamed): go("4 old scene files and Blender's own backups", p, z)
        else: KEEP.append(("newest scene files", p, z))
for p, z, t in walk(R + "/final"):
    n = os.path.basename(p); b = n.split(".blend")[0]; q = p[len(R) + 7:]
    if q.split("/")[0] in ("before_folds", "before_glow", "before_road") or n.endswith(".blend1"): go("4 old scene files and Blender's own backups", p, z)
    elif "/" in q: KEEP.append(("packed scenes (second copy of S:)", p, z))
    elif n.endswith(".blend") and b in L and os.path.exists(Q + "claims/" + b + "/skip.txt") and n not in vnamed: go("4 old scene files and Blender's own backups", p, z)
    elif n.endswith(".blend") and b not in L and b != "CH08_A_slips_v2" and n not in vnamed: go("4 old scene files and Blender's own backups", p, z)
    else: KEEP.append(("packed scenes (second copy of S:)", p, z))
for p, z, t in walk(R + "/fire_vdb"): go("5 tests and old parts in my tools folder", p, z) if "/r64/" in p else KEEP.append(("fire files", p, z))
for p, z, t in walk(R + "/masters second copy"): KEEP.append(("second copy of the masters", p, z))
for p, z, t in walk(R + "/logs"): KEEP.append(("logs", p, z))
# --- 5: tools folder
best = {}
for p, z, t in walk(V):
    q = p[len(V) + 1:]
    if q.startswith("renders/"): continue
    n = os.path.basename(p)
    if re.search(r"\.blend\d$", n): go("4 old scene files and Blender's own backups", p, z)
    elif q.startswith(("silent_test/parts/", "silent_test/parts2/", "chapter3/samples_test/", "chapter3/previews/map_bundle/")): go("5 tests and old parts in my tools folder", p, z)
    elif q.startswith("chapter3/") and n.endswith(".blend") and n not in vnamed: best.setdefault(re.sub(r"_v\d+.*", "", n), []).append((int(re.findall(r"_v(\d+)", n)[0]), "_t" in n or "layout" in n or "mid" in n, t, p, z))
    else: KEEP.append(("scripts, textures, base scenes", p, z))
for k, L2 in best.items():
    top = max(v for v, x, *_ in L2)
    for v, x, t, p, z in L2: go("5 tests and old parts in my tools folder", p, z) if v < top or x else KEEP.append(("scripts, textures, base scenes", p, z))
# --- 6: graphics projects: rendered copies whose shot has its finished layers on S:
codes = collections.Counter(); have = collections.defaultdict(set)
for r in ("05 Videos", "10 Exports"):
    for d, ds, fs in os.walk(F + "/" + r):
        ds[:] = [x for x in ds if not x.endswith("_frames")]
        for f in fs:
            if f.lower().endswith((".mov", ".mp4")):
                m = re.match(r"([A-Z0-9]+_[A-Z]?\d+[a-z]?)", f); 
                if m: codes[m.group(1)] += 1
                have[f].add(os.path.getsize(os.path.join(d, f)))
nocode = collections.Counter()
for p, z, t in walk(H):
    q = p[len(H) + 1:]; n = os.path.basename(p); top = q.split("/")[0]
    if n.lower().endswith((".mov", ".mp4")) and top in ("ch10-final", "ch10-gpt", "coldopen-ov", "fb1-ov", "ch01-blender-rich", "ch01-i02-ov", "ch01-blender-gpt", "ch01-i08-ov", "ch01-i09-ov", "ch10-s08-v2", "ch10-s10-v2-teal_orange-dots", "ch01-final") and t < time.mktime((2026, 12, 24, 0, 0, 0, 0, 0, 0)):
        m = re.match(r"_?([A-Z0-9]+_[A-Z]?\d+[a-z]?)", n)
        if z in have.get(n, ()) or (m and codes[m.group(1)]): go("6 old renders of maps and labels, newer ones are on S:", p, z)
        else: nocode[top + "/" + n] += z; KEEP.append(("graphics projects", p, z))
    else: KEEP.append(("graphics projects", p, z))
# --- 7: my temp folder
BIG = "am b bus c cam camp cloth crk dance fig3d fire3 five full heli hut leaf2 mac march nw ppro prints pv rbundle seam st strip sw tape title trou v3 v5 v6 v7 v8 v9c v9even v9test".split(); heavy = (".blend", ".png", ".mp4", ".mov", ".vdb", ".wav", ".exr", ".npy", ".npz", ".glb", ".raw", ".uni", ".mp3")
KEEPPRE = ("b/p/", "cam/p/", "am/pv/WAIT2/", "am/qtest/", "st/mas/", "v3/clips/", "v3/fr/", "v5/clips/", "v6/clips/", "v7/clips/", "v8/clips/", "v9/", "v9c/parts/", "v9c/pagetest/", "clips/")
KEEPF = {"v7/voice/voice_clean_v1.wav", "v8/voice8.wav", "v8/fire8.mp4", "v9c/film_silent.mp4", "v9c/voice.wav"}
for p, z, t in walk(S):
    q = p[len(S) + 1:]; top = q.split("/")[0]; n = os.path.basename(p); x = os.path.splitext(n)[1].lower(); x = ".blend" if re.search(r"\.blend\d*$", n) else x
    if top not in BIG or x not in heavy or q.startswith(KEEPPRE) or q in KEEPF or now - t < 20 * 3600 and top not in ("v9c",): KEEP.append(("my temp folder: scripts, base scenes, rough film", p, z)); continue
    if x == ".blend" and not re.search(r"\d$", n) and ((top == "b" and q.count("/") == 1) or n in vnamed): KEEP.append(("my temp folder: scripts, base scenes, rough film", p, z)); continue
    go("7 tests and previews in my temp folder", p, z)
seen = set(); GO = [g for g in GO if not (g[1].lower() in seen or seen.add(g[1].lower()))]
open(D + "/can_go.tsv", "w", encoding="utf8").write("".join(f"{g}\t{p}\t{z}\n" for g, p, z in GO))
T = collections.defaultdict(lambda: [0, 0]); K = collections.defaultdict(lambda: [0, 0])
for g, p, z in GO: T[g][0] += z; T[g][1] += 1
for g, p, z in KEEP: K[g][0] += z; K[g][1] += 1
print("CAN GO"); [print(f"  {v[0] / 1e9:7.2f} GB {v[1]:7d} files  {g}") for g, v in sorted(T.items())]; print(f"  {sum(v[0] for v in T.values()) / 1e9:7.2f} GB {sum(v[1] for v in T.values()):7d} files  all")
print("KEEP"); [print(f"  {v[0] / 1e9:7.2f} GB {v[1]:7d} files  {g}") for g, v in sorted(K.items(), key=lambda x: -x[1][0])]; print(f"  {sum(v[0] for v in K.values()) / 1e9:7.2f} GB  all")
X = collections.Counter(); [X.update({p[len(S) + 1:].split("/")[0]: z}) for g, p, z in GO if g[0] == "7"]; print("temp folder:", " ".join(f"{k} {v / 1e9:.1f}" for k, v in X.most_common()))
print("graphics without a newer copy on S: (kept):", [(k[-60:], round(v / 1e9, 2)) for k, v in nocode.most_common(10)])
def two(p):
    for r, a in ((S, "S"), (H, "hf"), (V, "V")):
        if p.lower().startswith(r.lower() + "/"): q = p[len(r) + 1:].split("/"); return a + ":" + "/".join(q[:2] if len(q) > 2 else q[:1])
    return p
for name in ("read by the rough film or a script", "my temp folder: scripts, base scenes, rough film"):
    X = collections.Counter(); [X.update({two(p): z}) for g, p, z in KEEP if g == name]; print("--", name, ":", " | ".join(f"{k} {v / 1e9:.2f}" for k, v in X.most_common(34)))
